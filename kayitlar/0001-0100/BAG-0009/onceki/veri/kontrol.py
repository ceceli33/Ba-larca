from pathlib import Path
import sys,numpy as np
HERE=Path(__file__).resolve().parent
def verify(comp=None):
    prior=HERE.parent/'onceki'/'kaynak'
    old=set(s.split(',')[1] for s in (prior/'karar/kaynak.csv').read_text().splitlines())
    with np.load(prior/'aktarim/ek.npz',allow_pickle=False) as z:old.update(z['pcm'].tolist())
    assert len(old)==800
    all_ids=set()
    for i in range(5):
        ids=set(s.split(',')[1] for s in (HERE/f'grup{i}.csv').read_text().splitlines())
        assert len(ids)==160 and not all_ids&ids and len(old&ids)==(160 if i==0 else 0)
        all_ids.update(ids)
        with np.load(HERE/f'tepe{i}.npz',allow_pickle=False) as z:
            assert z['query'].shape==(160,6,16,256)
            assert z['raw'].shape==z['narrow'].shape==(160,16)
            assert float(z['error'])<1e-10
    assert len(all_ids)==800
    print('800 ayrı kayıt, 640 yeni PCM özeti.')
    if comp:
        for p in HERE.glob('*.npz'):
            with np.load(p,allow_pickle=False) as a,np.load(comp/p.name,allow_pickle=False) as b:
                assert sorted(a.files)==sorted(b.files) and all(np.array_equal(a[k],b[k]) for k in a.files),p.name
        for p in HERE.glob('*.csv'):assert p.read_bytes()==(comp/p.name).read_bytes()
        print('11 ölçüm dosyası ve 5 kaynak tablosu eşleşti.')
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else None)
