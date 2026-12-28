"""DK3-T01, T02. Sözcüklerle tek tek eşlenmeyen, sahne düzeyinde zayıf gözetim."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import json,sys,argparse,struct
import numpy as np
from sklearn.datasets import load_digits
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from ses_kontrol import samples,KNOWN,NEW
WORDS=np.array('sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split())
def norm(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-10)
def back(d,u,x):
    return (d-(d*u).sum(1,keepdims=True)*u)/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-10)

def grouped(seed):
    # Yalnız simülatör bu etiketleri görür. Her sahne üç ayrı tür içerir.
    rng=np.random.default_rng(seed)
    x,y=load_digits(return_X_y=True)
    (a,b,_),(q,qa,person)=samples()
    orders=np.concatenate([np.stack([np.roll(perm,j) for j in (0,1,2)],axis=1)
                         for perm in [rng.permutation(10) for _ in range(40)]])
    assert len(orders)==400 and (np.bincount(orders.ravel())==120).all()
    def draw(data,labels):
        idx=np.zeros(orders.shape,int)
        for k in range(10):
            pool=np.flatnonzero(labels==k)
            seq=np.concatenate([rng.permutation(pool) for _ in range((120+len(pool)-1)//len(pool))])
            idx[orders==k]=seq[:120]
        idx=np.take_along_axis(idx,rng.random(idx.shape).argsort(1),axis=1)
        return data[idx.ravel()],labels[idx.ravel()]
    v,yv=draw(x[:1250],y[:1250])
    s,ys=draw(a,b)
    vocab=WORDS[rng.permutation(10)]
    lookup=np.array([list(vocab).index(w) for w in WORDS])
    group=np.eye(10)[lookup[orders]].mean(1)
    assert all((np.sort(t.reshape(-1,3),axis=1)==np.sort(orders,axis=1)).all() for t in (yv,ys))
    targets=dict(single=[np.eye(10)[lookup[k]] for k in (yv,ys)],
                 triple=[np.repeat(group,3,axis=0) for _ in range(2)],
                 shuffled=[np.repeat(group[rng.permutation(len(group))],3,axis=0) for _ in range(2)])
    tests={'image':(0,x[1250:],lookup[y[1250:]])}
    for key,who in [('known',KNOWN),('unseen',NEW)]:
        flag=np.isin(person,who)
        tests[key]=(1,q[flag],lookup[qa[flag]])
    return [v,s],targets,tests,vocab

def scaled(x,mu,sd): return ((x-mu)/sd).clip(-5,5)
def fit(inputs,targets,seed):
    # Eğitimde hedef olasılıkları ve duyusal matrisler bulunur. Doğru sınıf indeksi yoktur.
    rng=np.random.default_rng(seed+132)
    means=[];xs=[];params=[]
    for x in inputs:
        mu=x.mean(0);sd=np.maximum(.05*x.std(0).max(),x.std(0))
        means.extend([mu,sd]);xs.append(scaled(x,mu,sd))
        params.extend([rng.normal(0,x.shape[1]**-.5,(x.shape[1],64)),np.zeros(64),
                       rng.normal(0,64**-.5,(64,32)),np.zeros(32)])
    params.append(rng.normal(0,32**-.5,(10,32)))
    m=[np.zeros_like(p) for p in params];v=[np.zeros_like(p) for p in params];t=0
    for _ in range(16):
        for ids in np.array_split(rng.permutation(len(inputs[0])),20):
            t+=1
            anchors=norm(params[-1]);danchor=0;grads=[]
            for d,X in enumerate(xs):
                x=X[ids];y=targets[d][ids]
                w,b,u,c=params[d*4:d*4+4]
                h=np.tanh(x@w+b);z=h@u+c; emb=norm(z)
                scores=7*emb@anchors.T
                prob=np.exp(scores-scores.max(1,keepdims=True))
                ds=7*(prob/prob.sum(1,keepdims=True)-y)/len(ids)/2
                danchor=danchor+ds.T@emb
                dz=back(ds@anchors,emb,z)
                dh=(dz@u.T)*(1-h*h)
                grads.extend([x.T@dh,dh.sum(0),h.T@dz,dz.sum(0)])
            grads.append(back(danchor,anchors,params[-1]))
            for j,g in enumerate(grads):
                m[j]=.9*m[j]+.1*g
                v[j]=.999*v[j]+.001*g*g
                params[j]-=.004*(m[j]/(1-.9**t))/(np.sqrt(v[j]/(1-.999**t))+1e-8)
    return [*means,*params]
def blob(model,vocab):
    header=struct.pack('<4sHHHH',b'BAG3',64,130,64,32)
    return header+b'\0'.join(w.encode() for w in vocab)+b'\0'+b''.join(a.astype('<f4').tobytes() for a in model)
def reload(raw):
    assert struct.unpack_from('<4sHHHH',raw)==(b'BAG3',64,130,64,32)
    fields=raw[12:].split(b'\0',10)
    vocab=[s.decode() for s in fields[:10]]
    y=fields[10];pos=0;model=[]
    for shape in [(64,),(64,),(130,),(130,),(64,64),(64,),(64,32),(32,),
                  (130,64),(64,),(64,32),(32,),(10,32)]:
        count=int(np.prod(shape))
        model.append(np.frombuffer(y,'<f4',count,pos).reshape(shape).astype(float));pos+=4*count
    assert pos==len(y)
    return model,vocab
def project(model,d,x):
    mu,sd=model[2*d:2*d+2]
    w,b,u,c=model[4+4*d:8+4*d]
    return norm(np.tanh(scaled(x,mu,sd)@w+b)@u+c)
def encode(x,b):
    if b==32: return x.astype('<f4').tobytes()
    q=np.rint((np.clip(x/.50,-1,1)+1)*.5*(2**b-1)).astype('u1')
    return np.packbits((q[:,:,None]>>np.arange(b-1,-1,-1))&1).tobytes()
def decode(buf,b):
    if b==32:return norm(np.frombuffer(buf,'<f4').reshape(-1,32).astype(float))
    q=np.unpackbits(np.frombuffer(buf,'u1')).reshape(-1,32,b)@(1<<np.arange(b-1,-1,-1))
    return norm(q*2/(2**b-1)-1)
def predict(q,refs):
    scores=np.round(q@refs.T,12)
    sel=scores.argmax(1);sel[(scores.max(1,keepdims=True)==scores).sum(1)!=1]=-1
    return sel
def score(y,p):
    return dict(n=len(y),right=int((y==p).sum()),reject=int((p<0).sum()))
def measure(seed,export=None):
    data,targets,tests,vocab=grouped(seed)
    out={'seed':seed}
    for condition,goal in targets.items():
        raw=blob(fit(data,goal,seed),vocab)
        model,terms=reload(raw)
        assert terms==list(vocab) and blob(model,terms)==raw
        if export and condition=='triple':export.write_bytes(raw)
        rr={};refs=norm(model[-1])
        for key,(which,x,y) in tests.items():
            z=project(model,which,x);report={}
            for b in [1,2,4,32]:
                packed=encode(z,b)
                assert len(packed)==len(x)*4*b
                converted=decode(packed,b)
                p=predict(converted,refs);report[str(b)]=score(y,p)
                if b==4:
                    report['per_word']={w:score(y[y==i],p[y==i]) for i,w in enumerate(terms)}
                    report['first12']=[{'expected':terms[v],'chosen':terms[t] if t>=0 else None}
                                       for v,t in zip(y[:12],p[:12])]
            # Eğitimde gözlenen kümeler kullanılarak oluşturulan basit merkezler.
            tr=scaled(data[which],*model[2*which:2*which+2])
            center=norm(goal[which].T@norm(tr))
            report['centroid']=score(y,predict(norm(scaled(x,*model[2*which:2*which+2])),center))
            rr[key]=report
        out[condition]=rr
        out['model_bytes']=len(raw)
    return out
def run(out,export):
    result=[]
    for seed in range(3101,3106):
        r=measure(seed,export if seed==3101 else None);result.append(r)
        print(seed,[(c,[r[c][k]['4']['right'] for k in ('image','known','unseen')]) for c in ('single','triple','shuffled')],flush=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--model',type=Path);a=ap.parse_args()
    run(a.output,a.model)
