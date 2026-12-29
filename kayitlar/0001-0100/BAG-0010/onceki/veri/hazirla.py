"""BAG-0009. FSDD'den yeni spektrum, ortak parazit denetimleri. Ham ses saklanmaz."""
from pathlib import Path
import importlib.util,argparse
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'onceki'/'veri'
spec=importlib.util.spec_from_file_location('tepehazir',OLD.parent/'tepe'/'hazirla.py')
t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
v=t.v
import numpy as np
groups=v.GROUPS+[('jackson','theo',7)]
def resample(x,ratio):
    return v.unit(np.interp(np.linspace(0,len(x)-1,round(len(x)*ratio)),np.arange(len(x)),x))
def views(x,i,j,seed):
    rng=np.random.default_rng(seed+200*i+j)
    g=np.pad(x,960)
    a=720+rng.integers(-192,193)
    gain=10**(rng.uniform(-10.5,10.5)/20)
    y=np.stack([g]+[g+v.noise(len(g),k,rng) for k in range(3)])
    return t.quant(y[:,a:a+len(x)+480]*gain)
def recompute(wav,out,idx):
    lines=[];clean=[];move=[];rates=[];normal=[];raw=[];narrow=[]
    for j,name in enumerate(v.names(groups[idx])):
        x,key=v.waveform(wav/name)
        lines.append(f'{name},{key}')
        rng=np.random.default_rng(910000+idx*200+j)
        rate=rng.choice([-1.,1.])*rng.uniform(.002,.025)
        rates.append(rate)
        y=resample(x,1+rate)
        move.append(views(y,idx,j,915000)[1:])
        mag=t.spectrum(np.pad(x,(240,240)))
        clean.append((mag/mag.max()).reshape(-1))
        raw.append(mag.argmax(-1));narrow.append(t.nonuniform(mag).argmax(-1))
        if idx==5:normal.append(views(x,idx,j,926000))
    raw=np.array(raw,'u1');narrow=np.array(narrow,'u1')
    if idx<5:
        with np.load(OLD/f'tepe{idx}.npz') as z:
            assert np.array_equal(raw,z['raw']) and np.array_equal(narrow,z['narrow'])
        assert lines==[s.rsplit(',',1)[0] for s in (OLD/f'grup{idx}.csv').read_text().splitlines()]
    else:
        past=v.prior()
        for i in range(5):past.update(k.split(',')[1] for k in (OLD/f'grup{i}.csv').read_text().splitlines())
        ids=set(k.split(',')[1] for k in lines)
        assert len(past)==1440 and len(ids)==160 and not ids & past
        (out/'grup5.csv').write_text('\n'.join(lines)+'\n')
        np.savez_compressed(out/'tepe5.npz',raw=raw,narrow=narrow,query=np.array(normal))
    np.savez_compressed(out/f'temiz{idx}.npz',x=np.array(clean,'<f4'))
    np.savez_compressed(out/f'hiz{idx}.npz',query=np.array(move),rate=np.array(rates))
    print(idx,len(lines),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('wav',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--groups',nargs='+',type=int,default=list(range(6)))
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for i in args.groups:recompute(args.wav,args.out,i)
