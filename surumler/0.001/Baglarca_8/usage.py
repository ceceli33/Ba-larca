"""Optional slow weakening of unused lateral contacts, after consolidation.

An epoch is an observation window chosen by the caller, not wall-clock time.
An endpoint counts as used if it helped produce an accepted output.
Do not call observe() during a read-only evaluation.
"""
from pathlib import Path
import numpy as np
from model import M,D,Net

class Activity:
    def __init__(self,net):
        self.net=net
        self.age=np.zeros((M,D),'u1')
    def begin(self):
        np.minimum(self.age.astype('i2')+1,255,out=self.age,casting='unsafe')
    def observe(self,c,cues):
        # Record the accepted winning cells. Neither cue nor prediction is saved.
        total=0
        for j in range(0,len(cues),96):
            q=cues[j:j+96]
            for width in (40,160):
                if not len(q):break
                u,h,s,d=self.net.compete([c],q[:,None],width)
                _,ok=self.net.recall(c,q,width=width)
                idx=np.arange(len(q)),d.argmin(1)
                # In the narrow pass recall can have retried. Assign a hit to
                # the narrow winner only if it passed that pass's full gate.
                if width==40:
                    other=(u!=u[idx][:,None])|(np.sort(h,axis=2)!=np.sort(h[idx],axis=1)[:,None]).any(2)
                    gap=np.where(other,d,1e9).min(1)-d[idx]
                    y=(self.net.layers()[1][u[idx][:,None],h[idx]]*s[idx][:,:,None,None]).sum(1)
                    ok&=(d[idx]<=42*np.count_nonzero(q,axis=1))&(gap>48)
                    ok&=np.abs(y-np.rint(y)).max((1,2))<.25
                self.age[u[idx][ok,None],h[idx][ok]]=0
                total+=int(ok.sum())
                q=q[~ok]
        return total
    def rest(self,guard=True):
        # Both endpoints absent in two windows. Keep directly coupled cells.
        b=self.net.b
        stale=self.age>=2
        mask=stale[:,:,None]&stale[:,None,:]&(self.net.g==0)&(b!=0)
        if guard:mask&=np.abs(b.astype('i4'))<=24
        b[mask]=np.trunc(b[mask]/2).astype('i2')
        self.net._cache=None
        return int(mask.sum()//2)
    def save(self,directory):
        p=Path(directory)
        self.net.save(p/'bag8.bin')
        (p/'age.bin').write_bytes(self.age.tobytes())
    @classmethod
    def load(cls,directory):
        p=Path(directory)
        a=cls(Net.load(p/'bag8.bin'))
        a.age[:]=np.frombuffer((p/'age.bin').read_bytes(),'u1').reshape(M,D)
        return a
