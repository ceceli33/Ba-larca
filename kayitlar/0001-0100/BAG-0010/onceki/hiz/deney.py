"""BAG-0009 T05–06. Ölçeği karşı bantlarda denetle ve yalnız retleri yeniden aç."""
from pathlib import Path
import os,sys,importlib.util,argparse,json,hashlib
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'onceki'
sys.path.insert(0,str(OLD))
spec=importlib.util.spec_from_file_location('hiz8',OLD/'hiz.py')
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
import numpy as np
m=prev.m
Net=m.base.Net
S=1+np.arange(-60,61)/2000
BANDS=[128]*8+[256]*4+[512]*4
FULL=16
SMALL=10
oldnet,oldtrust,oldcut=prev.load_weights(True)

def field(q):
    """Daha küçük kayıp daha yüksek tepedir. Her bandın kendi içinde sıra ve komşuluk."""
    n=len(q)
    a=0
    points=[]
    for width in BANDS:
        u=q[:,a:a+width];a+=width
        count=np.zeros((n,256),np.int32)
        rows=np.arange(n)[:,None]
        np.add.at(count,(rows,u),1)
        rk=(count.cumsum(1)-.5*count+.5)[rows,u]
        likelihood=width/(1.7*rk*rk)
        # 1 ve 2 hücre ötedeki tepe aynı frekansın yakınına düşebilir.
        pad=np.pad(likelihood,((0,0),(2,2)))
        avg=.58*likelihood+.18*(pad[:,1:-3]+pad[:,3:-1])+.03*(pad[:,:-4]+pad[:,4:])
        points.append(np.log(.35+.65*avg))
    return np.concatenate(points,1).astype('f4')

def get(a,index):
    return np.take_along_axis(a,index[...,None],axis=-1)[...,0]

