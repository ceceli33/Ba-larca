"""İkinci parazit çekimi ve süre / perde ayrıştırması. Temel dönüşüm NumPy."""
from hazirla import *
def wsola(x,n):
    # 32 ms'lik çerçeve. 16 ms ötelenmiş komşuların en yakın dalgasını bul.
    if n==len(x):return x.copy()
    step=128
    half=96
    pad=step*2
    z=np.pad(x,(pad,4*step))
    starts=np.arange(0,n,step)
    y=np.zeros(n+step*2)
    y[:2*step]=x[:2*step]
    w=.5-.5*np.cos(np.pi*(np.arange(step)+.5)/step)
    for i in starts[1:]:
        target=round(i*len(x)/n)
        t=np.arange(target-half,target+half+1)
        a=np.lib.stride_tricks.sliding_window_view(z,step)[pad+t]
        u=y[i:i+step]
        norm=np.sqrt(((a*a).sum(1)+1e-8)*((u*u).sum()+1e-8))
        # Yakın adayları tercih et, zaman kaymasını biriktirme.
        score=(a@u)/norm-.2*((t-target)/half)**2
        k=pad+t[np.argmax(score)]
        y[i:i+step]=u*(1-w)+z[k:k+step]*w
        y[i+step:i+step*2]=z[k+step:k+2*step]
    return v.unit(y[:n])
def variants(x):
    return [x,resample(x,1.01),resample(x,1.02),wsola(x,round(1.02*len(x))),wsola(resample(x,1.02),len(x))]
def tones():
    out=[]
    for f in [200,330,600,997]:
        x=np.cos(np.arange(8000)*np.pi*f/4000)
        for k,y in enumerate(variants(x)):
            hz=abs(np.fft.rfft(y*np.hanning(len(y)),65536)).argmax()*8000/65536
            ratio=[1,1.01,1.02,1,1.02][k]
            assert abs(hz-f/ratio)<1.6,(f,k,hz)
            out.append([f,k,len(y),float(hz)])
    return out
def make(wav,out):
    import json
    out.mkdir(exist_ok=True,parents=True)
    (out/'ton.json').write_text(json.dumps(tones(),indent=2)+'\n')
    for idx in range(1,6):
        results=[];stress=[]
        for j,name in enumerate(v.names(groups[idx])):
            x,key=v.waveform(wav/name)
            results.append(views(x,idx,j,963000)[1:])
            if idx==5:
                # Aynı boy sıfır dolgulu taşıyıcıda aynı parazit. Her parçada pencere olay boyuna göre.
                parts=variants(x)
                length=max(map(len,parts))+1920
                r=np.random.default_rng(925112+j)
                a=720+r.integers(-192,193)
                par=np.array([v.noise(length,k,r) for k in range(3)])
                stress.append([t.quant((np.pad(z,(960,length-960-len(z)))+par)[:,a:a+len(z)+480]) for z in parts])
        np.savez_compressed(out/f'ek{idx}.npz',query=np.array(results))
        if idx==5:np.savez_compressed(out/'ayri5.npz',query=np.array(stress))
        print('ek',idx,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('wav',type=Path);p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    make(args.wav,args.out)
