"""T10 sonrası. İkinci parazite eklenen ortak bileşen ve zaman penceresi."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from ortak import *
v=src.v
rho=np.array([0.,.30,.60,.75,.90,.97,1.])
def first(i):
    gal,q,extra=src.oku(i)
    state,_=k.first(gal,q,i,False)
    raw,order,rows,u=state[:4]
    return np.c_[order[rows%160],rows//160],u
def gen(wav,i):
    rows,u=first(i)
    names=v.names(src.groups[i])
    cases=[]
    for j,kind in rows:
        x,_=v.waveform(wav/names[j])
        w=np.pad(x,960)
        a=np.random.default_rng(926000+200*i+j)
        start=720+a.integers(-192,193)
        a.uniform(-10.5,10.5)
        b=np.random.default_rng(1008100+200*i+j)
        initial=np.stack([v.noise(len(w),h,a) for h in range(3)])[kind]
        alt=np.stack([v.noise(len(w),h,b) for h in range(3)])[kind]
        mix=initial*rho[:,None]+alt*np.sqrt(1-rho[:,None]**2)
        mix/=np.sqrt((mix*mix).mean(1,keepdims=True))
        wave=w+mix
        offset=start+128 if start<=720 else start-128
        cases.append([src.t.quant(wave[:,p:p+len(x)+480]).reshape(len(rho),-1) for p in (start,offset)])
    q=np.array(cases)
    assert np.array_equal(q[:,0,-1],u)
    assert np.array_equal(q[:,0,4],src.oku(i)[2]['shared'][rows[:,0],rows[:,1]].reshape(-1,4096))
    return q
def run(file):
    blob=weight('kanit')
    report={}
    with np.load(file) as z:
        for i in [6,7]:
            rows,u=first(i);q=z[str(i)]
            assert np.array_equal(q[:,0,-1],u)
            report[str(i)]={'n':len(rows)}
            for x,name in enumerate(('same','shift16')):
                report[str(i)][name]=[int(k.valid(u,q[:,x,j],blob).sum()) for j in range(len(rho))]
    report['sum']={name:(np.array(report['6'][name])+report['7'][name]).tolist() for name in ('same','shift16')}
    report['rho']=rho.tolist()
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--wav',type=Path);p.add_argument('--data',type=Path,default=ROOT/'veri'/'ara.npz')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.wav:np.savez_compressed(a.data,**{str(i):gen(a.wav,i) for i in [6,7]})
    z=run(a.data);print(z)
    a.output.write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')
