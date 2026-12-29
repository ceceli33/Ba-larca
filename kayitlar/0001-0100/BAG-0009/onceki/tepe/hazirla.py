"""Aynı WAV içinde bütün frekanslar. Sadece tepe adresi galeride saklanır."""
from pathlib import Path
import importlib.util,argparse,os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('data8',HERE.parent/'veri'/'hazirla.py')
v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
def spectrum(x):
    assert x.shape[-1]<=16384
    magnitude=abs(np.fft.rfft(x,n=16384,axis=-1)[...,2::2])
    return magnitude.reshape(*x.shape[:-1],16,256)
def nonuniform(m):
    z=m.reshape(*m.shape[:-2],4096)
    return np.concatenate([np.repeat(z[...,:1024],2,axis=-1),z[...,1024:2048],
           z[...,2048:].reshape(*z.shape[:-1],1024,2).max(-1)],-1).reshape(m.shape)
def quant(x):
    # Her ses kendi maksimumuna göre 0,5 dB basamaklara yuvarlanır.
    m=spectrum(x)
    return np.rint(-40*np.log10(np.maximum(m/m.max((-2,-1),keepdims=True),1.e-8))).clip(0,255).astype('u1')
def prepare(wav,out):
    gal=[];nugal=[];queries=[];stress=[];err=[]
    def collect(x,waves,g0,q0,n,gain,query_gain,idx,j):
        clean=waves[0][g0:g0+n]*10**(gain/20)
        probe=np.array([w[q0:q0+n] for w in waves])*10**(query_gain/20)
        a=spectrum(clean)
        nugal.append(nonuniform(a).argmax(1).astype('u1'))
        gal.append(a.argmax(1).astype('u1'))
        queries.append(quant(probe))
        b=spectrum(probe[0])
        # Ölçek ve konumdaki değişikliklere rağmen pencere tam dalgayı içerir.
        err.append(float(np.abs(a/a.max()-b/b.max()).max()))
        if idx==4:
            row=[]
            for tag in range(3):
                if tag==0:z=x
                if tag==1:z=np.interp(np.linspace(0,len(x)-1,round(len(x)*1.01)),np.arange(len(x)),x)
                if tag==2:z=x[len(x)//10:len(x)-len(x)//10]
                z=v.unit(z)
                w=np.pad(z,(960,960))
                # Eşlenmiş başlangıç tohumu, süre farklıysa gerçek gürültü vektörü de değişir.
                rng=np.random.default_rng(808811+j)
                y=np.stack([w+v.noise(len(w),k,rng) for k in range(3)])
                row.append(quant(y[:,q0:q0+len(z)+480]*10**(query_gain/20)))
            stress.append(row)
        if j==159:
            assert max(err)<1.e-10
            np.savez_compressed(out/f'tepe{idx}.npz',raw=np.array(gal),narrow=np.array(nugal),query=np.array(queries),
                                error=np.round(max(err),13),**({'stress':np.array(stress)} if idx==4 else {}))
            gal.clear();nugal.clear();queries.clear();err.clear()
    v.prepare(wav,out,extra=collect)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('wav',type=Path)
    a.add_argument('--out',type=Path,required=True)
    args=a.parse_args();prepare(args.wav,args.out)
