"""Bağlarca 9. Girdilerden bağımsız sabit izdüşüm, işaretli ortak yazma ve yanal okuma."""
import hashlib
from pathlib import Path
import numpy as np

M,D,K=132,32,4
R=np.random.default_rng(808112).normal(size=(140,M+2*D))
T=np.triu_indices(D)
F=np.triu_indices(D,1)
U=np.triu_indices(K,1)
MAGIC=b'BAG9v1'
NW=M*D*140*11//8
SIZE=len(MAGIC)+NW+M*(2*D+len(T[0])+len(F[0])+1)+32

def pack(w):
    if w.min() < -1024 or w.max() > 1023:
        raise OverflowError("11 bit")
    a=w.ravel().astype('<u2').view('u1').reshape(-1,2)
    bits=np.unpackbits(a,axis=1,bitorder='little')[:,:11]
    return np.packbits(bits,bitorder='little').tobytes()

def unpack(raw):
    z=np.unpackbits(np.frombuffer(raw,'u1'),bitorder='little').reshape(-1,11)
    v=np.packbits(z,axis=1,bitorder='little').view('<u2').reshape(M,D,140)
    return ((v.astype('i2')^1024)-1024)

def _check(a,shape):
    if not isinstance(a,np.ndarray) or a.dtype!=np.int8 or a.shape!=shape:raise ValueError('int8, shape')

def support(g,pinv):
    # Üçgenleri yalnız yerel, işaretçe uyumlu komşulara genişlet.
    i,j=np.where(np.triu(g,1)!=0)
    col=np.arange(D)
    k0,k=np.where((col>j[:,None]) & (g[i]*g[j]==g[i,j,None]))
    i,j=i[k0],j[k0]
    l0,l=np.where((col>k[:,None]) & (g[i]*g[j]==g[i,j,None]) &
                  (g[i]*g[k]==g[i,k,None]))
    h=np.stack([i[l0],j[l0],k[l0],l],1)
    s=np.ones_like(h,dtype='f8')
    s[:,1:]=g[h[:,:1],h[:,1:]]
    # Gerçek bir etkinlik tam satır derecesinde kaldıraç değeri 1 taşır.
    z=(pinv[h]*s[:,:,None]).sum(1)
    leverage=(np.take_along_axis(z,h,axis=1)*s).sum(1)
    v=z@g
    np.add.at(v,(np.arange(len(v))[:,None],h),-s)
    ok=(np.abs(leverage-1)<1e-6)&(np.abs(v).max(1)<1e-6)
    return h[ok],s[ok]

