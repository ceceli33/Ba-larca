"""PCM'leri depolamadan ölçü tablolarını üret. FSDD v1.0.10 recordings dizini gerekir."""
import argparse,hashlib,wave,numpy as np
from pathlib import Path
F=np.fft.rfftfreq(256,1/8000)
EDGES=[0,180,400,700,1050,1500,2100,3000,4000.01]
BANK=np.array([(lo<=F)&(F<hi) for lo,hi in zip(EDGES,EDGES[1:])],float)
def trace(x):
    # 25 ms Hann, 10 ms adım. Mutlak zaman uzunluğu özellik değildir.
    chunks=np.lib.stride_tricks.sliding_window_view(x,200)[::80]
    energy=abs(np.fft.rfft(chunks*np.hanning(200),n=256))**2@BANK.T
    assert len(energy)>=8
    return np.round(np.log(np.array([a.mean(0) for a in np.array_split(energy,8)])+1e-8).T,5)
def corrupt(x,kind,rng):
    n=rng.normal(size=len(x))
    hz=np.fft.rfftfreq(len(x),1/8000)
    mask=[((hz>=35)&(hz<=105))|((hz>=3400)&(hz<=3900)),(hz>=500)&(hz<=2200),np.ones_like(hz,bool)][kind]
    a=np.fft.irfft(np.fft.rfft(n)*mask,n=len(x))
    a=a/np.sqrt(np.mean(a*a))
    return x+a
def prepare(path,out):
    seen=set();info=[];data=[]
    for start in (15,23,31,39):
        group=[]
        for d in range(10):
            for name in ('lucas','yweweler'):
                for t in range(start,start+8):
                    fn=f'{d}_{name}_{t}.wav'
                    with wave.open(str(path/fn),'rb') as w:
                        assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(8000,1,2)
                        raw=w.readframes(w.getnframes())
                    key=hashlib.sha256(raw).hexdigest()
                    assert key not in seen
                    seen.add(key);info.append(fn+','+key)
                    x=np.frombuffer(raw,dtype='<i2').astype(float)
                    x=x/np.sqrt(np.mean(x*x))
                    rng=np.random.default_rng(600000+len(info))
                    group.append([trace(x)]+[trace(corrupt(x,j,rng)) for j in range(3) for r in range(2)])
        data.append(group)
    assert len(seen)==640
    np.savez_compressed(out/'enerji.npz',energy=np.array(data,dtype='<f4'))
    (out/'kaynak.csv').write_text('\n'.join(info)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('recordings',type=Path)
    a.add_argument('out',type=Path)
    args=a.parse_args();prepare(args.recordings,args.out)
