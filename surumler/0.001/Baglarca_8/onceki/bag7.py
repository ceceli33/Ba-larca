"""Bağlarca 7. Persistent binary synapses. No data generator or event index."""
import numpy as np
from pathlib import Path
from statistics import NormalDist

G,A,H,B=5,32,7,39
N=187
r=np.random.default_rng(7159)
# Fixed receptive fields. Their wiring is specified only by this program.
E=r.choice([-1,1],size=(140,G*5)).astype('f')
P=r.standard_normal((G,A,H,B)).astype('f')
def pairs():
    p=[]
    while len(p)<32:
        for i,j in r.permutation(28).reshape(-1,2):
            if (i,j) not in p and (j,i) not in p:p.append((i,j))
    return p[:32]
IJ=np.array([pairs() for _ in range(5)])
T=120/np.sqrt(28)*np.array([NormalDist().inv_cdf(i/16) for i in range(1,16)])
C=r.integers(256,size=(5,32))[:,:30]
U=r.standard_normal((28,16)).astype('f')
L=r.standard_normal((28,13)).astype('f')
V=r.standard_normal((13,32)).astype('f')[:,:30]
rg=np.random.default_rng(71591)
IJ=np.concatenate((IJ[:,:30],np.empty((5,30,1),int)),axis=2)
for channel in IJ:
    for row in channel:row[2]=rg.choice(np.setdiff1d(np.arange(28),row[:2]))

def code(event):
    return ((event.ravel() @ E > 0).reshape(G,5) @ (1<<np.arange(5))).astype(int)
def cells(z):
    act=P[np.arange(G),z].sum(1)
    return act.argmax(2)+B*np.arange(H)
