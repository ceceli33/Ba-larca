"""BAG-0006 T02–04. FSDD v1.0.10 konuşmalarından sıkıştırılmış ölçüler oluşturur."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import wave, hashlib, argparse
import numpy as np
from scipy.signal import butter, sosfilt

FS=8000
PEOPLE=('lucas','yweweler')
BANDS=((65,105),(1200,1500),(3500,3750))
FILTERS=((),(180,),(3000,),(180,3000),(800,1600))
def section(f):
    return butter(6,f,fs=FS,btype='highpass' if f in (180,800) else 'lowpass',output='sos')
SOS=[np.vstack([section(f) for f in cuts]) if cuts else None for cuts in FILTERS]
def rms(v):return np.sqrt(np.mean(v**2,axis=-1,keepdims=True))
def unit(v):
    m=rms(v)
    assert (m>0).all()
    return v/m
def db(v):
    return 20*np.log10(np.maximum(v,1e-14))

def read(root,name,hashes):
    with wave.open(str(root/name),'rb') as fp:
        assert (fp.getnchannels(),fp.getframerate(),fp.getsampwidth())==(1,FS,2)
        buf=fp.readframes(fp.getnframes())
    h=hashlib.sha256(buf).hexdigest()
    assert hashes.setdefault(name,h)==h
    x=np.frombuffer(buf,'<i2').astype(float)
    assert len(x)>=256
    return unit(x)

def reduce(x):
    # 32 örnekleme anı, dörder ardışık çerçeve → 8 zaman ve 16 frekans.
    i=np.rint(np.linspace(0,x.shape[1]-256,32)).astype(int)
    windows=x[:,i[:,None]+np.arange(256)]*np.hanning(256)
    powers=np.abs(np.fft.rfft(windows,axis=2)[:,:,1:])**2
    power=powers.reshape(len(x),8,4,16,8).mean(axis=(2,4)).reshape(len(x),128)
    log=10*np.log10(np.maximum(power/power.max(axis=1,keepdims=True),1e-8))
    q=np.rint((log+60)/4).clip(0,15).astype('u1')
    return (q[:,::2]<<4)|q[:,1::2]

def measure(x,voice,rng,truth):
    n=len(x)
    t=np.arange(n)/FS
    freq=np.fft.rfftfreq(n,1/FS)
    def noise(lo,hi):
        y=np.fft.rfft(rng.normal(size=n))
        y[(freq<lo)|(freq>hi)]=0
        return unit(np.fft.irfft(y,n=n))
    low=noise(35,105);high=noise(3400,3900)
    masks=unit(np.stack([low,high,low+high,noise(500,2200),rng.normal(size=n),np.resize(voice,n)]))
    # Yardımcı tonun yumuşak başlangıç ve bitişi var. Her iki ipucunun fazı bilinmiyor.
    phase=rng.uniform(0,2*np.pi,size=(3,1))
    f=np.array(BANDS)[np.arange(3),truth]
    tones=unit(np.sin(2*np.pi*f[:,None]*t+phase)*np.hanning(n))
    probe=np.exp(2j*np.pi*np.array(BANDS)[:,:,None]*t)*np.hanning(n)
    floor=unit(rng.normal(size=(3,n)))
    amp=10**(-24/20)
    packed=[];level=[];choices=[]
    for sos in SOS:
        base=np.vstack([x,masks,tones])
        y=base if sos is None else sosfilt(sos,base,axis=1)
        sig=y[0];m=y[1:7];a=y[7:]
        # Nedensel ve doğrusal filtre, tek kez süzülen bileşenlerin toplamı.
        obs=np.vstack([sig,sig+m,sig+10**(-10/20)*m])
        packed.append(reduce(obs))
        # Konuşma, her maskeleyici ve her ton için ayrı dB kazancı.
        level.append(np.round(db(rms(y).ravel()),4))
        def detect(query):
            strength=np.abs((probe*query[:,None,:]).sum(axis=2))
            return strength.argmax(axis=1)
        choices.append([detect(sig+amp*a),detect(sig+amp*(a+floor))])
    return np.array(packed),np.array(level),np.array(choices)

def generate(root,out):
    hashes={};all_features=[];all_levels=[];all_det=[];all_bits=[];all_names=[];all_masks=[]
    for group,start in enumerate([23,31]):
        rng=np.random.default_rng(63020+group)
        names=[];mask_names=[];features=[];levels=[];det=[]
        bits=np.stack([rng.permutation(np.repeat([0,1],80)) for _ in BANDS],axis=1)
        for j in range(8):
            for p,person in enumerate(PEOPLE):
                for d in range(10):
                    name=f'{d}_{person}_{start+j}.wav'
                    other=f'{(d+1)%10}_{PEOPLE[1-p]}_{15+4*group+j%4}.wav'
                    x=read(root,name,hashes);voice=read(root,other,hashes)
                    feat,gain,z=measure(x,voice,rng,bits[len(names)])
                    names.append(name);mask_names.append(other)
                    features.append(feat);levels.append(gain);det.append(z)
        all_features.append(features);all_levels.append(levels);all_det.append(det)
        all_names.append(names);all_masks.append(mask_names);all_bits.append(bits)
    assert len(set(hashes.values()))==len(hashes)==480
    np.savez_compressed(out,packed=np.asarray(all_features),gain=np.asarray(all_levels),
      detected=np.array(all_det,dtype='u1'),targets=np.array(all_bits,dtype='u1'),
      names=np.array(all_names),masknames=np.array(all_masks),files=np.array(sorted(hashes)),
      pcm=np.array([hashes[n] for n in sorted(hashes)]))
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('recordings',type=Path)
    cli.add_argument('--output',type=Path,default=Path(__file__).with_name('olcum.npz'))
    a=cli.parse_args();generate(a.recordings,a.output)
