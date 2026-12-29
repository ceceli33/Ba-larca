"""FSDD v1.0.10. Yalnızca ölçüler saklanır. WAV dosyaları kullanıcı dizininden okunur."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from pathlib import Path
import wave,hashlib,argparse
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'onceki'/'kaynak'
GROUPS=[('lucas','yweweler',15),('lucas','yweweler',7),('george','nicolas',31),('jackson','theo',39),('jackson','theo',23)]
def names(pair):
    return [f'{d}_{s}_{j}.wav' for d in range(10) for s in pair[:2] for j in range(pair[2],pair[2]+8)]
def prior():
    p={s.split(',')[1] for s in (BASE/'karar/kaynak.csv').read_text().splitlines()}
    p.update(np.load(BASE/'aktarim/ek.npz',allow_pickle=False)['pcm'].tolist())
    assert len(p)==800
    return p
def waveform(f):
    with wave.open(str(f),'rb') as w:
        assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(1,8000,2)
        raw=w.readframes(w.getnframes())
    x=np.frombuffer(raw,dtype='<i2').astype(float)
    return unit(x),hashlib.sha256(raw).hexdigest()
def unit(x):
    return x/np.sqrt(np.mean(x*x))
freq=np.fft.rfftfreq(256,1/8000)
edges=[0,180,400,700,1050,1500,2100,3000,4000.01]
bank=np.array([(freq>=a)&(freq<b) for a,b in zip(edges,edges[1:])],float)
offsets=np.arange(-48,49,8)*8
def trace(x,first,n):
    # İlk eksen, farklı başlangıçlarla aynı kayıt. Dalga bitişi başa sarılmıyor.
    start=first[:,None]+np.arange(0,n-199,80)[None]
    assert start.min()>=0 and start.max()+200<=len(x)
    frame=np.lib.stride_tricks.sliding_window_view(x,200)[start]*np.hanning(200)
    val=abs(np.fft.rfft(frame,n=256))**2@bank.T
    return np.round(np.log(np.stack([a.mean(1) for a in np.array_split(val,8,axis=1)],2)+1.e-8),5)
def noise(n,kind,r):
    w=r.normal(size=n)
    f=np.fft.rfftfreq(n,1/8000)
    if kind==2:return unit(w)
    mask=(((f>=35)&(f<=105))|((f>=3400)&(f<=3900))) if kind==0 else ((f>=500)&(f<=2200))
    return unit(np.fft.irfft(np.fft.rfft(w)*mask,n=n))
def event(x,bg,idx,j,extra=None):
    pad=960
    n=len(x)+480
    wave=np.pad(x,(pad,pad))
    a=np.random.default_rng(802000+idx*160+j)
    level=[3,4,5,6,7][idx]
    lim=[16,20,21,24,24][idx]*8
    dg=a.integers(-lim,lim+1);dq=a.integers(-lim,lim+1)
    gain_gallery=a.uniform(-level,level)
    gain_query=a.uniform(-1.5*level,1.5*level)
    g0=pad-240+dg
    q0=pad-240+dq
    amp=lambda db:10.**(db/20)
    noisy=[noise(len(wave),k,a) for k in range(3)]
    speech=unit(np.resize(bg,len(wave)))
    waves=[wave,*(wave+v for v in noisy),wave+speech,wave+amp(5)*noisy[2]]
    if extra is not None:extra(x,waves,g0,q0,n,gain_gallery,gain_query,idx,j)
    # Geçmiş modelin 16 baytlık sabit arşivi için de aynı temiz, aynı zamanda kırpılmış ses.
    g=trace(wave,np.array([g0]),n)[0]
    observations=[trace(v*amp(gain_query),q0+offsets,n) for v in waves]
    arch=trace(wave*amp(gain_gallery),np.array([g0]),n)[0]
    # Ayrı eğitim hedefleri için gerçek galeri zamanına hizalanan eğitim sorguları.
    pairs=np.stack([trace(v*amp(gain_query),np.array([g0+a.integers(-32,33)]),n)[0] for v in waves]) if idx==0 else None
    return arch,g,observations,[int(dg),int(dq),gain_gallery,gain_query],pairs
def prepare(wav,out,groups=GROUPS,extra=None):
    out.mkdir(exist_ok=True,parents=True)
    seen=set();past=prior()
    bg_names=names(GROUPS[0])
    bgs=[waveform(wav/name)[0] for name in bg_names]
    for idx,group in enumerate(groups):
        lines=[];rows=[];overlap=0
        for j,name in enumerate(names(group)):
            x,key=waveform(wav/name)
            assert key not in seen,name
            seen.add(key)
            overlap+=int(key in past)
            bg=(j+24)%160
            rows.append(event(x,bgs[bg],idx,j,extra))
            lines.append(f'{name},{key},{bg_names[bg]}')
        g,flat,q,meta,pairs=zip(*rows)
        assert overlap==(160 if idx==0 else 0),overlap
        arrays={'archive':np.array(g,'<f4'),'unity':np.array(flat,'<f4'),'query':np.array(q,'<f4'),
                'meta':np.array(meta,'<f8')}
        if idx==0:arrays['train']=np.array(pairs,'<f4')
        np.savez_compressed(out/f'grup{idx}.npz',**arrays)
        (out/f'grup{idx}.csv').write_text('\n'.join(lines)+'\n')
        print(idx,group,len(seen),overlap,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('wav',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    prepare(a.wav,a.out)
