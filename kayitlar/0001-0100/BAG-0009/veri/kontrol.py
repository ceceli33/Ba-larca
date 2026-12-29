"""Özet eşleme, ölçüm şekilleri ve isteğe bağlı ham kaynak tekrar kontrolü."""
import sys,hashlib,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def verify(comp=None):
    prior=HERE.parent/'onceki'/'veri'
    source=prior.parent/'onceki'/'kaynak'
    old=set(s.split(',')[1] for s in (source/'karar/kaynak.csv').read_text().splitlines())
    with np.load(source/'aktarim/ek.npz',allow_pickle=False) as z:old.update(z['pcm'].tolist())
    for i in range(5):old.update(x.split(',')[1] for x in (prior/f'grup{i}.csv').read_text().splitlines())
    ids=set(x.split(',')[1] for x in (HERE/'grup5.csv').read_text().splitlines())
    assert len(old)==1440 and len(ids)==160 and not ids&old
    for i in range(6):
        with np.load(HERE/f'temiz{i}.npz') as z:x=z['x']
        assert x.shape==(160,4096) and x.dtype==np.float32 and np.isfinite(x).all()
        with np.load(HERE/f'hiz{i}.npz') as z:
            assert z['query'].shape==(160,3,16,256) and np.all((abs(z['rate'])>=.002)&(abs(z['rate'])<=.025))
        with np.load((HERE if i==5 else prior)/f'tepe{i}.npz') as z:
            narrow=np.concatenate([x[:,:1024].repeat(2,1),x[:,1024:2048],x[:,2048:].reshape(160,1024,2).max(2)],1)
            assert np.array_equal(z['raw'],x.reshape(160,16,256).argmax(2))
            assert np.array_equal(z['narrow'],narrow.reshape(160,16,256).argmax(2))
            if i>0:
                with np.load(HERE/f'ek{i}.npz') as e:assert (e['query']!=z['query'][:,1:4]).any((2,3)).all()
    with np.load(HERE/'ayri5.npz') as z:assert z['query'].shape==(160,5,3,16,256)
    assert len(json.loads((HERE/'ton.json').read_text()))==20
    for path,value in json.loads((HERE.parent/'kilit.json').read_text()).items():
        assert hashlib.sha256((HERE.parent/path).read_bytes()).hexdigest()==value
    print('1.440 geçmiş + 160 yeni kayıt ayrık. Galeri kodları ve model özetleri doğrulandı.')
    if comp:
        for f in sorted(HERE.glob('*.npz')):
            with np.load(f,allow_pickle=False) as a,np.load(comp/f.name,allow_pickle=False) as b:
                assert sorted(a.files)==sorted(b.files)
                for k in a.files:assert np.array_equal(a[k],b[k]),(f,k)
        for f in ['grup5.csv','ton.json']:assert (HERE/f).read_bytes()==(comp/f).read_bytes()
        print(len(list(HERE.glob('*.npz'))),'ölçüm dosyası, kaynak listesi ve ton kontrolü aynı.')
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else None)