def sense(c,a):
    q=np.searchsorted(T,a)
    i,j,k=IJ[c].T
    f=q[:,i]*16+q[:,j]
    f[:,:20]=(q[:,i]//2*32+q[:,j]//2*4+q[:,k]//4)[:,:20]
    return (f+C[c])%256+np.arange(30)*256
def sound(a):
    return np.argpartition(a@U,-3,axis=1)[:,-3:]
def place(a):
    return (a@L>0)@(1<<np.arange(13))
def bind(s,loc):
    # Fixed context modulation of auditory neurons.
    b=((loc[:,None]>>np.arange(13))&1)*2-1
    return (s+np.rint(40*(b@V)).astype(int))%256+np.arange(30)*256

ORDER=np.stack([r.permutation(1120) for _ in range(2)])
INV=np.argsort(ORDER)
MASK=np.array([sum(1<<i for i in range(64) if i&(1<<j)) for j in range(6)],'u8')
ALL=np.uint64(2**64-1)
def symbols(x):
    b=np.unpackbits(x.view('u1')).reshape(140,8).T.ravel()[ORDER]
    return np.hstack((b,b[:,711:713])).reshape(2,N,6)@(1<<np.arange(6))
def values(idx):
    b=((idx[:,:,None]>>np.arange(6))&1).reshape(len(idx),-1)[:,:1120]
    return np.packbits(b[:,INV[0]].reshape(-1,8,140).transpose(0,2,1).astype('u1'),axis=-1).reshape(-1,5,28).view('i1')
class Net:
    def __init__(self,shared=False):
        self.shared=shared
        self.w=np.zeros((7680,G),np.uint32)
        self.d=np.zeros((H*B,2,N),np.uint64)
        self.h=np.zeros((16,1024),np.uint8)
    def learn(self,x):
        # One update: co-activated synapses turn on. No past observations.

        assert x.shape==(5,28) and x.dtype==np.int8
        z=code(x)
        fired=[sense(c,x[c:c+1])[0] for c in range(5)]
        if self.shared:
            loc=place(x[3:4])
            fired[0]=bind(fired[0][None],loc)[0]
            fired.pop(3)
            self.h[sound(x[:1])[0],loc[0]//8] |= np.uint8(1<<(int(loc[0])%8))
        self.w[np.unique(fired)] |= np.left_shift(np.uint32(1),z.astype('u4'))
        self.d[cells(z[None])[0]] |= np.left_shift(np.uint64(1),symbols(x).astype('u8'))
    def save(self,p):
        Path(p).write_bytes(bytes([int(self.shared)])+self.w.astype('<u4',copy=False).tobytes()+self.d.astype('<u8',copy=False).tobytes()+self.h.tobytes())
    @classmethod
    def load(cls,p):
        b=Path(p).read_bytes()
        net=cls(bool(b[0]))
        offset=1
        for a in (net.w,net.d,net.h):
            a[:]=np.frombuffer(b,a.dtype.newbyteorder('<'),count=a.size,offset=offset).reshape(a.shape)
            offset+=a.nbytes
        assert len(b)==offset
        return net
    def address(self,f,valid):
        a=np.unpackbits(self.w[f].view('u1'),axis=-1,bitorder='little').reshape(-1,30,G,A)
        m=(a*valid[:,:,None,None]).sum(1,dtype='i2')
        top=m.max(2)
        return m.argmax(2),((m==top[:,:,None]).sum(2)==1).all(1)&(valid.sum(1)>=7)
    def read(self,z):
        a=np.bitwise_and.reduce(self.d[cells(z)],axis=1)
        # Reciprocal inhibition, six local feature detectors per population.
        out=np.zeros((len(z),N),int)
        ok=np.zeros(len(z),bool)
        ix=np.arange(len(z))
        for k in range(9):
            solo=(a&(a-np.uint64(1)))==0
            active=(~solo.all((1,2)))&(a!=0).all((1,2))
            out[ix]=np.bitwise_count((a[:,0]&(-a[:,0]))-np.uint64(1))%64
            possible1=(a[:,:,:,None]&MASK)!=0
            possible0=(a[:,:,:,None]&~MASK)!=0
            feedback=(possible1.astype('i1')-possible0.astype('i1')).reshape(len(a),2,-1)
            vote=np.stack([feedback[:,i,INV[i]] for i in range(2)],1)
            ok[ix]=solo.all((1,2))&(a!=0).all((1,2))&(vote[:,0]==vote[:,1]).all(1)
            ok[ix] &= (feedback[:,:,1120:]==feedback[:,:,711:713]).all((1,2))
            if k==8 or not active.any():break
            ix=ix[active]; vote=vote[active]; a=a[active]
            v=np.stack([vote[:,1-i,ORDER[i]] for i in range(2)],1)
            v=np.concatenate((v,v[:,:,711:713]),axis=2).reshape(-1,2,N,6)
            for j,mask in enumerate(MASK):
                a &= np.where(v[:,:,:,j]==1,mask,np.where(v[:,:,:,j]==-1,~mask,ALL))
        return values(out),ok
    def recall(self,c,x,loc=None):
        f=sense(c,x)
        if loc is not None:f=bind(f,loc)
        i,j,k=IJ[c].T
        valid=(x[:,i]!=0)&(x[:,j]!=0)
        valid[:,:20] &= x[:,k[:20]]!=0
        z,ok=self.address(f,valid)
        y,conf=self.read(z)
        a=x.astype('f')
        p=y[:,c].astype('f')*(x!=0)
        match=(a*p).sum(1)>=.80*np.maximum(1.,np.linalg.norm(a,axis=1)*np.linalg.norm(p,axis=1))
        if loc is not None:match &= place(y[:,3])==loc
        return y,ok&conf&match
    def many(self,x):
        u=np.bitwise_and.reduce(self.h[sound(x[None])[0]],axis=0)
        loc=np.flatnonzero(np.unpackbits(u,bitorder='little'))
        if len(loc)==0:return np.empty((0,5,28),'i1'),np.zeros(0,bool)
        return self.recall(0,np.repeat(x[None],len(loc),axis=0),loc)

if __name__=='__main__':
    import sys,json
    net=Net.load(Path(__file__).with_name('bag7.bin'))
    for line in sys.stdin:
        q=json.loads(line)
        a=np.array(q['ipucu'])
        if a.shape!=(28,) or a.dtype.kind not in 'iu' or a.min()<-128 or a.max()>127:
            raise ValueError('int8[28]')
        c=q['kanal']
        if type(c)!=int or c not in range(5):raise ValueError('kanal')
        if net.shared and c==0:
            y,ok=net.many(a.astype('i1'))
            print(json.dumps({'anilar':y[ok].tolist()}))
        else:
            y,ok=net.recall(c,a.astype('i1')[None])
            print(json.dumps({'tahmin':y[0].tolist(),'kabul':bool(ok[0])}))
