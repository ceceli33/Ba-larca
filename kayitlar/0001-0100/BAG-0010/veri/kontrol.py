"""Eski PCM kümeleri, yeni ölçümler, tekrar kaynakları ve kilit denetimi."""
from kaynak import *
import hashlib,json
def check(out=None):
    known=old_hashes()
    for i in (6,7):
        ids={s.split(',')[1] for s in (HERE/f'grup{i}.csv').read_text().splitlines()}
        assert len(ids)==160 and not known.intersection(ids)
        known.update(ids)
        g,normal=base(i)
        assert normal.shape==(160,4,16,256) and g.shape==(160,16)
        assert len(set(g.tobytes()[k:k+16] for k in range(0,2560,16)))==160
    assert len(known)==1920
    for i in (1,2,5,6,7):
        g,q,extras=oku(i)
        for k,x in extras.items():
            assert x.shape==q.shape==(160,3,16,256)
            assert np.all((x==q).all((2,3))==(k=='copy'))
        for file in [f'ortak{i}.npz']+([f'tekrar{i}.npz'] if i>1 else []):
            with np.load(HERE/file) as z:
                assert np.max(abs(z['similarity'].mean(0)-.9))<.01
                if 'independent' in z:
                    assert z['independent'].shape==z['shared'].shape==speed(i).shape
    for key,sha in json.loads((HERE.parent/'kilit.json').read_text()).items():
        assert hashlib.sha256((HERE.parent/key).read_bytes()).hexdigest()==sha,key
    print('1.600 geçmiş ve 320 yeni kaydın özetleri ayrık. Galeri ve tekrar kaynakları doğru.',flush=True)
    if out:
        n=0
        for f in sorted(HERE.glob('*.npz')):
            with np.load(f) as a,np.load(out/f.name) as b:
                assert sorted(a.files)==sorted(b.files)
                for k in a.files:assert np.array_equal(a[k],b[k]),(f.name,k)
            n+=1
        for f in HERE.glob('*.csv'):assert f.read_bytes()==(out/f.name).read_bytes()
        print(n,'ölçüm dosyası ve iki kaynak listesi aynı.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('generated',type=Path,nargs='?')
    check(p.parse_args().generated)
