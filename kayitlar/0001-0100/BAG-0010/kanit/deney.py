"""BAG-0010 T05–06. Ek ölçümün güvenilirliğini iki spektrumun ilişkisinden kestir."""
import os,sys,json,argparse,hashlib
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def module(name,path):
    spec=spec_from_file_location(name,path);m=module_from_spec(spec);spec.loader.exec_module(m)
    return m
prior=module('select9',ROOT/'onceki'/'beyaz'/'deney.py')
blob9=(ROOT/'onceki'/'beyaz'/'agirlik.bin').read_bytes()
nets9,(ask9,accept9,_)=prior.load(blob9)
TYPES=('independent','shared','copy','other')
D=32
WIDTH=12
def corr(a,b):
    x=a-a.mean(-1,keepdims=True)
    y=b-b.mean(-1,keepdims=True)
    return (x*y).mean(-1)/np.maximum(np.sqrt((x*x).mean(-1)*(y*y).mean(-1)),1e-6)

def features(a,b):
    # Sıra, etiket ve kayıt adı kullanılmaz. Girdilerde küçük değer güçlü frekanstır.
    assert a.shape==b.shape and a.ndim==2 and a.shape[1]==4096
    if len(a)==0:return np.empty((0,D))
    def piece(a,b):
        x=a.reshape(-1,16,256).astype(float)*.5
        y=b.reshape(-1,16,256).astype(float)*.5
        da=x-x.mean(-1,keepdims=True);db=y-y.mean(-1,keepdims=True)
        contrast=da-db
        pa=x<=np.partition(x,7,axis=-1)[...,[7]]
        pb=y<=np.partition(y,7,axis=-1)[...,[7]]
        common=(pa&pb).sum(-1)/(pa|pb).sum(-1)
        near=np.abs(contrast)
        dx=np.diff(x,axis=-1);dy=np.diff(y,axis=-1)
        stats=[corr(x,y),corr(dx,dy),common,near.mean(-1),
               (near*(pa|pb)).sum(-1)/(pa|pb).sum(-1),
               (np.sign(dx)*np.sign(dy)).mean(-1)]
        levels=[np.quantile(z,[0,.25,.5,.75,1],axis=1).T for z in stats]
        centred=(x-y).reshape(-1,4096)
        basic=centred.std(-1)
        return np.column_stack([basic,corr(x.reshape(-1,4096),y.reshape(-1,4096)),*levels])
    z=np.vstack([piece(a[i:i+48],b[i:i+48]) for i in range(0,len(a),48)])
    assert z.shape==(len(a),D) and np.isfinite(z).all()
    return z

def training(source):
    _,q,extras=source
    a=q.reshape(-1,4096)
    x=np.vstack([features(a,extras[k].reshape(-1,4096)) for k in TYPES])
    return x,np.repeat(np.arange(len(TYPES)),len(a))
def train(data):
    x,y=data
    def fit(target):
        return prior.p.Net(x,target,10105,4,WIDTH,30,64,.004)
    return fit(y),fit(np.random.default_rng(10106).permutation(y))
def choose(scores,y,interval=False):
    # Kazanç 3×geçen bağımsız − 4×geçen diğer. Her türden aynı sayıda çift var.
    vals,j=np.unique(scores,return_inverse=True)
    sums=np.bincount(j,weights=np.where(y==0,3,-4))
    prefix=np.r_[0,sums.cumsum()]
    limits=np.r_[vals[0]-1,(vals[1:]+vals[:-1])/2,vals[-1]+1]
    if interval:
        best=(0,0,0)
        for end in range(1,len(prefix)):
            start=int(np.argmin(prefix[:end]))
            cand=(int(prefix[end]-prefix[start]),start,end)
            if cand>best:best=cand
        return float(limits[best[1]]),float(limits[best[2]])
    top=prefix.min()
    return float(limits[np.flatnonzero(prefix==top)[-1]])
def thresholds(nets,data):
    x,y=data
    return [choose(net(x)[:,0],y) for net in nets]+list(choose(x[:,0],y,True))
def save(nets,t):
    return b''.join(a.astype('<f4').tobytes() for net in nets for a in net.par)+np.array(t,'<f8').tobytes()
def load(blob):
    pos=0;nets=[]
    for _ in range(2):
        net=prior.p.Net.__new__(prior.p.Net)
        net.par=[]
        for shape in [(D,),(D,),(D,WIDTH),(WIDTH,),(WIDTH,4),(4,)]:
            n=int(np.prod(shape))
            net.par.append(np.frombuffer(blob,'<f4',n,pos).reshape(shape))
            pos+=n*4
        nets.append(net)
    assert pos+32==len(blob)
    return nets,np.frombuffer(blob,'<f8',4,pos)

def scores(queries,raw):
    if len(queries)==0:return np.empty((0,80,16))
    return prior.p.measure(prior.narrow(queries),raw,prior.frozen)['net']
def first(g,q,i,rev):
    gal,order,lab=prior.m.split(i,rev)
    raw=g[gal].tobytes()
    assert len(raw)==1280
    u=q[order].transpose(1,0,2,3).reshape(480,4096)
    a=scores(u,raw)
    idx,ft,cf=prior.metrics(a)
    yes=cf>prior.cut
    rows=np.flatnonzero(~yes&(nets9[0](ft)[:,1]>ask9))
    return (raw,order,rows,u[rows],a[rows],idx,yes),np.tile(lab,3)
