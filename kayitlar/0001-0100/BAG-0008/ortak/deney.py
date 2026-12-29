"""BAG-0008. 16 baytlık adresi bir dalganın farklı pencerelerinden oku."""
import os,sys
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import argparse,hashlib,importlib.util,json
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'onceki'))
import dinle as d
import deney as base
from ek import choose_cut
spec=importlib.util.spec_from_file_location('profil8',ROOT/'seviye'/'deney.py')
level=importlib.util.module_from_spec(spec)
spec.loader.exec_module(level)
DB=np.log(10)/10
CASES=['clean','ends','middle','white','voice','hard_white']
def read(i):
    with np.load(ROOT/'veri'/f'grup{i}.npz',allow_pickle=False) as z:
        g=z['archive'].astype(float);q=z['query'].astype(float)
        assert g.shape==(160,8,8) and q.shape==(160,6,13,8,8)
        assert np.isfinite(q).all() and np.isfinite(g).all()
        return g,q
def split(i,rev=False):
    r=np.random.default_rng(81100+i)
    gal=np.flatnonzero((np.arange(160)%8<4)^rev)
    r.shuffle(gal)
    y=np.full(160,-1);y[gal]=np.arange(80)
    order=r.permutation(160)
    return gal,order,y[order]
def normalize(x):
    return x-np.log(np.exp(x).mean(axis=(-2,-1),keepdims=True))
def get_pairs():
    with np.load(ROOT/'veri'/'grup0.npz',allow_pickle=False) as z:
        return z['archive'].astype(float),z['train'][:,:4].astype(float)
def fit(relative,seed,shuffle=False):
    g,q=get_pairs()
    if relative:g,q=normalize(g),normalize(q)
    e=np.quantile(g,[.45,.72,.9],axis=(0,2)).T[:,None,:].astype('<f4')
    code=base.code(g,e)
    prior=np.eye(4)[code].mean((0,2)).astype('<f4')
    labels=np.repeat(code,q.shape[1],axis=0).ravel()
    if shuffle:labels=np.random.default_rng(80007).permutation(labels)
    net=base.Net(base.cues(q.reshape(-1,8,8),e),labels,seed,4,24,32,384,.006)
    return (e,prior,net)
def store(g,model,relative):
    g=normalize(g) if relative else g
    raw=base.pack(base.code(g,model[0]))
    assert len(raw)==1280
    return raw
