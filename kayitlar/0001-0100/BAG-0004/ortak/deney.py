"""BAG-0004 • T04–06. Türkçe rakam kavramı, iki duyu izi ve tekil olay."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='1'
from pathlib import Path
import sys,json,csv,argparse,hashlib
import numpy as np
from sklearn.datasets import load_digits
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'veri'))
from hazirla import readings
VOC='sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split()
DIMS=(64,130)
K=80
SIZES=(4,8,16,32)
def one(x):return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-10)
def soft(x):
    e=np.exp(x-x.max(axis=1,keepdims=True))
    return e/e.sum(1,keepdims=True)
def std(x,params):
    return np.clip((x-params[0])/params[1],-4,4)
def train(x,y,seed):
    """İki ayrı duyusal ön uç, aynı on nesne adı. 64 tanh nöronu ve 10 skor."""
    r=np.random.default_rng(seed)
    p=[x.mean(0),np.maximum(.05*x.std(0).max(),x.std(0))]
    z=std(x,p)
    w=[r.normal(size=(x.shape[1],64))/np.sqrt(x.shape[1]),np.zeros(64),
       r.normal(size=(64,10))/8,np.zeros(10)]
    m=[np.zeros_like(v) for v in w];v=[np.zeros_like(a) for a in w];t=0
    for epoch in range(32):
        for ids in np.array_split(r.permutation(len(z)),(len(z)+39)//40):
            h=np.tanh(z[ids]@w[0]+w[1])
            delta=(soft(h@w[2]+w[3])-np.eye(10)[y[ids]])/len(ids)
            back=(delta@w[2].T)*(1-h*h)
            grad=[z[ids].T@back,back.sum(0),h.T@delta,delta.sum(0)]
            t+=1
            for j,g in enumerate(grad):
                m[j]=.9*m[j]+.1*g
                v[j]=.999*v[j]+.001*g*g
                w[j]-=.005*(m[j]/(1-.9**t))/(np.sqrt(v[j]/(1-.999**t))+1e-8)
    return p+w+[r.normal(size=(x.shape[1],240))]

def freeze(nets):
    head=b'B4V1'+b''.join(t.encode()+b'\0' for t in VOC)
    raw=head+b''.join(a.astype('<f4').tobytes() for net in nets for a in net)
    return raw

def thaw(raw):
    head=raw[4:].split(b'\0',10)
    assert raw[:4]==b'B4V1' and [w.decode() for w in head[:-1]]==VOC
    source=np.frombuffer(head[-1],'<f4').astype(float);pos=0
    nets=[]
    for d in DIMS:
        params=[]
        for shape in ((d,),(d,),(d,64),(64,),(64,10),(10,),(d,240)):
            end=pos+int(np.prod(shape))
            params.append(source[pos:end].reshape(shape));pos=end
        nets.append(params)
    assert pos==len(source)
    return nets

def source():
    x,y=load_digits(return_X_y=True)
    audio={};ident={}
    with open(HERE.parent/'veri/fsdd4.csv',encoding='utf8') as f:
        for role,tag,name,h,level,rep,*feats in csv.reader(f):
            key=(name,level,int(rep))
            assert key not in audio and len(feats)==130
            audio[key]=np.asarray(feats,float)
            assert ident.setdefault(name,(role,tag,h))==(role,tag,h)
    assert len(ident)==len({p[2] for p in ident.values()})==480 and len(audio)==2080
    assert len(np.unique(np.array([a for (n,l,r),a in audio.items() if l=='clean']),axis=0))==480
    for role,tag,d,name in readings():assert ident[name][:2]==(role,tag)
    inp=[(x[:1100],y[:1100])]
    ids=[(n,d) for role,tag,d,n in readings() if role=='train']
    inp.append((np.array([audio[n,'clean',0] for n,_ in ids]),np.array([d for n,d in ids])))
    splits={}
    used=list(map(tuple,x[:1100]))
    for role,left,right,seed in [('dev',1100,1450,41200),('test',1450,1797,41300)]:
        rng=np.random.default_rng(seed)
        indices=[rng.permutation(np.flatnonzero(y[left:right]==i)+left)[:16] for i in range(10)]
        subsets={}
        for which,tag in enumerate(['old','new']):
            items=[]
            for digit in range(10):
                names=[n for r,g,d,n in readings() if (r,g,d)==(role,tag,digit)]
                assert len(names)==8
                items.extend(zip(indices[digit][which*8:which*8+8],rng.permutation(names),[digit]*8))
            rng.shuffle(items)
            im=np.array([x[i] for i,n,d in items]);used.extend(map(tuple,im))
            subset={'y':np.array([d for i,n,d in items])}
            def sounds(level,rep):
                return np.array([audio[n,level,rep] for _,n,d in items])
            subset['clean']=(im,sounds('clean',0))
            for rep in range(1 if role=='dev' else 4):
                noise=rng.normal(size=im.shape)
                for level,scale in [('normal',1),('hard',3)]:
                    subset[level,rep]=(np.clip(im+scale*noise,0,16),sounds(level,rep))
            subsets[tag]=subset
        splits[role]=subsets
    assert len(set(used))==len(used)
    return inp,splits

def sense(nets,pair):
    result=[]
    for x,model in zip(pair,nets):
        z=std(x,model)
        h=np.tanh(z@model[2]+model[3])
        result.append((soft(h@model[4]+model[5]),one(z),one(z)@model[6]))
    return result

def write(sensed,B,mode='va',mix=False):
    # Her baytın ne anlam taşıdığı RAPOR.md'de. 15 değeri eksik sınıf.
    v,a=sensed
    iv,ia='v' in mode,'a' in mode
    labelv=v[0].argmax(1) if iv else np.full(len(v[0]),15)
    labela=a[0].argmax(1) if ia else np.full(len(a[0]),15)
    probs=(iv*v[0]+ia*a[0])/(int(iv)+int(ia))
    h=probs.argmax(1)+(int(iv)*16+int(ia)*32)+64*(labelv==labela)+128*(probs.max(1)>=.65)
    n=(B-2)*4
    if mix:
        signs=(iv*v[2][:,:2*n]+ia*a[2][:,:2*n])>=0
    else:
        signs=np.c_[iv & (v[2][:,:n]>=0),ia & (a[2][:,:n]>=0)]
    packed=np.c_[h,labelv+16*labela,np.packbits(signs,axis=1)].astype('u1').tobytes()
    assert len(packed)==len(h)*B
    return packed

def read(buf,B):
    assert len(buf)%B==0
    block=np.frombuffer(buf,'u1').reshape(-1,B)
    header=block[:,0]
    assert np.all((header&15)<10)
    signs=np.unpackbits(block[:,2:],axis=1).astype('i2')*2-1
    return header&15,signs

def hamming(q,g):
    return (q.shape[1]-q@g.T)//2
def metrics(g,q):
    n=q.shape[1]//2
    return hamming(q[:,:n],g[:,:n]),hamming(q[:,n:],g[:,n:])

def decide(d,t):
    # İki en düşük değer aynıysa adres bilinmiyor.
    idx=d.argmin(1);low=d.min(1)
    unique=(d==low[:,None]).sum(1)==1
    return np.where((low<=t)&unique,idx,-1)
def agree(v,a):return np.where((v==a)&(v>=0),v,-1)

def choose(d):
    # Sadece ayrı geliştirme kümesindeki 80 yeni olay. En fazla iki kabul.
    v=np.sort(d.min(1))[2]
    return float(np.nextafter(v,-np.inf)) if np.issubdtype(d.dtype,np.floating) else int(v)-1

def rotate(y):
    order=np.empty(len(y),int)
    for i in range(10):
        group=np.flatnonzero(y==i);order[group]=np.roll(group,1)
    assert (order!=np.arange(len(y))).all() and (y[order]==y).all()
    return order

def distances(g,q,B):
    y,z=read(write(g,B),B)
    p,x=read(write(q,B),B)
    dv,da=metrics(z,x)
    _,gm=read(write(g,B,mix=True),B)
    _,qm=read(write(q,B,mix=True),B)
    baseline=[1-np.round(u[1]@v[1].T,12) for u,v in zip(q,g)]
    return {'v':dv,'a':da,'sum':dv+da,'mix':hamming(qm,gm),'float_v':baseline[0],
            'float_a':baseline[1],'word':(p[:,None]!=y).astype(int)}

def run_scores(d,t):
    p={name:decide(mat,t[name]) for name,mat in d.items()}
    p['dual']=agree(p['v'],p['a'])
    p['float_dual']=agree(p['float_v'],p['float_a'])
    p['word']=decide(d['word'],0)
    return p
def transfer(z,x,p,y,seed):
    n=z.shape[1]//2
    out={}
    order=np.random.default_rng(seed).permutation(K)
    assert len(set(order))==K
    for src,part in [('v',slice(n,None)),('a',slice(None,n))]:
        dm=hamming(z[:,part],x[order,part])
        dst=decide(dm,1e9)
        for arm,links in [('live',np.arange(K)),('wrong',rotate(y))]:
            found=np.where(p[src]>=0,dst[links[p[src]]],-1)
            ret=np.where(found>=0,order[found],-1)
            out[src+'_'+arm]=dict(right=int((ret==np.arange(K)).sum()),other_same=int(((ret>=0)&(ret!=np.arange(K))&(y[ret]==y)).sum()),
                other_class=int(((ret>=0)&(y[ret]!=y)).sum()),reject=int((ret<0).sum()))
            assert sum(out[src+'_'+arm].values())==K
    return out

def total(rows):
    if isinstance(rows[0],dict):return {k:total([r[k] for r in rows]) for k in rows[0]}
    return int(sum(rows))

def scoring(B,dev,test):
    g=dev['old','clean']
    d=distances(g,dev['new','normal',0],B)
    t={k:choose(v) for k,v in d.items()}
    t['word']=0
    clean=test['old','clean']
    trainbuf=write(clean,B)
    gc,gs=read(trainbuf,B)
    y=test['old','y']
    gorder=np.arange(K)
    counts=[int((gc==i).sum()) for i in range(10)]
    out={'thresholds':t,'stored_concept':int((gc==y).sum()),'per_word':dict(zip(VOC,counts)),
         'semantics_only_unique':int(sum(a==1 for a in counts)),
         'dev_new_accept':{k:int((p>=0).sum()) for k,p in run_scores(d,t).items()}}
    for level in ('normal','hard'):
        rows=[]
        for rep in range(4):
            q=test['old',level,rep];nov=test['new',level,rep]
            rot=rotate(y)
            swap=[q[0],tuple(a[rot] for a in q[1])]
            # Tek tek sınıf doğruları, gürültülü sorgudan kavram okuma.
            sample={'concept':{},'arms':{}}
            for mode in ['v','a','va']:
                for tag,query in [('old',q),('new',nov)]:
                    concept,_=read(write(query,B,mode),B)
                    sample['concept'][mode+'_'+tag]=int((concept==test[tag,'y']).sum())
            p,other,conflict=[run_scores(distances(clean,query,B),t) for query in (q,nov,swap)]
            for name,r in p.items():
                known=r>=0;right=r==gorder
                curr=dict(right=int(right.sum()),wrong=int((known&~right).sum()),reject=int((~known).sum()),
                         joint=int((right&(gc[r]==y)).sum()),new_accept=int((other[name]>=0).sum()))
                if name not in ('v','a','float_v','float_a'):curr['false_pair']=int((conflict[name]>=0).sum())
                assert curr['right']+curr['wrong']+curr['reject']==K
                sample['arms'][name]=curr
            _,x=read(write(q,B),B)
            sample['transfer']=transfer(gs,x,p,y,4190+rep)
            # Galeri sırası karar için bir ipucu olmamalıdır.
            j=np.random.default_rng(9912+rep).permutation(K)
            shuffled=[tuple(a[j] for a in desc) for desc in clean]
            rev=run_scores(distances(shuffled,q,B),t)
            for name,ix in rev.items():assert (np.where(ix>=0,j[ix],-1)==p[name]).all()
            # Sadece tek duyu mevcutken kendi bitleriyle aynı sonuç.
            for name,sli in [('v',slice(None,(B-2)*4)),('a',slice((B-2)*4,None))]:
                _,x1=read(write(q,B,name),B)
                check=decide(hamming(x1[:,sli],gs[:,sli]),t[name])
                assert (check==p[name]).all()
            rows.append(sample)
        out[level]={'total':total(rows),'runs':rows}
    return out,trainbuf

def build():
    inp,splits=source()
    raw=freeze([train(x,y,4110+i) for i,(x,y) in enumerate(inp)])
    nets=thaw(raw);assert freeze(nets)==raw
    transformed={}
    for role,pools in splits.items():
        result={}
        for tag,u in pools.items():
            for k,pair in u.items():
                if k=='y':result[tag,'y']=pair
                elif k=='clean':result[tag,k]=sense(nets,pair)
                else:result[(tag,*k)]=sense(nets,pair)
        transformed[role]=result
    return raw,transformed

def run(args):
    raw,sets=build()
    if args.model:Path(args.model).write_bytes(raw)
    summary={'model_bytes':len(raw),'model_sha256':hashlib.sha256(raw).hexdigest(),
        'vocabulary':VOC,'seeds':[4110,4111,41200,41300],'sizes':{}}
    for B in SIZES:
        out,buf=scoring(B,sets['dev'],sets['test'])
        summary['sizes'][str(B)]=out
        if B==16 and args.gallery:
            Path(args.gallery).write_bytes(buf)
            assert Path(args.gallery).read_bytes()==buf
    Path(args.output).write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',required=True);p.add_argument('--model');p.add_argument('--gallery')
    run(p.parse_args())
