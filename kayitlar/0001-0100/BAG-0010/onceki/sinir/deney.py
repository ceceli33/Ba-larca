"""BAG-0009 T02–03. Öğrenilmiş ortak frekans sınırları ile 16 baytlık tepe izi."""
import os,hashlib,argparse,importlib.util,json
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PREV=ROOT/'onceki'
spec=importlib.util.spec_from_file_location('peaks8',PREV/'tepe'/'deney.py')
p=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
SEED=8123
EQUAL=np.arange(17)*256
NARROW=np.r_[np.arange(0,1024,128),np.arange(1024,2048,256),np.arange(2048,4097,512)]
def load(i):
    with np.load(ROOT/'veri'/f'temiz{i}.npz',allow_pickle=False) as z:x=z['x']
    with np.load((ROOT if i==5 else PREV)/'veri'/f'tepe{i}.npz',allow_pickle=False) as z:
        q=z['query'][:,:4].reshape(160,4,4096)
    assert x.shape==(160,4096) and x.dtype==np.float32 and q.dtype==np.uint8
    assert np.isfinite(x).all() and np.allclose(x.max(1),1) and x.min()>=0
    return x,q

def band(x,q,a,b):
    # Temiz büyüklükte en büyük. Sorgu yarım dB kaybı olduğu için en küçük.
    width=b-a
    starts=np.arange(256)*width//256
    peak=np.argmax(x[:,a:b],axis=1)
    if width<=256:
        code=(peak*256+width-1)//width
        query=np.take(q,a+starts,axis=-1)
    else:
        code=np.searchsorted(starts,peak,side='right')-1
        query=np.minimum.reduceat(q[...,a:b],starts,axis=-1)
    return code.astype('u1'),query

def encode(part,edges):
    assert len(edges)==17 and edges[0]==0 and edges[-1]==4096 and np.all(np.diff(edges)>0)
    pairs=[band(*part,a,b) for a,b in zip(edges,edges[1:])]
    codes,q=zip(*pairs)
    return np.stack(codes,-1),np.stack(q,-2)

