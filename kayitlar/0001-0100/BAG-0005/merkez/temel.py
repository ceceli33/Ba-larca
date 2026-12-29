"""BAG-0004 R01 çekirdeği. T01 ve izlerin aynı şekilde üretilmesi için alınan bölüm."""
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

def fresh(splits,previous=None):
    final=previous is not None
    audio={};ident={}
    with open(HERE.parent/('veri/yeni.csv' if final else 'veri/ek.csv'),encoding='utf8') as f:
        for role,tag,name,h,level,rep,*feats in csv.reader(f):
            assert role==('last' if final else 'verify')
            key=(name,level,int(rep))
            assert key not in audio and len(feats)==130
            audio[key]=np.array(feats,float)
            assert ident.setdefault(name,(tag,h))==(tag,h)
    with open(HERE.parent/'veri/fsdd4.csv',encoding='utf8') as f:old={row[3] for row in csv.reader(f)}
    if final:
        with open(HERE.parent/'veri/ek.csv',encoding='utf8') as f:old.update(row[3] for row in csv.reader(f))
    assert len(old)==(640 if final else 480) and len(ident)==160
    assert len(old|{h for t,h in ident.values()})==len(old)+160
    assert len(audio)==1440
    for role,t,d,n in readings(True,final):assert ident[n][0]==t
    x,y=load_digits(return_X_y=True)
    used=set(map(tuple,x[:1450]))
    for tag in ['old','new']:used.update(map(tuple,splits['test'][tag]['clean'][0]))
    if final:
        used=set(map(tuple,x[:1100]))
        for tag in ('old','new'):
            for part in splits.values():used.update(map(tuple,part[tag]['clean'][0]))
            used.update(map(tuple,previous[tag,'clean'][0]))
        assert len(used)==1580
    rng=np.random.default_rng(51005 if final else 41700)
    indices=[rng.permutation([int(j) for j in np.where(y==d)[0] if j>=(1100 if final else 1450) and tuple(x[j]) not in used])[:16] for d in range(10)]
    assert all(len(v)==16 for v in indices)
    data={}
    for side,tag in enumerate(['old','new']):
        items=[]
        for d in range(10):
            names=[n for r,t,i,n in readings(True,final) if t==tag and i==d]
            items.extend(zip(indices[d][side*8:side*8+8],rng.permutation(names),[d]*8))
        rng.shuffle(items)
        im=np.array([x[i] for i,n,d in items]);gold=np.array([d for i,n,d in items])
        for a in im:
            assert tuple(a) not in used
            used.add(tuple(a))
        data[tag,'y']=gold
        def wav(level,rep):return np.array([audio[n,level,rep] for i,n,d in items])
        data[tag,'clean']=(im,wav('clean',0))
        for r in range(4):
            noise=rng.normal(size=im.shape)
            for level,scale in [('normal',1),('hard',3)]:
                data[tag,level,r]=(np.clip(im+noise*scale,0,16),wav(level,r))
    return data

def weighted(nets,tr,n):
    # İlk n eksende varyans farkını kısmen azalt. İşaret yönlerini sabitle.
    mat=[]
    for i,model in enumerate(nets):
        x=tr[i][0]
        z=one(std(x,model) if i else x-model[0])
        u,e,_=np.linalg.svd(z.T@z)
        col=np.arange(min(n,u.shape[1]))
        base=u[:,col]*np.sign(u[np.abs(u[:,col]).argmax(0),col])
        # n>d ise d×n dik satırlar.
        if n<=x.shape[1]:
            rot=np.linalg.qr(model[-1][:n,:n])[0]
        else:
            rot=np.linalg.qr(model[-1][:,:n].T)[0].T
        assert rot.shape==(len(col),n)
        w=base/np.maximum(e[col],.01*e[0])**.25 @ rot
        mat.append(w.astype('<f4'))
    return mat

def compact(nets,mat):
    h=b'B4R1'+b''.join(w.encode()+b'\0' for w in VOC)
    return h+b''.join(x.astype('<f4').tobytes() for p,W in zip(nets,mat) for x in [*p[:-1],W])

def unpack(buf,dim=56):
    fields=buf[4:].split(b'\0',10)
    assert buf[:4]==b'B4R1' and [x.decode() for x in fields[:-1]]==VOC
    vec=np.frombuffer(fields[-1],'<f4').astype(float);pos=0
    nets=[]
    for d in (64,130):
        p=[]
        for shape in ((d,),(d,),(d,64),(64,),(64,10),(10,),(d,dim)):
            end=pos+int(np.prod(shape));p.append(vec[pos:end].reshape(shape));pos=end
        nets.append(p)
    assert pos==len(vec)
    return nets

def signals(nets,pair):
    src=sense(nets,pair)
    return [(s[0],s[1],one((pair[0]-nets[0][0])@nets[0][-1]) if i==0 else one(s[2]))
            for i,s in enumerate(src)]

def chart(query,signs,kind,n):
    vals=[]
    for j,z in enumerate(query):
        sec=signs[:,j*n:(j+1)*n]
        assert kind=='soft'
        vals.append(np.round(one(z[2][:,:n])@one(sec).T,10))
    return vals