def cell_probs(q,model):
    edges,prior,network=model
    q=q.reshape(-1,8,8)
    result=[]
    for part in np.array_split(q,(len(q)+511)//512):
        result.append(network(base.cues(part,edges)).reshape(-1,8,8,4))
    return np.vstack(result)
def match(p,prior,raw):
    # Her aday kendi içinde en iyi zaman konumunu bulur. İlk iki adres farklı olmalı.
    mem=base.unpack(raw)
    n,m=p.shape[:2]
    odds=np.log(p.clip(1e-8))-np.log(prior.astype(float))[:,None,:]
    scores=(odds.reshape(n*m,-1)@np.eye(4)[mem].reshape(len(mem),-1).T).reshape(n,m,-1)
    winner,rank=base.ranking(scores.max(1))
    rows=np.arange(n)
    loc=scores[rows,:,winner].argmax(1)
    z=odds[rows,loc]; prob=p[rows,loc]
    expected=(prob*z).sum(-1)
    var=(prob*(z-expected[...,None])**2).sum(-1)
    best=rank[:,0];gap=best-rank[:,1]
    cell=np.take_along_axis(z,mem[winner,...,None],axis=-1)[...,0]
    dev=(cell-expected).sum(2)
    exp=expected.sum((1,2));sd=np.sqrt(var.sum((1,2))).clip(.1)
    assert np.allclose(cell.sum((1,2)),best,atol=1e-10,rtol=0)
    f=np.c_[best,gap,best-exp,(best-exp)/sd,exp,sd,cell.min((1,2)),dev.min(1),np.abs(dev).mean(1),best-rank[:,4]]
    return winner,f,loc
def order_views(q,order,n=6):
    return q[order,:n].transpose(1,0,2,3,4).reshape(-1,13,8,8)
def compute(model,relative,i,keep):
    g,q=read(i)
    order=split(i)[1];n=4 if i==1 else 6
    u=order_views(q,order,n)
    if relative:u=normalize(u)
    p=cell_probs(u,model).reshape(-1,13,8,8,4)
    rows={}
    for key,rev in [('main',False),('reverse',True)]:
        if rev and i==2:continue
        gal,other,lab=split(i,rev)
        assert np.array_equal(order,other)
        raw=store(g[gal],model,relative)
        for k in keep:
            w=p if k=='scan' else p[:,6:7]
            idx,f,loc=match(w,model[1],raw)
            if i==3 and not rev:
                reverse=base.pack(base.unpack(raw)[::-1].astype('u1'))
                j,f2,l=match(w,model[1],reverse)
                assert np.array_equal(79-j,idx) and np.allclose(f,f2,atol=1e-8,rtol=0) and np.array_equal(l,loc)
            rows[(k,key)]=(idx,f,loc,np.tile(lab,n),order)
    return rows
def trust_net(train,k,seed):
    xys=[train[k,v] for v in ['main','reverse']]
    inp=np.vstack([v[1] for v in xys])
    target=np.concatenate([(v[0]==v[3]) for v in xys]).astype(int)
    return base.Net(inp,target,seed+91,2,10,30,96,.004)
def classify(data,t,net):
    idx,f,loc,y,order=data
    conf=f[:,0] if net is None else net(f)[:,1]
    n=len(y)//160
    if t is None:
        sl=np.r_[160:640,0:160]
        t=choose_cut(idx[sl],conf[sl],y[sl])
    yes=conf>t
    good=base.correctness(y,idx,conf,t)
    def report(sl):return base.counts(y[sl],idx[sl],conf[sl],t)
    result={key:report(slice(160*j,160*(j+1))) for j,key in enumerate(CASES[:n])}
    result['noise']=report(slice(160,640))
    result['goal']=result['noise']['false']<=12 and result['noise']['right']>=192 and result['clean']['false']<=4
    result['per_speaker']=[report(np.r_[160:640][np.tile(order//8%2==j,3)]) for j in [0,1]]
    result['chosen']=[int((loc[160:640]==l).sum()) for l in range(13)]
    return t,result,good[160:640]
def eval_one(model,relative,seed,groups):
    records={i:compute(model,relative,i,['center','scan']) for i in [1,2]+groups}
    ans={};models={};decisions={}
    for k in ('center','scan'):
        learned=trust_net(records[1],k,seed)
        for tag,network in [('trust',learned),('odds',None)]:
            key=k+'_'+tag
            cut,tune,_=classify(records[2][k,'main'],None,network)
            assert tune['noise']['false']<=12 and tune['clean']['false']<=4
            z=ans[key]={'threshold':cut,'tune':tune}
            if tag=='trust':models[k]=(network,cut)
            for i in groups:
                for v in ['main','reverse']:
                    name=v if i==3 else 'extra_'+v
                    _,z[name],tr=classify(records[i][k,v],cut,network)
                    decisions[key,name]=tr
    return ans,models,decisions
def saved(model,extra):
    (e,prior,cell),(trust,cut)=model,extra
    pars=[e,prior,*cell.par,*trust.par]
    return b''.join(x.astype('<f4').tobytes() for x in pars)+np.array([cut],dtype='<f8').tobytes()
def restore(binary):
    shapes=[(8,1,3),(8,4),(19,),(19,),(19,24),(24,),(24,4),(4,),(10,),(10,),(10,10),(10,),(10,2),(2,)]
    pars=[];offset=0
    for sh in shapes:
        n=int(np.prod(sh))
        pars.append(np.frombuffer(binary,'<f4',count=n,offset=offset).reshape(sh))
        offset+=n*4
    assert len(binary)==offset+8
    cell=base.Net.__new__(base.Net);cell.par=pars[2:8]
    trust=base.Net.__new__(base.Net);trust.par=pars[8:]
    return (pars[0],pars[1],cell),(trust,float(np.frombuffer(binary,'<f8',count=1,offset=offset)[0]))
def compare(first,second):
    return {'fixed':int(sum(first&~second)),'spoiled':int(sum(second&~first)),'delta':int(first.sum()-second.sum())}
def previous():
    m,t=d.load_model((d.D/'ogrenci.bin').read_bytes())
    policy=d.load_action((d.D/'eylem.bin').read_bytes())
    profile=level.Profile(d.old.data()[:2].reshape(-1,8,8))
    out={}
    for i,name in [(2,'cal'),(3,'main'),(3,'reverse')]:
        g,q=read(i)
        gal,order,lab=split(i,name=='reverse')
        u=order_views(q,order)[:,6]
        y=np.tile(lab,6)
        rows=out[name]={}
        for k,fix in [('fixed',lambda x:x),('profile',profile)]:
            raw=base.pack(m.store(fix(g[gal])).astype('u1'))
            u0=fix(u)
            idx,_=m.inspect(u0,base.unpack(raw))
            first,_,_=d.decide(m,t[1],policy,raw,u0,lambda i:None,0)
            rows[k]={}
            for key,s in [('noise',slice(160,640)),('clean',slice(0,160)),('voice',slice(640,800)),('hard_white',slice(800,None))]:
                rows[k][key]=level.count(y[s],first[s],idx[s])
    return out
def experiment(dest):
    groups=[3]
    results={};runs={}
    for tag,relative,seed,shuf in [('relative',True,8008,False),('absolute',False,8008,False),
            ('shuffled',True,8008,True),('seed8009',True,8009,False),('seed8010',True,8010,False)]:
        model=fit(relative,seed,shuf)
        vals,models,decisions=eval_one(model,relative,seed,groups)
        blob=saved(model,models['scan'])
        if tag=='relative':
            if dest:dest.write_bytes(blob)
            check,(network,t)=restore(blob)
            for (_,name),row in compute(check,True,3,['scan']).items():
                assert classify(row,t,network)[1]==vals['scan_trust'][name]
        print(tag,'ana',vals['scan_trust']['main']['noise'],'ters',vals['scan_trust']['reverse']['noise'],flush=True)
        results[tag]=dict(results=vals,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())
        runs[tag]=decisions
    results['pairs']={}
    for name in ['main','reverse']:
        a=runs['relative']['scan_trust',name]
        results['pairs'][name]={key:compare(a,runs[tag][k,name]) for key,tag,k in [
          ('absolute','absolute','scan_trust'),('center','relative','center_trust'),('odds','relative','scan_odds')]}
    results['previous']=previous()
    return results
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    a.add_argument('--weights',type=Path)
    args=a.parse_args()
    args.output.write_text(json.dumps(experiment(args.weights),indent=2,sort_keys=True,allow_nan=False)+'\n')
