"""Aynı ikinci gözlem yöntemini değişken bantlarla, iki küçük ağı baştan eğiterek sına."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
import argparse,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def module(key,path):
    spec=spec_from_file_location(key,path);v=module_from_spec(spec);spec.loader.exec_module(v)
    return v
d=module('b9ask',HERE/'deney.py')
s=module('b9bands',ROOT/'sinir'/'deney.py')
np=d.np
edges,net,cls,t=s.restore((ROOT/'sinir'/'agirlik.bin').read_bytes())
d.frozen={'net':net};d.trust=cls;d.cut=t
def source(i):
    x,q=s.load(i)
    g,_=s.encode((x,q),edges)
    with np.load(ROOT/'veri'/f'ek{i}.npz') as z:second=z['query']
    return g,q.reshape(160,4,16,256),second
def transform(u):
    return np.stack([s.band(np.ones((1,4096)),u,a,b)[1] for a,b in zip(edges,edges[1:])],axis=-2)
d.query=source;d.narrow=transform
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--weights',type=Path,required=True);a.add_argument('--output',type=Path,required=True)
    a.add_argument('--test',type=int)
    args=a.parse_args()
    if args.test:d.run(args)
    else:
        nets=d.train()
        cuts=d.choose(d.parts(2,False,nets,source(2)))
        blob=d.store(nets,cuts);args.weights.write_bytes(blob)
        out={'levels':list(map(float,cuts)),'bytes':len(blob),'sha256':d.hashlib.sha256(blob).hexdigest()}
        for i in (2,3,4):
            out[str(i)]={k:d.test(i,r,blob,i==4) for k,r in [('main',False),('reverse',True)]}
            assert out[str(i)]['main']['frozen']['noise']['total']==s.test(i,False,(ROOT/'sinir'/'agirlik.bin').read_bytes())['noise']['total']
            print(i,out[str(i)]['main']['learned']['noise'],flush=True)
        args.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