def decide(state,source,models,limits):
    raw,order,rows,u,a,idx,yes=state
    # Ek gözlemde ilk ölçümün seçmediği satırlar okunmuyor.
    v=source[order[rows%160],rows//160].reshape(-1,4096)
    relation=features(u,v)
    p=models[0](relation)
    secondary=models[1](relation)
    gate=p[:,0]>limits[0]
    simple=(relation[:,0]>limits[2])&(relation[:,0]<limits[3])
    shuffled=secondary[:,0]>limits[1]
    dup=np.all(u==v,axis=1)
    # Karşılaştırma amacıyla önceki yöntemin ikinci adayını da aynı satırlarda hesapla.
    j,ft=prior.combine(a,scores(v,raw))
    valid=(nets9[1](ft)[:,1]>accept9)&~dup
    def decision(allow):
        selected=idx.copy();keep=yes.copy()
        take=allow&valid
        selected[rows[take]]=j[take];keep[rows[take]]=True
        assert np.all(keep[yes]) and np.array_equal(selected[yes],idx[yes])
        return selected,keep
    calls={'old':np.ones(len(rows),dtype=bool),'guard':gate,'simple':simple,'shuffled':shuffled}
    votes=np.bincount(p.argmax(1),minlength=4).tolist()
    return {key:decision(vv) for key,vv in calls.items()},calls,votes,dup
def counts(y,pred,original,sl=slice(None)):
    idx,yes=pred
    y=y[sl];idx=idx[sl];yes=yes[sl];old=original[sl]
    z=prior.base.counts(y,idx,yes,.5)
    after=np.where(yes,idx,-1)
    z.update(fixed=int(sum((old!=y)&(after==y))),spoiled=int(sum((old==y)&(after!=y))),
             changed=int(sum(old!=after)))
    assert z['total']==int(sum(old==y))+z['fixed']-z['spoiled']
    return z
def test(g,q,extras,i,reverse,blob):
    """İlk kararlar bir kez. Sözlük anahtarları yalnız rapordaki koşul adları."""
    assert g.shape==(160,16) and q.shape==(160,3,16,256) and q.dtype==g.dtype==np.uint8
    models,limits=load(blob)
    state,y=first(g,q,i,reverse)
    rows=state[2];idx,yes=state[-2:]
    original=np.where(yes,idx,-1)
    out={'first':counts(y,(idx,yes),original),'asked':len(rows)}
    for key,source in extras.items():
        assert source.shape==q.shape and source.dtype==q.dtype
        pred,calls,votes,dup=decide(state,source,models,limits)
        row={k:counts(y,decision,original) for k,decision in pred.items()}
        row.update(passed=int(calls['guard'].sum()),simple_passed=int(calls['simple'].sum()),
                   shuffled_passed=int(calls['shuffled'].sum()),copies=int(dup.sum()),predicted=votes)
        row['by_kind']={}
        for j,kind in enumerate(('ends','middle','white')):
            sl=slice(j*160,(j+1)*160)
            part=(rows//160)==j
            row['by_kind'][kind]={'asked':int(part.sum()),'passed':int(sum(part&calls['guard'])),
                                  'old':counts(y,pred['old'],original,sl),'guard':counts(y,pred['guard'],original,sl)}
        out[key]=row
    return out

def valid(u,v,blob):
    """İki filtrelenmemiş n × 4096 sorgu. Özdeş kopya, eski sabit kural gereği geçmez."""
    assert u.dtype==v.dtype==np.uint8 and u.shape==v.shape and u.shape==(len(u),4096)
    if not len(u):return np.empty(0,bool)
    models,limits=load(blob)
    return (models[0](features(u,v))[:,0]>limits[0])&np.any(u!=v,axis=1)

def run(dest):
    source=module('obs10',ROOT/'veri'/'kaynak.py')
    past={k:source.oku(k) for k in (1,2)}
    net=train(training(past[1]))
    tune=training(past[2])
    limits=thresholds(net,tune)
    blob=save(net,limits)
    dest.write_bytes(blob)
    raw=dest.read_bytes()
    assert raw==blob
    nets,t=load(raw)
    assert all(np.array_equal(a(tune[0]),b(tune[0])) for a,b in zip(net,nets)) and np.array_equal(t,limits)
    out={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
         'prior_sha256':hashlib.sha256(blob9).hexdigest(),'thresholds':limits,
         'order':list(TYPES),'calibration':{}}
    for key in TYPES:
        u=past[2][1].reshape(-1,4096);v=past[2][2][key].reshape(-1,4096)
        z=features(u,v)
        assert np.array_equal(z,features(v,u))
        take=valid(u,v,raw)
        assert np.array_equal(take,valid(v,u,raw))
        out['calibration'][key]={'accepted':int(take.sum()),'examined':len(take)}
    for i in (2,5):
        part=past[i] if i in past else source.oku(i)
        out[str(i)]={}
        for rev,label in enumerate(('main','reverse')):
            tables=out[str(i)][label]=test(*part,i,bool(rev),raw)
            if i==5:
                prior_counts=json.loads((ROOT/'onceki'/'son'/(label+'.json')).read_text())['repeat']['learned']['noise']
                assert all(v==prior_counts[k] for k,v in tables['independent']['old'].items() if k!='changed')
                assert tables['asked']==prior_counts['asked']
            for key in TYPES:
                print(i,label,key,tables['asked'],tables[key]['passed'],tables[key]['old']['total'],
                      tables[key]['guard']['total'],tables[key]['guard']['false'],flush=True)
    return out
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    cli.add_argument('--weights',type=Path,default=HERE/'agirlik.bin')
    args=cli.parse_args()
    args.output.write_text(json.dumps(run(args.weights),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf8')