class Net:
    def __init__(self):
        self.w=np.zeros((M,D,140),'i2')
        self.b=np.zeros((M,D),'i1')
        self.g=np.zeros((M,D,D),'i1')
        self.depth=np.zeros((M,D,D),'u1')
        self.age=np.zeros((M,D),'u1')
        self.mode=np.zeros(M,'u1')
        self._cache=None

    def dump(self):
        raw=(MAGIC+pack(self.w)+self.b.tobytes()+self.g[:,T[0],T[1]].tobytes()+
             self.depth[:,F[0],F[1]].tobytes()+self.age.tobytes()+self.mode.tobytes())
        return raw+hashlib.sha256(raw).digest()

    def save(self,path):
        Path(path).write_bytes(self.dump())

    @classmethod
    def load(cls,path):
        raw=Path(path).read_bytes()
        if len(raw)!=SIZE or not raw.startswith(MAGIC) or hashlib.sha256(raw[:-32]).digest()!=raw[-32:]:
            raise ValueError('BG9 integrity')
        n=cls()
        start=len(MAGIC)
        n.w=unpack(raw[start:start+NW])
        off=start+NW
        for a,t in [(n.b,None),(n.g,T),(n.depth,F),(n.age,None),(n.mode,None)]:
            k=M*len(t[0]) if t is not None else a.size
            v=np.frombuffer(raw,a.dtype,k,off)
            if t is not None:
                a[:,t[0],t[1]]=v.reshape(M,-1)
                a[:,t[1],t[0]]=v.reshape(M,-1)
            else:a[:]=v.reshape(a.shape)
            off+=v.nbytes
        if off!=SIZE-32 or n.mode.max()>1:raise ValueError('BG9 format')
        return n

    def learn(self,x):
        _check(x,(5,28))
        a=x.ravel()@R/270.
        load=self.g.trace(axis1=1,axis2=2)//K
        # Yük dengesi, tekrar eden kenarların ve zayıf derecenin engellenmesi.
        for u in np.argsort(3*load-a[:M],kind='stable'):
            if load[u]>=31:continue
            g=self.g[u]
            drive=a[M:M+D]-4*g.diagonal()
            drive[g.diagonal()>=7]=-np.inf
            cells=[]
            for _ in range(K):
                q=int(drive.argmax())
                if not np.isfinite(drive[q]):break
                cells.append(q)
                drive[g[q]!=0]=-np.inf
                drive[q]=-np.inf
            if len(cells)<K:continue
            s=np.where(a[M+D:][cells]>=0,1,-1).astype('i1')
            new=g.copy()
            new[np.ix_(cells,cells)]+=np.outer(s,s)
            if np.linalg.eigvalsh(new.astype('d'))[-(load[u]+1)]<1e-5:continue
            g[:]=new
            self.w[u,cells]+=s[:,None].astype('i2')*x.ravel()
            self.b[u,cells]+=s
            self.mode[u]=0
            self.depth[u]=0
            self.age[u,cells]=0
            self._cache=None
            return int(u)
        raise OverflowError('Uygun bağımsız dörtlü kalmadı')

    def sleep(self,decay=True,block=None):
        # B yeniden üretilebilir. Yalnızca düzeltme evresi ve zayıflatma kalıcıdır.
        sl=slice(None) if block is None else slice(block,block+1)
        self.mode[sl]=1
        self.depth[sl]=0
        self._cache=None
        if not decay:return 0
        g=self.g[sl].astype('d')
        p=np.linalg.pinv(g,hermitian=True,rcond=1e-12)
        d=g.diagonal(axis1=1,axis2=2)
        amp=np.abs(p)*np.sqrt(d[:,:,None]*d[:,None,:])
        take=(g==0)&(amp>1e-10)&(amp<48/4096)
        self.depth[sl][take]=255
        return int(take.sum()//2)

    def layers(self):
        if self._cache is not None:return self._cache
        g=self.g.astype('d')
        inv=np.linalg.pinv(g,hermitian=True,rcond=1e-12)
        B=inv.copy()
        wake=self.mode==0
        if wake.any():
            a=g[wake]
            b=a/np.maximum(1,np.abs(a).sum(2).max(1))[:,None,None]**2
            for _ in range(12):b=2*b-b@a@b
            B[wake]=b
        B*=np.exp2(-self.depth.astype('d'))
        B[self.depth==255]=0
        data=np.concatenate([self.w,100.*self.b[...,None]],axis=2)
        z=B@data
        for _ in range(2):z+=B@(data-g@z)
        # Geçici ağ topolojisi. Girdi satırı, olay anahtarı veya cevap dizisi tutulmaz.
        allh=[]; alls=[]
        for u in np.flatnonzero(g.trace(axis1=1,axis2=2)):
            h,s=support(g[u],inv[u])
            allh.append(h+u*D)
            alls.append(s)
        h=np.vstack(allh) if allh else np.empty((0,K),int)
        s=np.vstack(alls) if alls else np.empty((0,K))
        pol=(z[:,:,140].reshape(-1)[h]*s).sum(1)
        valid=np.abs(np.abs(pol)-100)<=5
        h=h[valid]
        s=s[valid]*np.sign(pol[valid,None])
        self._cache=(z[:,:,:140].reshape(M*D,5,28),h,s,B)
        return self._cache

    def _energy(self,cs,qs):
        z,h,s,_=self.layers()
        e=np.zeros((len(qs[0]),len(h)),dtype='d')
        # İpucunu karşılaştırmak için yalnız açık kanalı, 256 dörtlülük dilimlerde oku.
        for c,x in zip(cs,qs):
            q=x.astype('d')
            mask=(q!=0).astype('d')
            e+=np.sum(q*q,1)[:,None]
            for j in range(0,len(h),256):
                sl=slice(j,j+256)
                y=(z[:,c][h[sl]]*s[sl,:,None]).sum(1)
                e[:,sl]+=mask@(y*y).T-2*(q@y.T)
        return e

    def _read(self,c,x,context=None):
        z,h,s,_=self.layers()
        if not len(h):return np.zeros((len(x),5,28),'i1'),np.zeros(len(x),bool),np.zeros((len(x),4),int)
        cs,qs=([c],[x]) if context is None else ([c,3],[x,context])
        d=self._energy(cs,qs)
        i=np.arange(len(x))
        j=d.argmin(1)
        best=d[i,j].copy()
        d[i,j]=np.inf
        gap=d.min(1)-best
        y=(z[h[j]]*s[j,:,None,None]).sum(1)
        nn=np.stack([np.count_nonzero(q,axis=1) for q in qs],1)
        ok=(nn.min(1)>=12)&(best<=42*nn.sum(1))&(gap>48)
        ok&=(np.abs(y-np.rint(y)).max((1,2))<.25)
        return np.clip(np.rint(y),-128,127).astype('i1'),ok,h[j]

    def recall(self,c,x,context=None,observe=False):
        if c not in range(5) or not isinstance(x,np.ndarray) or x.ndim!=2:raise ValueError('cue')
        _check(x,(len(x),28))
        if context is not None:
            if c==3:raise ValueError('context')
            _check(context,x.shape)
        y=np.empty((len(x),5,28),'i1')
        ok=np.empty(len(x),bool)
        for i in range(0,len(x),256):
            t=slice(i,i+256)
            y[t],ok[t],wins=self._read(c,x[t],None if context is None else context[t])
            if observe:self.age.ravel()[wins[ok[t]]]=0
        return y,ok

    def many(self,x):
        _check(x,(28,))
        z,h,s,_=self.layers()
        if np.count_nonzero(x)<12:return np.empty((0,5,28),'i1')
        ok=self._energy([0],[x[None]])[0]<=42*np.count_nonzero(x)
        y=(z[h[ok]]*s[ok,:,None,None]).sum(1)
        a=y[np.abs(y-np.rint(y)).max((1,2))<.25]
        return np.unique(np.clip(np.rint(a),-128,127).astype('i1'),axis=0)

    def begin(self):
        self.age[:]=np.minimum(self.age.astype('i2')+1,255)

    def rest(self,guard=True):
        stale=self.age>=2
        B=self.layers()[3]
        mask=stale[:,:,None]&stale[:,None,:]&(self.g==0)&(np.abs(B)>1e-12)&(self.depth<254)
        if guard:mask&=np.abs(B)<=24/4096
        self.depth[mask]+=1
        self._cache=None
        return int(mask.sum()//2)
