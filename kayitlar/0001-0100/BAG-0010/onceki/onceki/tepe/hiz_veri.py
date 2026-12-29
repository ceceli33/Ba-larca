from hazirla import *
def make(wav,out):
    rows=[]
    for j,name in enumerate(v.names(v.GROUPS[3])):
        x,_=v.waveform(wav/name)
        rng=np.random.default_rng(815331+j)
        f=rng.choice([-1.,1.])*rng.uniform(.002,.025)
        y=v.unit(np.interp(np.linspace(0,len(x)-1,round(len(x)*(1+f))),np.arange(len(x)),x))
        g=np.pad(y,(960,960))
        q0=720+rng.integers(-192,193)
        u=np.stack([g+v.noise(len(g),k,rng) for k in range(3)])
        rows.append((quant(u[:,q0:q0+len(y)+480]),f))
    q,s=zip(*rows)
    np.savez_compressed(out,query=np.array(q),rate=np.array(s))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('wav',type=Path)
    a.add_argument('--out',type=Path,required=True)
    opt=a.parse_args();make(opt.wav,opt.out)
