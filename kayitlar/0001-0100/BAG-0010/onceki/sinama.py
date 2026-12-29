"""T07 ve T10. Yalnız kayıtlı modelleri açar. Yeni eğitim ve eşik değişikliği yok."""
from pathlib import Path
import argparse,hashlib,json,os
from importlib.util import spec_from_file_location,module_from_spec
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
ROOT=Path(__file__).resolve().parent
def mod(key,path):
    spec=spec_from_file_location(key,ROOT/path);v=module_from_spec(spec);spec.loader.exec_module(v)
    return v
s=mod('sinir9','sinir/deney.py')
d=mod('soru9','beyaz/deney.py')
b=mod('ikili9','beyaz/birlikte.py')
h=mod('hiz9','hiz/deney.py')
def weights(path):
    blob=(ROOT/path).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==json.loads((ROOT/'kilit.json').read_text())[path]
    return blob
def frequency(i,rev):
    models={'equal':s.EQUAL[1:-1].astype('<u2').tobytes()+weights('onceki/tepe/ogrenci.bin'),
            'narrow':s.NARROW[1:-1].astype('<u2').tobytes()+weights('onceki/tepe/dar.bin'),
            'learned':weights('sinir/agirlik.bin')}
    out={};correct={}
    for name,blob in models.items():
        _,out[name],correct[name]=s.check(i,rev,blob)
    old=correct['narrow'];new=correct['learned']
    out['paired']=s.p.m.compare(new,old)
    drift=(new.astype(int)-old.astype(int)).reshape(3,160).sum(0)
    boot=np.random.default_rng(9991).integers(0,160,(5000,160))
    out['paired']['interval_by_clip']=np.quantile(drift[boot].sum(1),[.025,.975]).round(3).tolist()
    overlap={}
    for label,engine,path,key in [('repeat',d,'beyaz/agirlik.bin','narrow'),('joint',b.d,'beyaz/ek.bin','learned')]:
        blob=weights(path);nets,t=engine.load(blob)
        source=engine.query(i)
        part=engine.parts(i,rev,nets,source)
        rr=engine.evaluate(part,t,i,rev,True)
        v,n=engine.online(i,rev,blob,source)
        assert all(rr['learned']['noise'][k]==x for k,x in v.items()) and rr['learned']['noise']['asked']==n
        assert all(rr['frozen']['noise'][k]==x for k,x in out[key]['noise'].items())
        out[label]=rr
        y,idx,cf,u,jc,joint,order=part
        if label=='repeat':
            missed=((y>=0)&(cf<=engine.cut))[160:]
            assert missed.sum()==out['narrow']['noise']['reject']
        accepted=cf>engine.cut
        chosen=(~accepted)&(u>t[0])&(joint>t[1])
        ok=(((idx==y)&accepted)|((jc==y)&chosen))[160:]
        overlap[label]=ok&missed
    overlap['learned']=missed&new
    out['prior_rejects']={'n':int(missed.sum()),'overlap':int((overlap['learned']&overlap['repeat']).sum()),
        **{k:int(v.sum()) for k,v in overlap.items()}}
    return out
def motion(rev):
    blob=weights('hiz/agirlik.bin')
    with np.load(ROOT/'veri'/'tepe5.npz') as z:g=z['narrow'];q=z['query']
    with np.load(ROOT/'veri'/'hiz5.npz') as z:r=z['query']
    with np.load(ROOT/'veri'/'ayri5.npz') as z:sep=z['query']
    result={}
    for label,src in [('ordinary',q[:,1:4]),('random',r),('base',sep[:,0]),('both1',sep[:,1]),('both2',sep[:,2]),
                      ('duration',sep[:,3]),('pitch',sep[:,4]),('clean',np.repeat(q[:,:1],3,axis=1))]:
        item=h.test(g,src,5,rev,blob)
        if label=='clean':
            item={k:{s:int(u//3) for s,u in v.items()} for k,v in item.items() if k in ('original','search','learned','additional','without_validation')}
        result[label]=item
        print(label,[(k,item[k]['right'],item[k]['false'],item[k]['total']) for k in ('original','search','learned','without_validation','additional')],flush=True)
    return result
def run(mode):
    if mode=='motion':return motion(False)
    if mode=='motion_reverse':return motion(True)
    if mode=='past':return frequency(4,False)
    return frequency(5,mode=='reverse')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('mode',choices=['past','main','reverse','motion','motion_reverse'])
    a.add_argument('--output',type=Path,required=True)
    opt=a.parse_args()
    opt.output.write_text(json.dumps(run(opt.mode),sort_keys=True,allow_nan=False,indent=2)+'\n')
