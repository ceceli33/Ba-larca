"""Ana ölçümden sonra ek kontrol. 60 karar aynı, ikinci gözlemin gürültüsü yeni."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def read_mod(name,f):
    s=importlib.util.spec_from_file_location(name,f);d=importlib.util.module_from_spec(s);s.loader.exec_module(d);return d
d=read_mod('two',HERE/'deney.py')
v=read_mod('prepare9',ROOT/'veri/hazirla.py')
np=d.np
def init():
    nets,cuts=d.load((HERE/'agirlik.bin').read_bytes())
    a,get,y,order=d.first(5,False,d.query(5))
    idx,f,cf=d.metrics(a)
    use=np.flatnonzero((cf<=d.cut)&(nets[0](f)[:,1]>cuts[0])&(np.arange(len(a))>=160))
    return nets[1],cuts[1],a,idx,cf,y,order,use
def prepare(wav,out):
    *_,order,rows=init()
    assert len(rows)==60
    names=v.v.names(v.groups[5])
    waves={j:v.v.waveform(wav/names[j])[0] for j in set(order[rows%160])}
    draws=[]
    for r in range(12):
        views={j:v.views(x,5,j,990000+2000*r) for j,x in waves.items()}
        draws.append([views[order[k%160]][k//160] for k in rows])
    np.savez_compressed(out,query=np.array(draws),rows=rows)
def run(path):
    net,t,a,idx,cf,y,order,use=init()
    with np.load(path) as z:
        assert np.array_equal(z['rows'],use)
        u=z['query']
    assert u.shape==(12,len(use),16,256)
    gal,_,_=d.m.split(5,False)
    raw=d.query(5)[0][gal].tobytes()
    b=d.p.measure(d.narrow(u.reshape(-1,4096)),raw,d.frozen)['net'].reshape(12,len(use),80,16)
    old=d.base.correctness(y,idx,cf,d.cut)
    trials=[]
    for z in b:
        jj,ft=d.combine(a[use],z)
        accepted=net(ft)[:,1]>t
        chosen=idx.copy();chosen[use[accepted]]=jj[accepted]
        yes=cf>d.cut;yes[use[accepted]]=True
        k=d.base.counts(y[160:],chosen[160:],yes[160:],.5)
        now=d.base.correctness(y,chosen,yes,.5)
        k.update(d.m.compare(now,old))
        k['net']=k['delta']-.05*len(use)
        trials.append(k)
    return dict(asked=len(use),trials=trials,summary={key:[min(t[key] for t in trials),round(np.mean([t[key] for t in trials]),4),max(t[key] for t in trials)] for key in ('right','wrong','false','total','delta','net')})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--data',type=Path,default=ROOT/'veri'/'teyit.npz')
    p.add_argument('--wav',type=Path)
    a=p.parse_args()
    if a.wav:prepare(a.wav,a.data)
    r=run(a.data);print(r['summary'],flush=True)
    a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
