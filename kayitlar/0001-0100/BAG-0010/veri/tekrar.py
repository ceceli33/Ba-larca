"""Hız değişiminde ikinci ölçüm. İlk ölçümü farklı veri yolundan tekrar doğrula."""
from kaynak import *
def make_extra(wav,out,i):
    first=[];repeat=[];corr=[];rho=[]
    for j,name in enumerate(v.names(groups[i])):
        x,_=v.waveform(wav/name)
        rng=np.random.default_rng(910000+i*200+j)
        rate=rng.choice([-1.,1.])*rng.uniform(.002,.025)
        y=v9.resample(x,1+rate)
        w=np.pad(y,960)
        a=np.random.default_rng(915000+200*i+j)
        start=720+a.integers(-192,193)
        gain=10**(a.uniform(-10.5,10.5)/20)
        n=start+len(y)+480
        b=np.random.default_rng(1139000+200*i+j)
        z=np.stack([v.noise(len(w),k,a) for k in range(3)])
        u=np.stack([v.noise(len(w),k,b) for k in range(3)])
        mix=.90*z+np.sqrt(.19)*u
        mix/=np.sqrt(np.mean(mix*mix,axis=1,keepdims=True))
        rho.append(np.mean(z*mix,axis=1))
        first.append(t.quant((w+z)[:,start:n]*gain))
        corr.append(t.quant((w+mix)[:,start:n]*gain))
        repeat.append(v9.views(y,i,j,1195000)[1:])
    assert np.array_equal(np.array(first),speed(i,out))
    np.savez_compressed(out/f'tekrar{i}.npz',independent=np.array(repeat),shared=np.array(corr),similarity=np.array(rho))
    print(i,'hız tekrar verisi',np.round(np.mean(rho),4),flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('wav',type=Path);a.add_argument('--out',type=Path,required=True)
    args=a.parse_args()
    for i in (2,5,6,7):make_extra(args.wav,args.out,i)
