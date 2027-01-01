"""Post-freeze study. Only the first 1000 get activity; assess both halves."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from usage import *
from data import events,channels
import json,tempfile,sys
x=events(765301);c=channels()
def score(n):
    y=np.empty_like(x)
    a=np.zeros(len(c),bool)
    for k in range(5):
        ix=c==k
        y[ix],a[ix]=n.recall(k,x[ix,k])
    eq=(x==y).all(2);eq[np.arange(len(c)),c]=True
    good=eq.all(1)&a
    return dict(active=int(good[:1000].sum()),quiet=int(good[1000:].sum()),wrong=int((a&~good).sum()))
res={}
with tempfile.TemporaryDirectory() as td:
    for label in ['guarded','unguarded']:
        t=Activity(Net.load(sys.argv[1])); res[label]=[]
        for step in range(1,6):
            t.begin()
            used=sum(t.observe(k,x[:1000][c[:1000]==k,k]) for k in range(5))
            num=t.rest(guard=label=='guarded')
            t.save(td)
            t=Activity.load(td)
            res[label].append(dict(window=step,uses=used,stale_cells=int((t.age>=2).sum()),weakened_pairs=num,**score(t.net)))
    res['size']=sum(f.stat().st_size for f in [Path('model.py'),Path('usage.py'),*Path(td).iterdir()])
    assert res['size']<=1_000_000
print(json.dumps(res,indent=2))
