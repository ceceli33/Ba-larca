"""Bağlarca 8. Signed Hebbian traces, lateral relaxation and cue-driven competition."""
from pathlib import Path
import numpy as np

M,D,K=92,32,4
TR=np.triu_indices(D)
R=np.random.default_rng(808112).normal(size=(140,M+2*D))
S=4096
MAGIC=b'BAG8v1'
def quant(a):
    return np.clip(np.rint((a+a.swapaxes(-1,-2))*(S/2)),-32767,32767).astype('<i2')

def relax(g,b,steps):
    # Symmetric Newton-Schulz updates. No observations or cue inputs.
    for _ in range(steps):
        b=2*b-b@g@b
    return b

class Net:
    def __init__(self):
        self.w=np.zeros((M,D,140),'<i2')
        self.bias=np.zeros((M,D),'<i2')
        self.g=np.zeros((M,D,D),'i1')
        self.b=np.zeros((M,D,D),'<i2')
        self._cache=None
    def save(self,path):
        raw=MAGIC+self.w.tobytes()+self.bias.tobytes()
        for a in (self.g,self.b):
            raw+=a[:,TR[0],TR[1]].tobytes()
        Path(path).write_bytes(raw)
    @classmethod
    def load(cls,path):
        raw=Path(path).read_bytes()
        net=cls()
        off=len(MAGIC)
        if raw[:off]!=MAGIC: raise ValueError('BG8')
        for a in (net.w,net.bias,net.g,net.b):
            n=a.size if a is net.w or a is net.bias else M*len(TR[0])
            z=np.frombuffer(raw,a.dtype,count=n,offset=off)
            if a is net.w or a is net.bias: a[:]=z.reshape(a.shape)
            else:
                a[:,TR[0],TR[1]]=z.reshape(M,-1)
                a[:,TR[1],TR[0]]=z.reshape(M,-1)
            off+=z.nbytes
        if off!=len(raw): raise ValueError('length')
        return net
    def learn(self,x):
        if x.shape!=(5,28) or x.dtype!=np.int8: raise ValueError('int8[5,28]')
        self._cache=None
        a=x.ravel()@R/270.
        load=self.g.trace(axis1=1,axis2=2)//K
        # Recruit a small frontier of under-used populations.
        open_sets=np.flatnonzero(load.reshape(-1,4).min(1)<21)
        if len(open_sets):
            pool=open_sets[0]*4+np.arange(4)
        else:
            pool=np.arange(M)
        u=pool[(a[pool]-3*load[pool]).argmax()]
        p=self.g[u]
        drive=a[M:M+D]-4.*p.diagonal()
        active=[]
        for _ in range(K):
            q=drive.argmax()
            active.append(q)
            drive-=12.*np.abs(p[q])
            drive[q]=-1e9
        s=np.where(a[M+D:][active]>=0,1,-1).astype('i2')
        if p.diagonal().max()>=120: raise OverflowError('full population')
        p[np.ix_(active,active)]+=np.outer(s,s).astype('i1')
        self.w[u,active]+=s[:,None]*x.ravel()
        self.bias[u,active]+=s*100
        g=p.astype('d')
        b=g/np.abs(g).sum(1).max()**2
        self.b[u]=quant(relax(g,b,12))
        return int(u)
    def sleep(self,steps=6,decay=True,random_seed=None,block=None):
        self._cache=None
        sl=slice(None) if block is None else slice(block,block+1)
        g=self.g[sl].astype('d')
        b=self.b[sl]
        # Rebuild the bounded starting state from the persistent coactivity.
        # A pruned or rounded previous sleep is not a valid starting inverse.
        limit=np.maximum(1.,np.abs(g).sum(2).max(1))[:,None,None]
        b[:]=quant(relax(g,g/limit**2,12))
        # Only continue relaxation while a population has residual interference.
        for _ in range(steps):
            v=b.astype('d')/S
            err=np.abs(g-g@v@g).max((1,2))
            use=err>.006
            if not use.any(): break
            b[use]=quant(relax(g[use],v[use],1))
        # Weaken low-drive lateral contacts without direct coactivation.
        ii,jj=np.triu_indices(D,1)
        d=np.diagonal(g,axis1=1,axis2=2)
        amp=np.abs(b[:,ii,jj].astype(float))*np.sqrt(d[:,ii]*d[:,jj])
        take=(g[:,ii,jj]==0)&(amp<48)&(amp>0)
        if random_seed is not None:
            rng=np.random.default_rng(random_seed)
            for r in range(len(b)):
                eligible=np.flatnonzero((g[r,ii,jj]==0)&(amp[r]>0))
                take[r]=np.isin(np.arange(len(ii)),rng.choice(eligible,take[r].sum(),replace=False))
        ix,k=np.where(take)
        if decay:
            b[ix,ii[k],jj[k]]=0
            b[ix,jj[k],ii[k]]=0
        return len(ix)
    def layers(self):
        if self._cache is None:
            g=self.g.astype('d')
            b=self.b.astype('d')/S
            data=np.concatenate([self.w,self.bias[...,None]],axis=2)
            z=b@data
            for _ in range(2): z+=b@(data-g@z)
            w=self.w.reshape(M*D,5,28).astype('f')
            w=w/np.maximum(1,np.linalg.norm(w,axis=2,keepdims=True))
            self._cache=w,z[:,:,:140].astype('f').reshape(M,D,5,28),z[:,:,140].astype('f')
        return self._cache
    def compete(self,cs,x,width):
        w,z,bias=self.layers()
        n=len(x)
        q=x.astype('f')
        drive=sum(q[:,i]@w[:,c].T for i,c in enumerate(cs))
        a=np.argpartition(np.abs(drive),-width,axis=1)[:,-width:]
        u=a//D
        h=a%D
        score=drive.reshape(n,M,D)[np.arange(n)[:,None],u]
        row=np.arange(n)[:,None],np.arange(width)
        sign=np.where(score[(*row,h)]>=0,1,-1)
        cells=[h]; signs=[sign]
        support=np.sign(self.g[u,h])*sign[:,:,None]
        support[(*row,h)]=0
        valid=np.ones_like(h,bool)
        for k in range(1,K):
            val=np.where(support!=0,score*support,-1e8)
            if k==1:
                best=val.argmax(2)
                val[(*row,best)]=-1e8
                j=np.concatenate((best,val.argmax(2)),1)
                u,h,score,support,valid,sign=[np.concatenate((t,t),1) for t in (u,h,score,support,valid,sign)]
                cells=[h]; signs=[sign]
                row=np.arange(n)[:,None],np.arange(2*width)
            else: j=val.argmax(2)
            sg=support[(*row,j)]
            cells.append(j); signs.append(sg)
            valid&=sg!=0
            if k<K-1:
                support*=(support==np.sign(self.g[u,j])*sg[:,:,None])
                support[(*row,j)]=0
        h=np.stack(cells,2)
        s=np.stack(signs,2).astype('f')
        dist=np.zeros((n,2*width),'f')
        for i,c in enumerate(cs):
            y=(z[:,:,c][u[:,:,None],h]*s[:,:,:,None]).sum(2)
            dist+=np.sum(((y-q[:,i,None])*(q[:,i,None]!=0))**2,axis=2)
        polarity=(bias[u[:,:,None],h]*s).sum(2)
        dist[(~valid)|(np.abs(polarity-100)>5)]=1e9
        return u,h,s,dist
    def recall(self,c,x,context=None,width=40):
        cs=[c] if context is None else [c,3]
        a=x[:,None] if context is None else np.stack([x,context],1)
        if x.dtype!=np.int8 or x.shape!=(len(x),28) or c not in range(5): raise ValueError('cue')
        if context is not None and (context.shape!=x.shape or context.dtype!=np.int8 or c==3):
            raise ValueError('context')
        if len(x)>128:
            chunks=[self.recall(c,x[i:i+128],None if context is None else context[i:i+128],width) for i in range(0,len(x),128)]
            return tuple(np.concatenate(v) for v in zip(*chunks))
        u,h,s,d=self.compete(cs,a,width)
        idx=np.arange(len(x)),d.argmin(1)
        other=(u!=u[idx][:,None])|(np.sort(h,axis=2)!=np.sort(h[idx],axis=1)[:,None]).any(2)
        gap=np.where(other,d,1e9).min(1)-d[idx]
        y=(self.layers()[1][u[idx][:,None],h[idx]]*s[idx][:,:,None,None]).sum(1)
        ok=(d[idx]<=42*np.count_nonzero(a,axis=(1,2)))&(gap>48)
        ok&=(np.count_nonzero(a,axis=2)>=12).all(1)
        ok&=np.abs(y-np.rint(y)).max((1,2))<.25
        out=np.clip(np.rint(y),-128,127).astype('i1')
        if width==40:
            # A second, wider activation only when the first pass is uncertain.
            retry=(~ok)&(np.count_nonzero(x,axis=1)>=12)
            if retry.any():
                out[retry],ok[retry]=self.recall(c,x[retry],None if context is None else context[retry],160)
        return out,ok
    def many(self,x):
        if x.shape!=(28,) or x.dtype!=np.int8: raise ValueError('cue')
        if np.count_nonzero(x)<12:return np.empty((0,5,28),'i1')
        u,h,s,d=self.compete([0],x[None,None],384)
        select=d[0]<=42*np.count_nonzero(x)
        y=(self.layers()[1][u[0,select,None],h[0,select]]*s[0,select,:,None,None]).sum(1)
        y=y[np.abs(y-np.rint(y)).max((1,2))<.25]
        return np.unique(np.clip(np.rint(y),-128,127).astype('i1'),axis=0)

if __name__=='__main__':
    import json,sys
    net=Net.load(Path(__file__).with_name('bag8.bin'))
    def cue(a):
        v=np.asarray(a)
        if v.dtype.kind not in 'iu' or v.shape!=(28,) or v.min()<-128 or v.max()>127:
            raise ValueError('28 signed bytes required')
        return v.astype('i1')
    for line in sys.stdin:
        obj=json.loads(line)
        c=obj['kanal']
        if type(c)!=int or c not in range(5):raise ValueError('channel')
        x=cue(obj['ipucu'])
        if obj.get('coklu'):
            if c!=0:raise ValueError('sound only')
            print(json.dumps({'anilar':net.many(x).tolist()}),flush=True)
        else:
            p=cue(obj['mekan'])[None] if 'mekan' in obj else None
            y,ok=net.recall(c,x[None],p,width=256 if obj.get('genis') else 40)
            print(json.dumps({'tahmin':y[0].tolist(),'kabul':bool(ok[0])}),flush=True)