def candidates(u,raw):
    original=np.frombuffer(raw,'u1').reshape(80,16)
    f=field(u)
    # Bir boyutlu frekans konumu. Alt frekanstaki tekrarı aç, üstte çiftin merkezini al.
    a=0;out=[np.zeros((len(u),80,len(S)),np.float32) for _ in range(2)]
    for b,w in enumerate(BANDS):
        loc=original[:,b].astype(float)
        hz=a+1+(loc//2 if w==128 else 2*loc+.5 if w==512 else loc)
        j=np.rint(hz[:,None]*S).astype('i4')-1
        valid=(j>=a)&(j<a+w)
        j=np.clip(j,a,a+w-1)
        # Kendi bandını terk eden nokta karşı bandı okumaz.
        out[b%2]+=f[:,j]*valid
        a+=w
    e,o=[z.astype(float) for z in out]
    total=e+o
    joint=total.argmax(-1)
    peak=get(total,joint)
    atzero=total[:,:,60]
    best_e=e.argmax(-1);best_o=o.argmax(-1)
    a=get(e,best_e);b=get(o,best_o)
    # Önericinin hiç görmediği frekans grubundaki oy.
    confirm_e=get(o,best_e)
    confirm_o=get(e,best_o)
    held=confirm_e+confirm_o
    features=[peak,atzero,a+b,np.minimum(a,b),np.maximum(a,b),
              np.minimum(get(e,joint),get(o,joint)),peak-total.mean(-1),
              np.log1p(abs(joint-60)),np.abs(joint-60)==0,peak-np.maximum(0,atzero),
              held,np.minimum(confirm_e,confirm_o),np.maximum(confirm_e,confirm_o),
              np.log1p(np.abs(best_e-best_o)),held-atzero,
              np.maximum(a+confirm_e,b+confirm_o)]
    return np.stack(features,-1)

def fixed(u,raw):
    score=prev.p.measure(u,raw,oldnet)['net']
    j,f=prev.p.decision(score)
    c=oldtrust(f)[:,1]
    return j,c

def build(g,q,i,reverse,control=True):
    assert g.shape==(160,16) and q.shape==(160,3,16,256)
    assert q.dtype==g.dtype==np.uint8
    gal,order,lab=m.split(i,reverse)
    raw=g[gal].tobytes()
    assert len(raw)==1280
    u=q[order].transpose(1,0,2,3).reshape(-1,4096)
    x=candidates(u,raw)
    old=fixed(prev.narrow(u),raw)
    other=None
    if control:
        s=prev.seek(u,raw)
        other=fixed(prev.warp(u,s),raw)
    return x,np.tile(lab,3),old,other

def read(i,kind):
    assert 0<=i<=4
    with np.load(OLD/'veri'/f'tepe{i}.npz',allow_pickle=False) as z:
        g=z['narrow']
        if kind=='ordinary':return g,z['query'][:,1:4]
        if kind=='stretch':return g,z['stress'][:,1]
    with np.load(HERE.parent/'veri'/f'hiz{i}.npz',allow_pickle=False) as z:return g,z['query']

def group(i,rev=False,control=False):
    return [build(*read(i,k),i,rev,control) for k in ('ordinary','speed')]

def train_address(data,d):
    rows=[];target=[]
    for x,y,*_ in data:
        # Birincil puana göre en güçlü dört rakip ve varsa gerçek adres.
        a=x[:,:,0].copy()
        pos=np.flatnonzero(y>=0)
        rows.append(x[pos,y[pos],:d]);target.extend([1]*len(pos))
        a[pos,y[pos]]=-np.inf
        neg=np.argsort(-a,axis=1)[:,:4]
        rows.append(x[np.arange(len(x))[:,None],neg,:d].reshape(-1,d))
        target.extend([0]*neg.size)
    return Net(np.vstack(rows),np.array(target),9005,2,12,24,192,.004)

def address(x,net):
    avg,sd,w,b,v,c=net.par
    raw=np.tanh((x[...,:len(avg)]-avg)/sd@w+b)@v+c
    return raw[...,1]-raw[...,0]

def inspect(data,net):
    x,y,old,_=data
    d=len(net.par[0])
    score=address(x,net)
    idx=score.argmax(1)
    rank=np.sort(score,axis=1)
    row=np.arange(len(x))
    win=x[row,idx]
    raw=x[:,:,0]
    best=win[:,0]
    compact=np.column_stack([rank[:,-1],rank[:,-1]-rank[:,-2],rank[:,-1]-rank[:,-5],
                             rank[:,-1]-rank.mean(1),best,best-np.sort(raw,axis=1)[:,-2],
                             best-raw.mean(1),win[:,3],win[:,5],win[:,7],old[1],idx==old[0]])
    return idx,np.column_stack([compact,win[:,SMALL:]]) if d==FULL else compact

def train_trust(data,net):
    xx=[];yy=[]
    for item in data:
        idx,f=inspect(item,net)
        xx.append(f);yy.append(idx==item[1])
    return Net(np.vstack(xx),np.concatenate(yy).astype(int),9006,2,10,24,96,.004)

def predict(item,net,trust):
    j,f=inspect(item,net)
    idx,conf=item[2]
    locked=conf>oldcut['neural']
    return np.where(locked,idx,j),np.where(locked,2.,trust(f)[:,1])

def choose(data,net,trust):
    rows=[]
    for item in data:
        j,c=predict(item,net,trust)
        rows.append((j,c,item[1]))
    vals=np.unique(np.r_[0.,1.,np.concatenate([r[1][r[1]<=1] for r in rows])])
    grid=np.r_[(vals[:-1]+vals[1:])/2,1.]
    ok=np.ones(len(grid),bool)
    score=np.zeros(len(grid),int)
    false=np.zeros(len(grid),int)
    for j,c,y in rows:
        answers=np.where(c[:,None]>grid,j[:,None],-1)
        errors=((answers>=0)&(y[:,None]<0)).sum(0)
        ok &= errors<=max(12,errors[-1])
        score+=(answers==y[:,None]).sum(0)
        false+=errors
    winner=max(np.flatnonzero(ok),key=lambda k:(score[k],-false[k],grid[k]))
    return float(grid[winner])

def choose_joint(data,net,trust):
    # Geçmiş ilk eşiğin üstündeki tüm kabul geçişlerini ve ek eşikleri dene.
    rows=[]
    for item in data:
        j,f=inspect(item,net)
        rows.append((*item[2],j,trust(f)[:,1],item[1]))
    previous=oldcut['neural']
    vals=np.unique(np.r_[previous,1.,np.concatenate([z[1] for z in rows])])
    vals=vals[vals>=previous]
    grid=np.r_[previous,(vals[:-1]+vals[1:])/2,1.]
    # Ek olasılıkları azalan sırada grupla. Eşit puanlıları aynı anda aç.
    extra=np.concatenate([r[3] for r in rows])
    order=np.argsort(-extra,kind='stable')
    e=extra[order]
    boundaries=np.r_[True,e[:-1]>e[1:],True]
    thresholds=np.r_[1.,(e[:-1]+e[1:])/2,0.]
    group=np.repeat(np.arange(2),len(data[0][1]))
    idx,c,j,p,y=(np.concatenate(w) for w in zip(*rows))
    best=None
    for a in grid:
        first=c>a
        mask=~first
        ok=np.where(first,idx,-1)==y
        total=ok.sum()+np.r_[0,np.cumsum((((j==y).astype(int)-ok)*mask)[order])]
        false=[]
        for kind in range(2):
            neg=(y<0)&(group==kind)
            false.append((neg&first).sum()+np.r_[0,np.cumsum((neg&mask)[order])])
        eligible=boundaries&(false[0]<=12)&(false[1]<=12)
        if not eligible.any():continue
        value=total*1000-false[0]-false[1]
        k=np.where(eligible,value,-1).argmax()
        pair=(int(value[k]),-float(a),float(thresholds[k]))
        if best is None or pair>best:best=pair
    return -best[1],best[2]

def save(models,joint):
    return b''.join(b''.join(v.astype('<f4').tobytes() for v in net.par+trust.par)
                    +np.array([cut],'<f8').tobytes() for net,trust,cut in models)+np.array(joint,'<f8').tobytes()

def load(blob):
    offset=0
    def fetch(size,width):
        nonlocal offset
        net=Net.__new__(Net);net.par=[]
        for shape in [(size,),(size,),(size,width),(width,),(width,2),(2,)]:
            n=int(np.prod(shape))
            net.par.append(np.frombuffer(blob,'<f4',n,offset).reshape(shape))
            offset+=n*4
        return net
    result=[]
    for d in (FULL,SMALL):
        net=fetch(d,12);trust=fetch(d+2,10)
        cut=float(np.frombuffer(blob,'<f8',1,offset)[0]);offset+=8
        result.append((net,trust,cut))
    assert offset+16==len(blob)
    return result,tuple(np.frombuffer(blob,'<f8',2,offset))

def report(item,loaded):
    models,joint=loaded
    x,y,old,other=item
    def count(pred,cut,sl=slice(None)):
        return m.base.counts(y[sl],pred[0][sl],pred[1][sl],cut)
    basecut=oldcut['neural']
    original=count(old,basecut)
    out={'original':original}
    if other is not None:out['search']=count(other,basecut)
    for label,(net,trust,cut) in zip(('learned','without_validation'),models):
        proposal=predict(item,net,trust)
        out[label]=count(proposal,cut)
        if label=='learned':
            out['by_kind']={k:count(proposal,cut,slice(160*j,160*(j+1)))
                            for j,k in enumerate(('ends','middle','white'))}
            first=np.where(old[1]>basecut,old[0],-1)
            now=np.where(proposal[1]>cut,proposal[0],-1)
            assert np.array_equal(first[first>=0],now[first>=0])
            out['paired']=m.compare(now==y,first==y)
            out['changed']=int((first!=now).sum())
            out['goal']=bool(out[label]['right']>=192 and out[label]['false']<=12)
            assert out['paired']['delta']==out[label]['total']-original['total']
    net,trust,_=models[0]
    new,f=inspect(item,net)
    keep=old[1]>joint[0]
    idx=np.where(keep,old[0],new)
    conf=np.where(keep,2.,trust(f)[:,1])
    out['additional']=count((idx,conf),joint[1])
    out['additional_paired']=m.compare(m.base.correctness(y,idx,conf,joint[1]),
                                    m.base.correctness(y,old[0],old[1],basecut))
    return out

def test(g,q,i,reverse,blob):
    return report(build(g,q,i,reverse),load(blob))

def run():
    train=group(0)+group(0,True)
    past=group(1)+group(1,True)
    cal=group(2)
    models=[]
    for d in (FULL,SMALL):
        net=train_address(train,d)
        trust=train_trust(past,net)
        models.append((net,trust,choose(cal,net,trust)))
    joint=choose_joint(cal,*models[0][:2])
    blob=save(models,joint)
    loaded=load(blob)
    out=dict(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),
             cuts=[m[2] for m in models],joint=joint,calibration=[report(row,loaded) for row in cal])
    print('calibration',out['cuts'],[(v['original'],v['learned']) for v in out['calibration']],flush=True)
    for i in [3,4]:
        target=out[str(i)]={}
        for kind in ['ordinary','speed']+(['stretch'] if i==4 else []):
            g,q=read(i,kind)
            pair=target[kind]={}
            for rev,key in [(False,'main'),(True,'reverse')]:
                z=pair[key]=test(g,q,i,rev,blob)
                print(i,kind,key,[(z[k]['right'],z[k]['false'],z[k]['first']) for k in ['original','search','learned','without_validation','additional']],flush=True)
    return out,blob

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--weights',type=Path,default=HERE/'agirlik.bin')
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    args=p.parse_args()
    z,blob=run()
    args.weights.write_bytes(blob)
    args.output.write_text(json.dumps(z,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
