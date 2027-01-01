import os,sys,tempfile,shutil,hashlib,json,subprocess
from pathlib import Path
for t in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[t]='1'
import numpy as np
from model import Net
import data,twins
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def call(path,code,arr=b'',args=(),output=None):
    with tempfile.TemporaryDirectory() as td:
        here=Path(td)
        shutil.copy('model.py',here)
        shutil.copy(path,here/'bag8.bin')
        assert {a.name for a in here.iterdir()}=={'model.py','bag8.bin'}
        raw=subprocess.run([sys.executable,'-EBs','-c',code,*args],cwd=td,input=arr,stdout=subprocess.PIPE,check=True).stdout
        assert sha(here/'bag8.bin')==sha(path) and sha(here/'model.py')==sha('model.py')
        if output:shutil.copy(here/'out.bin',output)
        return raw
SLEEP="""from model import Net
import json,sys,numpy as np
n=Net.load('bag8.bin')
b=n.b.copy()
pruned=n.sleep(**json.loads(sys.argv[1]))
n.save('out.bin')
print(json.dumps(dict(selected=pruned,changed_B=int(np.count_nonzero(n.b!=b)),active_B=int(np.count_nonzero(n.b)))))
"""
def training(root,name):
    mode,s=name.split('_')
    seed=int(s); dest=Path(root)/name; dest.mkdir(parents=True,exist_ok=False)
    x={'main':data.events,'tekrar':data.events,'common':data.make,'shared':lambda k:data.make(k,'shared'),'twins':twins.twins}[mode](seed)
    n=len(x)//100
    assert len(set(map(bytes,x)))==len(x)==n*100
    path=dest/'wake.bin'
    Net().save(path)
    assert path.stat().st_size+Path('model.py').stat().st_size<=1_000_000
    last=sha(path)
    with (dest/'rounds.jsonl').open('w') as f:
        for i in range(100):
            assert sha(path)==last
            net=Net.load(path)
            for row in x[i*n:(i+1)*n]: net.learn(row.copy())
            assert net.g.trace(axis1=1,axis2=2).sum()==4*n*(i+1)
            net.save(path)
            cur=sha(path)
            assert cur!=last
            print(json.dumps(dict(round=i+1,learn=n,prev=last,state=cur,active_w=int(np.count_nonzero(net.w)),active_g=int(np.count_nonzero(net.g)))),file=f,flush=True)
            last=cur
            del net
    results={}
    variants={'bag8':{}}
    if mode=='main':
        variants.update(only_prune={'steps':0},only_correct={'decay':False},random_prune={'random_seed':21703},one_step={'steps':1,'decay':False})
    for label,options in variants.items():
        out=dest/(label+'.bin')
        results[label]=json.loads(call(path,SLEEP,args=[json.dumps(options)],output=out))
        results[label]['hash']=sha(out)
        a=Net.load(path); b=Net.load(out)
        assert all(np.array_equal(getattr(a,k),getattr(b,k)) for k in ('w','g','bias'))
        del a,b
    results['wake']={'hash':last}
    (dest/'train.json').write_text(json.dumps(results,indent=2))
    print(name,results['bag8'],flush=True)
if __name__=='__main__':training(*sys.argv[1:])