def utilities(train):
    x,q=train
    q=q[:,1:].reshape(480,4096)
    offset=(np.arange(480,dtype=np.int32)*256)[:,None]
    idx=np.arange(160)
    groups=(idx//8*8)[:,None]+np.arange(8)
    rng=np.random.default_rng(9023)
    true=idx%8
    null=np.concatenate([rng.permutation(8) for i in range(20)])
    u=np.full((2,129,129,3),-np.inf)
    rows=np.arange(480)[:,None]
    for left in range(127):
        for right in range(left+2,min(left+32,128)+1):
            code,v=band(x,q,32*left,32*right)
            # Eşitliğe yarım ağırlık veren sıra, 256 hücre histogramıyla.
            h=np.bincount((v+offset).ravel(),minlength=480*256).reshape(480,256)
            c=h.cumsum(1,dtype=np.int32)
            addr=np.repeat(code[groups],3,axis=0)
            value=v[rows,addr]
            r=c[rows,value]+.5*(1-h[rows,value])
            assert r.min()>=1 and r.max()<=256
            if left==0 and right in (2,8,16,32):
                direct=1+(v[:,None,:]<value[:,:,None]).sum(-1)+.5*((v[:,None,:]==value[:,:,None]).sum(-1)-1)
                assert np.array_equal(r,direct)
            log=np.log(r).reshape(160,3,8)
            sums=log.sum(-1)
            for k,t in enumerate((true,null)):
                at=log[idx,:,t]
                u[k,left,right]=((sums-8*at)/7).mean(0)
    return u

def optimise(u):
    # Verilen tür ağırlıklarında 16 bitişik bant için toplam yarar en büyüğü.
    def solve(w):
        value=(u*w).sum(2)
        dp=np.full(129,-np.inf);dp[0]=0
        back=[]
        for _ in range(16):
            z=dp[:,None]+value
            back.append(np.argmax(z,axis=0))
            dp=z.max(0)
        assert np.isfinite(dp[-1])
        points=[128]
        for ar in reversed(back):points.append(int(ar[points[-1]]))
        assert points[-1]==0
        return tuple(reversed(points))
    def gain(g):return u[list(g[:-1]),list(g[1:])].sum(0)
    # Üçgen ağırlık ızgarası ve art arda en zayıf türe odaklanma.
    pool=set()
    for a in range(11):
        for b in range(11-a):
            pool.add(solve(np.array([a,b,10-a-b],float)+1.e-6))
    weights=np.ones(3)
    for step in range(96):
        g=solve(weights)
        pool.add(g)
        weights[gain(g).argmin()]+=1
    rank=lambda g:(gain(g).min(),gain(g).mean(),tuple(-v for v in g))
    chosen=max(pool,key=rank)
    edges=np.array(chosen)*32
    return edges,len(pool)

def boundary(train):
    us=utilities(train)
    real,n=optimise(us[0])
    null,k=optimise(us[1])
    layouts={'learned':real,'scrambled_edges':null,'equal':EQUAL,'narrow':NARROW}
    obj={}
    for name,edges in layouts.items():
        e=edges//32
        value=us[:,e[:-1],e[1:]].sum(1)
        obj[name]={'edges':edges.tolist(),'Hz':np.round(edges*4000/4096,4).tolist(),
                   'score':np.round(value[0],6).tolist(),'null_score':np.round(value[1],6).tolist()}
    return layouts,dict(grid_intervals=int(np.isfinite(us[0,:,:,0]).sum()),partitions=[n,k],summary=obj)

def features(q,ix):
    # Önceki 14 ölçü birebir aynı. Her adres için 256 karşılaştırmak yerine ortak sıra tablosu.
    v=q.astype(float)*.5
    med=np.median(v,axis=-1)[:,None,:]
    peak=v.min(2)[:,None,:]
    n=len(v)
    r=np.arange(n)[:,None,None];b=np.arange(16)
    f=ix.astype(int)
    x=v[r,b,f]
    wid=np.arange(n*16,dtype=np.int32).reshape(n,16,1)*256
    h=np.bincount((q+wid).ravel(),minlength=n*16*256).reshape(n,16,256)
    ordinal=h.cumsum(-1)+.5*(1-h)
    rank=ordinal[r,b,q[r,b,f]]
    logrank=np.log(rank)
    out=[logrank,x-peak,med-x,x,med-peak,peak,b/15,np.exp(-logrank)]
    for dist in (1,3,6):
        left=v[r,b,(f-dist).clip(0,255)]
        right=v[r,b,(f+dist).clip(0,255)]
        out.extend((np.minimum(left,right)-x,np.maximum(left,right)-x))
    return np.stack(np.broadcast_arrays(*out),-1)

def train_band(part,shuffle=False):
    g,q=part
    rng=np.random.default_rng(8091)
    inp=q.reshape(-1,16,256)
    candidates=[]
    for j in range(160):
        others=[i for i in range(j//8*8,j//8*8+8) if i!=j]
        rest=np.flatnonzero(np.arange(160)//8!=j//8)
        candidates.append([j]+rng.choice(others,3,replace=False).tolist()+rng.choice(rest,2,replace=False).tolist())
    ix=np.repeat(g[np.array(candidates)],4,axis=0)
    x=features(inp,ix)
    assert np.array_equal(x,p.features(inp,ix))
    y=np.zeros(x.shape[:-1],int);y[:,0]=1
    y=y.ravel()
    if shuffle:y=rng.permutation(y)
    return p.Net(x.reshape(len(y),-1),y,SEED,2,12,18,512,.005)
def pose(i,reverse,part,net):
    g,q=part
    gal,order,lab=p.m.split(i,reverse)
    raw=g[gal].tobytes()
    assert len(raw)==1280 and len(set(np.frombuffer(raw,'V16').tolist()))==80
    ref=np.frombuffer(raw,'u1').reshape(80,16)
    u=q[order].transpose(1,0,2,3).reshape(-1,16,256)
    bank=[]
    for chunk in np.array_split(u,8):
        ix=np.broadcast_to(ref,(len(chunk),80,16))
        x=features(chunk,ix)
        o=net(x.reshape(-1,14)).reshape(len(chunk),80,16,2)
        bank.append(np.log(o[...,1].clip(1e-7))-np.log(o[...,0].clip(1e-7)))
    score=np.concatenate(bank)
    idx,f=p.decision(score)
    return idx,f,np.zeros(len(u),int),np.tile(lab,4),order

def classify(part,trust,cut):
    t,r,correct=p.m.classify(part,cut,trust)
    r.pop('chosen')
    return t,r,correct

def fit(data,edges,shuffle=False):
    net=train_band(encode(data[0],edges),shuffle)
    train=encode(data[1],edges)
    a,b=[pose(1,rev,train,net) for rev in (False,True)]
    x=np.vstack([a[1],b[1]])
    labels=np.concatenate([v[0]==v[3] for v in (a,b)]).astype(int)
    trust=p.Net(x,labels,SEED+40,2,10,25,96,.004)
    cut,r,_=classify(pose(2,False,encode(data[2],edges),net),trust,None)
    assert r['noise']['false']<=12 and r['clean']['false']<=4
    return edges[1:-1].astype('<u2').tobytes()+p.serialize({'net':net},trust,cut),r

def restore(blob):
    assert len(blob)==1582
    e=np.r_[0,np.frombuffer(blob,'<u2',15).astype(int),4096]
    assert np.all(e%32==0) and np.all((np.diff(e)>=64)&(np.diff(e)<=1024))
    net,trust,t=p.restore(blob[30:])
    return e,net['net'],trust,t
def check(i,reverse,blob):
    edges,net,trust,t=restore(blob)
    return classify(pose(i,reverse,encode(load(i),edges),net),trust,t)
def test(i,reverse,blob):
    """Bir grup, bir arşiv yönü, donmuş 1582 baytlık model. Eşik öğrenilmez."""
    return check(i,reverse,blob)[1]

def run(dest):
    data=[load(i) for i in range(3)]
    layouts,info=boundary(data[0])
    summary={'search':info,'models':{},'paired':{}}
    cache={}
    for name in ('learned','scrambled_edges','shuffle_net','equal','narrow'):
        edges=layouts['learned' if name=='shuffle_net' else name]
        if name in ('equal','narrow'):
            original=(PREV/'tepe'/('ogrenci.bin' if name=='equal' else 'dar.bin')).read_bytes()
            blob=edges[1:-1].astype('<u2').tobytes()+original
            calibration=test(2,False,blob)
            for i in range(5):
                raw=encode(load(i),edges)[0]
                with np.load(PREV/'veri'/f'tepe{i}.npz',allow_pickle=False) as a:
                    assert np.array_equal(raw,a['raw' if name=='equal' else name])
        else:
            blob,calibration=fit(data,edges,name=='shuffle_net')
            if name=='learned':
                dest.write_bytes(blob)
                blob=dest.read_bytes()
                assert test(2,False,blob)==calibration
        cut=restore(blob)[-1]
        item=summary['models'][name]={'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),
                                      'calibration':calibration,'threshold':cut}
        for i in (3,4):
            for rev in (False,True):
                label=str(i)+('_reverse' if rev else '_main')
                _,res,correct=check(i,rev,blob)
                item[label]=res
                cache[name,label]=correct
                if name in ('equal','narrow'):
                    past=json.loads((PREV/'tepe'/'sonuc.json').read_text())
                    old=past['first' if i==3 else 'hold']['reverse' if rev else 'main'][name]['neural']
                    assert all(old[k]==v for k,v in res.items())
                if name!='learned':
                    a=cache['learned',label]
                    summary['paired'].setdefault(label,{})[name]={
                        'noise':p.m.compare(a,correct),'white':p.m.compare(a[-160:],correct[-160:])}
                print(name,label,res['noise'],res['white'],flush=True)
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    parser.add_argument('--weights',type=Path,default=HERE/'agirlik.bin')
    parser.add_argument('--test',type=int,choices=range(6))
    args=parser.parse_args()
    if args.output.resolve()==args.weights.resolve():parser.error('Ağırlık ve sonuç yolu ayrı olmalı.')
    if args.test is None:
        out=run(args.weights)
    else:
        if args.output.resolve()==(HERE/'sonuc.json').resolve():parser.error('Sınama için ayrı bir çıktı yolu verin.')
        saved=args.weights.read_bytes()
        out={k:test(args.test,rev,saved) for k,rev in [('main',False),('reverse',True)]}
    args.output.write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf8')
