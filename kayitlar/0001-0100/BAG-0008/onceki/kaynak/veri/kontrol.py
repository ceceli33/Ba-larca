"""Türetilen tablolarda kaynak ayrımını ve varsa dışarıda yeniden üretilen dizileri denetle."""
import sys,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def verify(other=None):
    with np.load(root/'frekans/olcum.npz',allow_pickle=False) as z:freq=dict(zip(z['files'],z['pcm']))
    with np.load(root/'aktarim/ek.npz',allow_pickle=False) as z:extra=dict(zip(z['files'],z['pcm']))
    src=dict(s.split(',') for s in (root/'karar/kaynak.csv').read_text().splitlines())
    assert len(freq)==480 and len(extra)==320 and len(src)==640
    combined=src|freq|extra
    assert len(combined)==len(set(combined.values()))==800
    for d in (freq,extra,src):assert all(combined[k]==v for k,v in d.items())
    assert set(freq)<=set(src) and len(set(extra)&set(src))==160
    if other:
        for folder,name in [('frekans','olcum.npz'),('aktarim','ek.npz'),('karar','enerji.npz')]:
            with np.load(root/folder/name,allow_pickle=False) as a,np.load(other/name,allow_pickle=False) as b:
                assert sorted(a.files)==sorted(b.files)
                for k in a.files:assert np.array_equal(a[k],b[k]),(name,k)
        assert (root/'karar/kaynak.csv').read_bytes()==(other/'kaynak.csv').read_bytes()
    print('Kaynak ayrımı doğrulandı. 800 benzersiz ses kaydı.')
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else None)
