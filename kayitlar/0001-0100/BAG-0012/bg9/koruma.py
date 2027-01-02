"""BG9 için ilk ölçümden sonra geliştirilen isteğe bağlı korumalı sürüm."""
import os,tempfile
from pathlib import Path
import numpy as np
import model

class Net(model.Net):
    def save(self,path):
        path=Path(path)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            tmp=Path(f.name)
            try:
                f.write(self.dump())
                f.flush()
                os.fsync(f.fileno())
            except BaseException:
                tmp.unlink(missing_ok=True)
                raise
        try:os.replace(tmp,path)
        finally:tmp.unlink(missing_ok=True)

    def learn(self,x):
        region=super().learn(x)
        # Sonraki okumada yeni G'den tam yerel düzeltmeyi türet.
        self.mode[region]=1
        return region

    def _limit(self,old):
        # Bir dörtlünün hatası, dört hücrenin en büyük hatasının dört katını geçemez.
        changed=np.any(old!=self.depth,axis=(1,2)) & (self.mode!=0)
        if not changed.any():return
        g=self.g[changed].astype('d')
        full=np.linalg.pinv(g,hermitian=True,rcond=1e-12)
        depth=self.depth[changed]
        b=full*np.exp2(-depth.astype('d'))
        b[depth==255]=0
        a=np.concatenate([self.w[changed],100.*self.b[changed,:,None]],axis=2)
        z=b@a
        for _ in range(2):z+=b@(a-g@z)
        bad=np.max(np.abs(z-full@a),axis=(1,2))>.05
        badrows=np.flatnonzero(changed)[bad]
        self.depth[badrows]=old[badrows]
        self._cache=None

    def sleep(self,decay=True,block=None):
        super().sleep(decay,block)
        sl=slice(None) if block is None else slice(block,block+1)
        old=self.depth.copy()
        old[sl]=0
        self._limit(old)
        return int((self.depth[sl]==255).sum()//2)

    def rest(self,guard=True):
        before=self.depth.copy()
        super().rest(guard)
        if guard:self._limit(before)
        return int((self.depth!=before).sum()//2)

    def recall(self,c,x,context=None,observe=False):
        y,ok=super().recall(c,x,context,observe)
        y[~ok]=0
        return y,ok

    def temkinli(self,c,x,mekan=None):
        """Yanıt, kabul ve ek ipucu isteği. İpucu yoksa kararsız sorgu reddedilir."""
        if c==3:raise ValueError('İlk ipucu mekân olamaz')
        if mekan is not None:model._check(mekan,x.shape)
        y,ok=self.recall(c,x)
        ask=np.zeros(len(x),bool)
        for start in range(0,len(x),256):
            part=slice(start,start+256)
            d=self._energy([c],[x[part]])
            if d.shape[1]<2:continue
            two=np.partition(d,1,axis=1)[:,:2]
            n=np.maximum(1,np.count_nonzero(x[part],axis=1))
            margin=np.maximum(48.,12.*np.maximum(0,two[:,0])/n)
            ask[part]=(two[:,1]-two[:,0]<=margin)&(n>=12)&(two[:,0]<=42*n)
        ok[ask]=False
        if mekan is not None and ask.any():
            y[ask],ok[ask]=self.recall(c,x[ask],context=mekan[ask])
        y[~ok]=0
        return y,ok,ask
