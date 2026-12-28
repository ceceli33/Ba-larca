import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='1'
import csv,json,hashlib,sys
from pathlib import Path
import numpy as np
from veri.olcum import read,KNOWN,NEW
from duyu import ses
P=Path(__file__).resolve().parent
def samples():
    x,y,s=read(P/'veri/fsdd.csv')['train']
    with open(P/'veri/fsdd.csv') as fh: old={r[1] for r in csv.reader(fh)}
    with open(P/'veri/ek.csv') as fh: rows=list(csv.reader(fh))
    assert len(rows)==180 and len(old)==300 and len(old|{r[1] for r in rows})==480
    names=[r[0][:-4].split('_') for r in rows]
    assert {tuple(v) for v in names}=={(str(i),a,str(j)) for i in range(10) for a in KNOWN+NEW for j in (8,9,10)}
    q=np.array([r[2:] for r in rows],float)
    v=np.array([int(r[0]) for r in names])
    t=np.array([r[1] for r in names])
    assert set(t)-set(s)==set(NEW)
    return (x,y,s),(q,v,t)
def run():
    digest=hashlib.sha256(Path(ses.__file__).read_bytes()).hexdigest()
    assert digest=='a36f6a7096cb9f676c8d6c72df18497d9a5a48e0a5ae3493eb2568245925fbb0'
    (x,y,s),(q,v,t)=samples()
    model=ses.apply(x,y,s,q)
    order=np.random.default_rng(230).permutation(len(q))
    check=ses.apply(x,y,s,q[order])
    assert all((check[k]==model[k][order]).all() for k in model)
    a=model['speaker_cv']==v;b=model['simple_centroid']==v
    def count(m):
        return dict(n=int(m.sum()),speaker_cv=int(sum(a[m])),simple_centroid=int(sum(b[m])),
            candidate_only=int(sum(a[m]&~b[m])),control_only=int(sum(b[m]&~a[m])))
    return dict(source_sha256=digest,n_train=len(y),known=count(np.isin(t,KNOWN)),
        unseen=count(np.isin(t,NEW)),speaker={k:count(t==k) for k in KNOWN+NEW},
        predictions={k:list(map(int,r)) for k,r in model.items()})
if __name__=='__main__':Path(sys.argv[1]).write_text(json.dumps(run(),indent=2)+'\n')
