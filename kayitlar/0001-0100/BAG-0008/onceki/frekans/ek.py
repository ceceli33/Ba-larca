"""BAG-0007. T08–10 hücre okuyucusunun T02–03 ölçülerinde yeniden eğitilmesi."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import argparse,importlib.util,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
fr=module('freq7',HERE/'deney.py')
core=module('shared7',HERE.parent/'ortak'/'deney.py')
def fold(p):
    # 4 dB adımlı 16 kanalın komşu çiftleri. En yüksek hücre 0 dB.
    x=(fr.unpack(p[:,0]).reshape(160,13,8,8,2)-15)*(.4*np.log(10))
    return np.log(np.exp(x).mean(-1)).transpose(0,1,3,2).copy()
class Reader(core.Student):
    def __init__(self,x,seed,shuffled):
        clean=x[:,0]
        self.edges=np.quantile(clean,[.45,.72,.90],axis=(0,2)).T[:,None,:].astype('<f4')
        label=core.code(clean,self.edges)
        self.prior=np.eye(4)[label].mean((0,2)).astype('<f4')
        assert self.prior.min()>0
        y=np.repeat(label,13,axis=0).ravel()
        if shuffled:y=np.random.default_rng(702).permutation(y)
        self.cell=core.Net(core.cues(x.reshape(-1,8,8),self.edges),y,seed,4,24,26,512,.007)
def train(x,seed,shuffled=False):
    features=[];labels=[]
    # Güven eğitimi. Tüm sekizli gruplarda iki eski ve iki yeni ayır.
    for part in (0,1):
        held=(np.arange(160)//40)%2==part
        cell=Reader(x[~held],seed,shuffled)
        rows=np.flatnonzero(held)
        q=x[held].reshape(-1,8,8)
        for start in [0,80]:
            perm=np.random.default_rng(7110).permutation(80)+start
            ref=cell.store(x[perm,0])
            idx,f=cell.inspect(q,ref)
            features.append(f)
            labels.append(perm[idx]==np.repeat(rows,13))
    model=Reader(x,seed,shuffled)
    model.trust=core.Net(np.vstack(features),np.concatenate(labels).astype(int),seed+100,2,8,25,128,.006)
    model.par=[model.edges,model.prior]+model.cell.par+model.trust.par
    return model
def read(model,x,distance=False):
    q=x.reshape(-1,8,8)
    perm=np.random.default_rng(70212).permutation(80)
    ref=model.store(x[perm,0])
    assert np.unique(ref.reshape(80,-1),axis=0).shape[0]==80
    idx,conf,f=model.predict(q,ref)
    keep=f[:,1]>1e-9
    def format_score(ids,score,valid):
        return np.where(valid,perm[ids],-1).reshape(160,13),np.where(valid,score,-1e10).reshape(160,13)
    out={'guven':format_score(idx,conf,keep),'oran':format_score(idx,f[:,0],keep)}
    if distance:
        z=core.code(q,model.edges).astype(float).reshape(len(q),-1)
        a=ref.reshape(len(ref),-1).astype(float)
        sim=2*z@a.T-(a*a).sum(1)-(z*z).sum(1,keepdims=True)
        best=sim.max(1)
        out['uzaklik']=format_score(sim.argmax(1),best,(sim==best[:,None]).sum(1)==1)
    return out
def run():
    x,cal,test=map(fold,fr.load())
    ref=json.loads((HERE/'sonuc.json').read_text())
    res={}
    for seed,shuffled in [(7007,False),(7008,False),(7009,False),(7007,True)]:
        model=train(x,seed,shuffled)
        summary={'bayt':sum(v.nbytes for v in model.par),'agirlik':core.digest(model.par)}
        dev=read(model,cal,seed==7007 and not shuffled)
        for name,part in [('esik',cal),('ana',test),('ters',np.roll(test,80,axis=0))]:
            r=dev if name=='esik' else read(model,part,'uzaklik' in dev)
            stats=fr.evaluate(dev,r)['yontem']
            if name=='esik':assert not any(v['asan'] for v in stats.values())
            summary[name]=stats
            print(seed,shuffled,name,{k:(v['esit']['toplam'],v['esit']['dogru'],v['esit']['yanlis_yeni']) for k,v in stats.items()},flush=True)
        res['karisik' if shuffled else str(seed)]=summary
    res['karsilastirma_64']={name:{k:ref[name]['yontem'][k] for k in ['tek6_kos','degisken6']} for name in ['ana','ters']}
    return res
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--output',type=Path,default=HERE/'ek.json')
    cli.parse_args().output.write_text(json.dumps(run(),sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
