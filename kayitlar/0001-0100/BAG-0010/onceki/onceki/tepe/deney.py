"""Sabit 16 baytlık frekans izleri. Tam genlik bilgisi yalnız geçici sorguda."""
import os,sys,argparse,json,hashlib,importlib.util
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('ara',HERE.parent/'ortak'/'ek.py')
alt=importlib.util.module_from_spec(s);s.loader.exec_module(alt)
m=alt.m
Net=alt.Net
NARROW=False
def load(i,stress=False):
    with np.load(HERE.parent/'veri'/f'tepe{i}.npz',allow_pickle=False) as z:
        assert z['error']<=1e-10 and z['raw'].shape==(160,16) and z['raw'].dtype==np.uint8
        x=z['stress'] if stress else z['query']
        if not NARROW:return z['raw'],x
        v=x.reshape(*x.shape[:-2],4096)
        # Güç yerine tepeye göre dB kaybı, bu nedenle küçüğü seç.
        u=np.concatenate([np.repeat(v[...,:1024],2,axis=-1),v[...,1024:2048],
            v[...,2048:].reshape(*v.shape[:-1],1024,2).min(-1)],-1).reshape(x.shape)
        return z['narrow'],u
def features(q,ix):
    # q: geçici yarım dB kayıp, ix: sorgu başına aday sayısı × 16 frekans adresi.
    v=q.astype(float)*.5
    peak=v.min(2,keepdims=True).transpose(0,2,1)
    med=np.median(v,axis=-1)[:,None,:]
    r=np.arange(len(q))[:,None,None];b=np.arange(16)
    f=ix.astype(int)
    x=v[r,b,f]
    # Yalnız adayın bandı içinde göreli sıra. 0,5 dB yuvarlamasındaki eşitlikler paylaşılır.
    rank=np.empty_like(x)
    for j in range(0,len(v),24):
        sl=slice(j,j+24)
        z=v[sl,None]
        a=x[sl,...,None]
        rank[sl]=1+(z<a).sum(-1)+.5*((z==a).sum(-1)-1)
    logrank=np.log(rank)
    out=[logrank,x-peak,med-x,x,med-peak,peak,b/15,np.exp(-logrank)]
    # İki komşunun tepeye göre göreli yükseklikleri. Bant dışına taşma yok.
    for dist in (1,3,6):
        left=v[r,b,(f-dist).clip(0,255)]
        right=v[r,b,(f+dist).clip(0,255)]
        out.extend((np.minimum(left,right)-x,np.maximum(left,right)-x))
    return np.stack(np.broadcast_arrays(*out),-1)
def train(seed,shuf=False):
    g,q=load(0)
    rng=np.random.default_rng(8091)
    inp=q[:,:4].reshape(-1,16,256)
    candidates=[]
    for j in range(160):
        others=[i for i in range(j//8*8,j//8*8+8) if i!=j]
        rest=np.flatnonzero(np.arange(160)//8!=j//8)
        candidates.append([j]+rng.choice(others,3,replace=False).tolist()+rng.choice(rest,2,replace=False).tolist())
    X=features(inp,np.repeat(g[np.array(candidates)],4,axis=0))
    y=np.zeros(X.shape[:-1],int);y[:,0]=1
    y=y.ravel()
    if shuf:y=rng.permutation(y)
    return Net(X.reshape(len(y),-1),y,seed,2,12,18,512,.005)
def measure(u,raw,nets):
    ref=np.frombuffer(raw,'u1').reshape(-1,16)
    assert ref.shape==(80,16)
    bank={k:[] for k in ['rank',*nets]}
    for chunk in np.array_split(u,(len(u)+79)//80):
        x=features(chunk,np.broadcast_to(ref,(len(chunk),80,16)))
        bank['rank'].append(-x[...,0])
        for k,net in nets.items():
            out=net(x.reshape(-1,x.shape[-1])).reshape(len(chunk),80,16,2)
            bank[k].append(np.log(out[:,:,:,1].clip(1e-7))-np.log(out[:,:,:,0].clip(1e-7)))
    bank={k:np.vstack(v) for k,v in bank.items()}
    if 'net' in bank:bank['inside']=bank['net'][:,:,1:12]
    return bank
def decision(score):
    idx,r=m.base.ranking(score.sum(-1))
    selected=score[np.arange(len(idx)),idx]
    top=np.sort(selected,axis=1)
    strength=np.column_stack([r[:,0],r[:,0]-r[:,1],r[:,0]-r[:,4],
        r[:,0]-np.median(r,axis=1),np.std(r,axis=1),np.min(top,axis=1),
        top[:,-1],top[:,-4:].sum(1),np.median(top,axis=1),np.std(top,axis=1)])
    return idx,strength
def poses(i,nets,reverse=False):
    g,q=load(i)
    gal,order,lab=m.split(i,reverse)
    raw=g[gal].tobytes()
    assert len(raw)==1280 and len(set(np.frombuffer(raw,'V16').tolist()))==80
    n=4 if i in (1,2) else 6
    u=q[order,:n].transpose(1,0,2,3).reshape(-1,16,256)
    scores=measure(u,raw,nets)
    d={}
    for k,v in scores.items():
        idx,x=decision(v)
        d[k]=(idx,x,np.zeros(len(u),int),np.tile(lab,n),order)
    return d
def learn(seed=8123):
    nets={'net':train(seed),'shuffle':train(seed,True)}
    a=poses(1,nets);b=poses(1,nets,True)
    labels=np.concatenate([item[0]==item[3] for item in (a['net'],b['net'])]).astype(int)
    net=Net(np.vstack((a['net'][1],b['net'][1])),labels,seed+40,2,10,25,96,.004)
    return nets,net
def serialize(nets,net,cut):
    return b''.join(v.astype('<f4').tobytes() for v in nets['net'].par+net.par)+np.array([cut],'<f8').tobytes()
def restore(blob):
    offset=0;params=[]
    for sh in [(14,),(14,),(14,12),(12,),(12,2),(2,),(10,),(10,),(10,10),(10,),(10,2),(2,)]:
        n=int(np.prod(sh))
        params.append(np.frombuffer(blob,'<f4',n,offset).reshape(sh));offset+=4*n
    assert len(blob)==offset+8
    a=Net.__new__(Net);b=Net.__new__(Net)
    a.par=params[:6];b.par=params[6:]
    return {'net':a},b,float(np.frombuffer(blob,'<f8',1,offset)[0])
def evaluate(parts,trust,cuts=None):
    result={}
    for key,prop in [('neural','net'),('logit','net'),('rank','rank'),('inside','inside'),('shuffle','shuffle')]:
        if prop not in parts:continue
        t,r,_=m.classify(parts[prop],None if cuts is None else cuts[key],trust if key=='neural' else None)
        r.pop('chosen')
        result[key]={'threshold':t,**r}
    return result
def freeze(dest):
    nets,trust=learn()
    results=evaluate(poses(2,nets),trust)
    cut=results['neural']['threshold']
    blob=serialize(nets,trust,cut)
    final,conf,thr=restore(blob)
    assert cut==thr
    assert evaluate(poses(2,final),conf)['neural']==results['neural']
    dest.write_bytes(blob)
    return {'calibration':results,'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest()}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--weights',type=Path,required=True)
    p.add_argument('--output',type=Path,default=HERE/'ayar.json')
    p.add_argument('--narrow',action='store_true')
    args=p.parse_args();NARROW=args.narrow;out=freeze(args.weights)
    args.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    for k,s in out['calibration'].items():print(k,s['noise'],s['clean'],flush=True)
