"""BAG-0010. Yalnız sayısal ölçüler. Nihai ayrım için grup numarası eşleştiriciye verilmez."""
from pathlib import Path
import importlib.util,argparse
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'onceki'
spec=importlib.util.spec_from_file_location('veri9',OLD/'veri'/'hazirla.py')
v9=importlib.util.module_from_spec(spec);spec.loader.exec_module(v9)
import numpy as np
v=v9.v;t=v9.t
# Uzun kayıtta da aynı k × 8000/8192 frekansları. Dalga kesilmez.
original_spectrum=t.spectrum
def spectrum(x):
    if x.shape[-1]<=16384:return original_spectrum(x)
    n=8192*((x.shape[-1]+8191)//8192)
    s=n//8192
    return np.abs(np.fft.rfft(x,n=n,axis=-1)[...,s::s]).reshape(*x.shape[:-1],16,256)
t.spectrum=spectrum
groups=v9.groups+[('jackson','theo',15),('george','nicolas',7)]
def base(i,root=HERE):
    folder=OLD/'onceki'/'veri' if i<=4 else OLD/'veri' if i==5 else root
    with np.load(folder/f'tepe{i}.npz',allow_pickle=False) as z:return z['narrow'],z['query'][:,:4]
def oku(i,root=HERE):
    assert i in (1,2,5,6,7)
    g,w=base(i,root);q=w[:,1:4]
    with np.load((OLD/'veri' if i<6 else root)/f'ek{i}.npz',allow_pickle=False) as z:ind=z['query']
    with np.load(root/f'ortak{i}.npz',allow_pickle=False) as z:shared=z['query']
    # Aynı kişi ve rakamda farklı söyleyiş. Harita doğru adresleri kullanmaz.
    r=np.random.default_rng(100501+i)
    different=[r.choice([k for k in range(j//8*8,j//8*8+8) if j!=k]) for j in range(160)]
    assert all(j!=k for j,k in enumerate(different))
    return g,q,dict(independent=ind,shared=shared,copy=q.copy(),other=ind[different])
def speed(i,root=HERE):
    with np.load((OLD/'veri' if i<6 else root)/f'hiz{i}.npz') as z:return z['query']
def old_hashes():
    ids=v.prior()
    for i in range(6):
        path=OLD/('onceki/veri' if i<5 else 'veri')/f'grup{i}.csv'
        ids.update(row.split(',')[1] for row in path.read_text().splitlines())
    assert len(ids)==1600
    return ids
def make(wav,out,i):
    out.mkdir(parents=True,exist_ok=True)
    gal=[];ordinary=[];ind=[];shared=[];motion=[];lines=[];cor=[]
    for j,name in enumerate(v.names(groups[i])):
        x,key=v.waveform(wav/name);lines.append(name+','+key)
        clean=np.pad(x,960)
        n=len(x)+480
        if i in (1,2):
            a=np.random.default_rng(802000+i*160+j);lim=[0,160,168][i]
            a.integers(-lim,lim+1);start=720+a.integers(-lim,lim+1)
            a.uniform(-1,1);a.uniform(-1,1)
        else:
            a=np.random.default_rng(926000+200*i+j)
            start=720+a.integers(-192,193)
            a.uniform(-10.5,10.5)
        b=np.random.default_rng(1008100+200*i+j)
        first=np.stack([v.noise(len(clean),k,a) for k in range(3)])
        extra=np.stack([v.noise(len(clean),k,b) for k in range(3)])
        mixed=.9*first+np.sqrt(1-.9**2)*extra
        mixed/=np.sqrt(np.mean(mixed*mixed,axis=1,keepdims=True))
        cor.append(np.mean(mixed*first,axis=1))
        ordinary.append(t.quant((clean+np.vstack((np.zeros(len(clean)),first)))[:,start:start+n]))
        shared.append(t.quant((clean+mixed)[:,start:start+n]))
        if i>=6:
            mag=t.spectrum(np.pad(x,(240,240)))
            gal.append(t.nonuniform(mag).argmax(-1))
            ind.append(v9.views(x,i,j,963000)[1:])
            rng=np.random.default_rng(910000+i*200+j)
            rate=rng.choice([-1.,1.])*rng.uniform(.002,.025)
            motion.append(v9.views(v9.resample(x,1+rate),i,j,915000)[1:])
    if i<6:
        _,oldq=base(i)
        assert np.array_equal(np.array(ordinary),oldq),(i,np.sum(np.array(ordinary)!=oldq))
    else:
        ids={s.split(',')[1] for s in lines}
        assert len(ids)==160 and not (ids&old_hashes())
        (out/f'grup{i}.csv').write_text('\n'.join(lines)+'\n')
        np.savez_compressed(out/f'tepe{i}.npz',query=np.array(ordinary),narrow=np.array(gal,'u1'))
        np.savez_compressed(out/f'hiz{i}.npz',query=np.array(motion))
        np.savez_compressed(out/f'ek{i}.npz',query=np.array(ind))
    np.savez_compressed(out/f'ortak{i}.npz',query=np.array(shared),similarity=np.array(cor))
    print(i,'gürültü benzerliği',np.round(np.mean(cor,axis=0),5),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('wav',type=Path);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--groups',type=int,nargs='+',default=[1,2,5,6,7])
    o=p.parse_args()
    for i in o.groups:make(o.wav,o.out,i)
