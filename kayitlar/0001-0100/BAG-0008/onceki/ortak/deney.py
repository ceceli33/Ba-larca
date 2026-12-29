"""BAG-0007 T08–10. Küçük izden aday bulma ve gerektiğinde tekrar ölçme."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from pathlib import Path
import importlib.util, json, argparse, hashlib
HERE=Path(__file__).resolve().parent
src=HERE.parent/'kaynak'/'karar'
spec=importlib.util.spec_from_file_location('bag6',src/'deney.py')
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
SEED=7007

def softmax(z):
    p=np.exp(z-z.max(1,keepdims=True))
    return p/p.sum(1,keepdims=True)

class Net:
    """Tek gizli katman, çapraz entropi ve Adam. Kayıt float32, hesap float64."""
    def __init__(self,x,y,seed,nclass,width,epochs,batch,rate):
        rng=np.random.default_rng(seed)
        m=x.mean(0)
        s=x.std(0).clip(.01)
        z=(x-m)/s
        one=np.eye(nclass)[y]
        w=[rng.normal(size=(z.shape[1],width))/np.sqrt(z.shape[1]),np.zeros(width),
           rng.normal(size=(width,nclass))/np.sqrt(width),np.zeros(nclass)]
        a,b=[[np.zeros_like(p) for p in w] for _ in range(2)]
        t=0
        for _ in range(epochs):
            for j in np.array_split(rng.permutation(len(z)),int(np.ceil(len(z)/batch))):
                h=np.tanh(z[j]@w[0]+w[1])
                e=(softmax(h@w[2]+w[3])-one[j])/len(j)
                g=(e@w[2].T)*(1-h*h)
                t+=1
                for i,d in enumerate((z[j].T@g,g.sum(0),h.T@e,e.sum(0))):
                    a[i]=.9*a[i]+.1*d
                    b[i]=.999*b[i]+.001*d*d
                    w[i]-=rate*a[i]/(1-.9**t)/(np.sqrt(b[i]/(1-.999**t))+1e-8)
        self.par=[p.astype('<f4') for p in (m,s,*w)]
    def __call__(self,x):
        m,s,w,b,u,c=self.par
        return softmax(np.tanh((x-m)/s@w+b)@u+c)

def code(x,edges):
    return (x[...,None]>edges).sum(-1).astype('u1')
def pack(u):
    mat=u.reshape(len(u),16,4)
    buf=((mat[...,0]<<6)|(mat[...,1]<<4)|(mat[...,2]<<2)|mat[...,3]).tobytes()
    assert len(buf)==len(u)*16
    return buf
def unpack(buf):
    b=np.frombuffer(buf,'u1')
    return ((b[:,None]>>np.array([6,4,2,0]))&3).reshape(-1,8,8)
def cues(x,edges):
    # Ölçülen banttaki tabanı yalnız sorgudan tahmin et.
    v=np.sort(x,axis=2)
    floor=v[:,:,:2].mean(2,keepdims=True)
    mean=x.mean(2,keepdims=True)
    spread=x.std(2,keepdims=True)
    peak=v[:,:,-1:]
    c=[x, floor,mean,spread,peak,x-floor,x-mean,x-peak,
       np.exp(np.minimum(floor-x,0)),np.log(np.maximum(np.exp(x)-np.exp(floor),.01))]
    for t in edges.transpose(2,0,1):
        c.extend((x-t,x-np.logaddexp(t,floor),np.clip(x-np.logaddexp(t,floor),-1,1)))
    return np.stack(np.broadcast_arrays(*c),axis=-1).reshape(len(x)*64,-1)

def mean_power(x,y):
    if np.array_equal(x,y):return x.copy()
    return np.log((np.exp(x)+np.exp(y))*.5)

def reads(q):
    return np.concatenate([q[:,j] for j in (1,3,5,0)])
def repeat(q,idx):
    # Seçim sabitlendikten sonra yalnız istenen gözlemleri aç.
    assert (idx<480).all() and (idx>=0).all()
    return q[idx%160,2+2*(idx//160)]
def ranking(s):
    order=np.argsort(-s,axis=1,kind='stable')
    return order[:,0],np.take_along_axis(s,order,axis=1)
def digest(blocks):
    return hashlib.sha256(b''.join(p.tobytes() for p in blocks)).hexdigest()

class Student:
    def __init__(self,X,seed=SEED,shuffled=False):
        clean=X[0,:,0]
        self.edges=np.quantile(clean,[.45,.72,.90],axis=(0,2)).T[:,None,:].astype('<f4')
        # Bant başına önsel. Bir adayın sustuğu noktalar tek başına olumlu oy üretmesin.
        target=code(clean,self.edges)
        self.prior=np.eye(4)[target].mean((0,2)).astype('<f4')
        train=X[0].reshape(-1,8,8)
        y=np.repeat(target,7,axis=0).ravel()
        if shuffled:y=np.random.default_rng(702).permutation(y)
        self.cell=Net(cues(train,self.edges),y,seed,4,24,26,512,.007)
        views=[];correct=[]
        for rev in (False,True):
            gal,q,lab=old.split(X,1,rev)
            ref=self.store(gal)
            r=reads(q)
            z=repeat(q,np.arange(480))
            for u,labels in [(r,np.tile(lab,4)),(z,np.tile(lab,3)),(mean_power(r[:480],z),np.tile(lab,3))]:
                idx,feat=self.inspect(u,ref)
                views.append(feat)
                correct.append(idx==labels)
        self.trust=Net(np.vstack(views),np.concatenate(correct).astype(int),seed+100,2,8,25,128,.006)
        self.par=[self.edges,self.prior]+self.cell.par+self.trust.par
    def store(self,gallery):
        raw=pack(code(gallery,self.edges))
        ref=unpack(raw)
        assert np.array_equal(code(gallery,self.edges),ref)
        return ref
    def inspect(self,q,ref):
        p=self.cell(cues(q,self.edges)).reshape(-1,8,8,4)
        logp=np.log(p.clip(1e-8))
        logprior=np.log(self.prior.astype(float))[:,None,:]
        odds=logp-logprior
        expected=(odds*p).sum(-1)
        var=(p*(odds-expected[...,None])**2).sum(-1)
        onehot=np.eye(4)[ref].reshape(len(ref),-1)
        scores=odds.reshape(len(q),-1)@onehot.T
        idx,top=ranking(scores)
        best=top[:,0];gap=best-top[:,1]
        cell=np.take_along_axis(odds,ref[idx,...,None],axis=-1)[...,0]
        dev=(cell-expected).sum(2)
        exp=expected.sum((1,2))
        sd=np.sqrt(var.sum((1,2))).clip(.1)
        feat=np.c_[best,gap,best-exp,(best-exp)/sd,exp,sd,cell.min((1,2)),
                   dev.min(1),np.abs(dev).mean(1),top[:,0]-top[:,4]]
        return idx,feat
    def predict(self,q,ref):
        idx,f=self.inspect(q,ref)
        return idx,self.trust(f)[:,1],f

def calibrate(conf,y):
    a=np.sort(conf[:480][y[:480]<0])[-13]
    b=np.sort(conf[480:][y[480:]<0])[-5]
    return float(max(a,b))
def correctness(y,idx,conf,t):
    return np.where(y>=0,(idx==y)&(conf>t),conf<=t)
def counts(y,idx,conf,t):
    yes=conf>t
    right=(idx==y)&yes
    wrong=(idx!=y)&(y>=0)&yes
    miss=(y>=0)&~yes
    false=(y<0)&yes
    ok=correctness(y,idx,conf,t)
    assert (right|wrong|miss).sum()==(y>=0).sum()
    return {k:int(v) for k,v in dict(old=(y>=0).sum(),new=(y<0).sum(),first=(idx==y).sum(),
           right=right.sum(),wrong=wrong.sum(),reject=miss.sum(),false=false.sum(),total=ok.sum()).items()}
def table(y,idx,conf,t):
    out={k:counts(y[s],idx[s],conf[s],t) for k,s in [
        ('noise',slice(480)),('ends',slice(160)),('middle',slice(160,320)),
        ('white',slice(320,480)),('clean',slice(480,None))]}
    out['goal']=bool(out['noise']['right']>=192 and out['noise']['false']<=12 and out['clean']['false']<=4)
    return out

def select(rank,k=120):
    r=np.random.default_rng(7791).permutation(len(rank))
    return r[np.argsort(-rank[r],kind='stable')[:k]]
def active(q,ref,u,pred,y,t,model,shift):
    idx,conf,feat=pred
    a=conf[:480]
    strategies={'doubt':select(-abs(a-.5)), 'gap':select(-feat[:480,1]),
                'boundary':select(-abs(a-t)), 'copy':select(-abs(a-.5)), 'every':np.arange(480)}
    start=correctness(y[:480],idx[:480],a,t)
    base=counts(y[:480],idx[:480],a,t)
    out={}
    for k,take in strategies.items():
        assert len(np.unique(take))==len(take)
        j=idx[:480].copy();c=a.copy()
        extra=u[take] if k=='copy' else perturb(repeat(q,take),shift)
        j[take],c[take],_=model.predict(mean_power(u[take],extra),ref)
        after=correctness(y[:480],j,c,t)
        z=counts(y[:480],j,c,t)
        z.update(fixed=int(sum(~start&after)),spoiled=int(sum(start&~after)),delta=int(sum(after)-sum(start)),
                 by_kind=[int(sum(take//160==i)) for i in range(3)],requests=len(take),fresh=0 if k=='copy' else len(take))
        assert z['delta']==z['fixed']-z['spoiled']==z['total']-base['total']
        if k=='copy':assert np.array_equal(j,idx[:480]) and np.allclose(c,a,atol=1e-12,rtol=0)
        if k=='doubt':
            z['selected']=sorted(take.tolist())
            z['per_kind']={key:counts(y[m:m+160],j[m:m+160],c[m:m+160],t) for key,m in zip(old.KINDS,(0,160,320))}
        out[k]=z
    out['random_expect']=base['total']+.25*out['every']['delta']
    out['upper_bound']=base['total']+min(120,out['every']['fixed'])
    return out
def perturb(x,shift=False):
    if not shift:return x
    prev=np.concatenate([x[:,:,:1],x[:,:,:-1]],axis=2)
    return np.log(.75*np.exp(x)+.25*np.exp(prev))
def evaluate(model,X,extended=True):
    summary={'weights':digest(model.par),'bytes':sum(a.nbytes for a in model.par)}
    for name,group,rev,shift in [('cal',2,False,False),('main',3,False,False),('reverse',3,True,False),('shift',3,False,True)]:
        gal,q,lab=old.split(X,group,rev)
        u=perturb(reads(q),shift)
        y=np.tile(lab,4)
        ref=model.store(gal)
        idx,conf,features=model.predict(u,ref)
        if name=='cal':
            t=calibrate(conf,y)
            summary['threshold']=t
        if name=='main':
            assert len(set(np.frombuffer(pack(ref.astype('u1')),dtype='V16').tolist()))==80
            summary['gallery_sha256']=hashlib.sha256(pack(ref.astype('u1'))).hexdigest()
            j,c,f=model.predict(u,ref[::-1])
            assert np.array_equal(j,79-idx) and np.allclose(c,conf,rtol=0,atol=1e-10)
        summary[name]=table(y,idx,conf,t)
        if extended and name!='cal':
            summary[name]['second']=active(q,ref,u,(idx,conf,features),y,t,model,shift)
    return summary

def control(model,X):
    comparisons={}
    for k in ('distance','odds','old_neural','old_restricted'):
        out={}
        if k.startswith('old'):
            fn=old.methods(old.train_scorer(old.split(X,0)),None)['neural']
        for name,i,r in [('cal',2,False),('main',3,False),('reverse',3,True)]:
            gal,q,lab=old.split(X,i,r)
            u=reads(q)
            y=np.tile(lab,4)
            ref=model.store(gal)
            if k=='odds':
                idx,f=model.inspect(u,ref)
                c=f[:,0]
            elif k.startswith('old'):
                c,idx=old.top(fn(old.pairs(u,old.decode(old.pack(gal)))))
            else:
                z=code(u,model.edges).astype(float)
                score=-np.square(z[:,None]-ref[None]).sum((2,3))
                c,idx=old.top(score)
            if i==2:
                t=old.threshold(np.asarray(c[:480])[:,None],y[:480]) if k=='old_neural' else calibrate(c,y)
                out['threshold']=t
            out[name]=table(y,idx,c,t)
        comparisons[k]=out
    prior=json.loads((src/'sonuc.json').read_text())['T09']['neural']['main']
    for key in ['total','ends','middle','white','clean']:
        assert all(comparisons['old_neural']['main']['noise' if key=='total' else key][f]==v
                   for f,v in prior[key].items() if f!='passed')
    return comparisons
def run():
    X=old.data()
    model=Student(X)
    ans={'primary':evaluate(model,X),'controls':control(model,X),
         'shuffled':evaluate(Student(X,shuffled=True),X,False)}
    for part in ('cal','main','reverse','shift'):
        s=ans['primary'][part]
        print(part,s['noise'],s['clean'],s['white'],flush=True)
    for i in range(1,5):
        result=evaluate(Student(X,SEED+i),X)
        for k in ('main','reverse','shift'):
            m=result[k]
            m['second']={z:m['second'][z] for z in ('doubt','every')}
            del m['second']['doubt']['selected']
        ans['seed_'+str(SEED+i)]=result
    return ans
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    cli.parse_args().output.write_text(json.dumps(run(),sort_keys=True,indent=2)+'\n')
