"""Post-freeze maintenance fix. Require byte identity, not just equal aggregate accuracy."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json,sys,tempfile
from pathlib import Path
import numpy as np
from dagitim.model import Net
from data import events,channels
root=Path(sys.argv[1]);results={}
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/'bag8.bin'
    for f in sorted(root.glob('*/wake.bin')):
        n=Net.load(f)
        want=(f.parent/'bag8.bin').read_bytes()
        for k in range(1,101):
            n.sleep()
            n.save(p)
            if p.read_bytes()!=want: raise RuntimeError((str(f),k))
            if k in (1,2,20,50): n=Net.load(p)
        results[f.parent.name]=dict(identical_to_first_sleep=100,bytes=len(want))
        if f.parent.name=='main_765301':
            x=events(765301); ch=channels(); out=np.empty_like(x); yes=np.zeros(len(x),bool)
            for c in range(5):
                m=ch==c
                out[m],yes[m]=n.recall(c,x[m,c])
            hit=(x==out).all(2); hit[np.arange(len(x)),ch]=True
            results[f.parent.name].update(accepted_exact=int((hit.all(1)&yes).sum()),false_accept=int((~hit.all(1)&yes).sum()))
print(json.dumps(results,indent=2))
