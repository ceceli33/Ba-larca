"""Full-batch momentum learning; all six maps updated once on every round."""
import os
os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']=os.environ['MKL_NUM_THREADS']='1'
import numpy as np
from .bag6 import features,unit
WIDTH=1536
def init(x,seed):
    r=np.random.default_rng(431+seed)
    allx=x.reshape(len(x),140).astype('f')
    # Shared targets come from event content via a common random plane. No assigned codes.
    z=np.where(allx@r.standard_normal((140,64)).astype('f')>=0,1,-1).astype('f')
    assert len(np.unique(z,axis=0))==len(x)
    p=r.choice([-1.,1.],(28,WIDTH)).astype('f')
    a=r.uniform(-np.pi,np.pi,WIDTH).astype('f2').astype('f')
    q=r.choice([-1.,1.],(64,WIDTH)).astype('f')
    b=r.uniform(-np.pi,np.pi,WIDTH).astype('f2').astype('f')
    cue=x
    fixed=dict(p=np.packbits(p>0),a=a.astype('f2'),q=np.packbits(q>0),b=b.astype('f2'))
    targets=[z]*5+[allx]
    H=[features(cue[:,c],p,a,1.85) for c in range(5)]+[features(z,q,b,2.85)]
    W=[np.zeros((WIDTH,y.shape[1]),'f') for y in targets]
    V=[np.zeros_like(w) for w in W]
    rates=[]
    for h in H:
        # Power iteration estimates an input scale only. No target or matrix inversion.
        v=unit(r.standard_normal((1,WIDTH)).astype('f')).T
        for i in range(45):
            v=unit((h.T@(h@v)).T).T
        rates.append(float(2.85/(1.04*np.linalg.norm(h@v)**2)))
    return fixed,targets,H,W,V,rates

def update(state):
    fixed,targets,H,W,V,rates=state
    errs=[]
    for h,y,w,v,rate in zip(H,targets,W,V,rates):
        e=h@w-y
        errs.append(float(np.sqrt((e**2).mean())))
        v*=.83
        v-=rate*(h.T@e)
        w+=v
        assert np.isfinite(w).all()
    return errs

def pack(state):
    fixed,_,_,W,_,_=state
    w=np.stack(W[:5])
    d=W[5]
    u=np.maximum(np.abs(w).max(axis=1,keepdims=True)/127,1.e-9)
    v=np.maximum(np.abs(d).max(axis=0)/32767,1.e-9)
    return {**fixed,'w':np.rint(w/u).astype('i1'),'u':u,'d':np.rint(d/v).astype('<i2'),'v':v}

