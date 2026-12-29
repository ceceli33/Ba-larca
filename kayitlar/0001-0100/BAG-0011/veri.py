"""BAG-0011 T01. Kabul edilmiş kayıtları aynen yeniden oluşturur. Gizli alanları yalnızca ortam ve puanlayıcı açar."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import importlib.util,json,functools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
OUT=HERE/'out'
DATA=HERE/'data'
spec=importlib.util.spec_from_file_location('v10',HERE/'base/ani/deney.py')
v10=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v10)
v9,v8,v6=v10.v9,v10.v8,v10.v6
N,T=v9.N,v9.T
OFF={'ana':[10000],'yeni':[10100],'egitim':[20100,20200,20300,20400],
     'ayar':[20500,20600,20700],'kor':[21000],
     **{f'test{i:02}':[21000+100*i] for i in range(1,13)}}
@functools.lru_cache(None)
def models():
    first,t0,_=v9.train()
    model,t1,_=v10.train(first,t0)
    alarm=v6.train()['ag']
    cut=json.loads((v8.v7.OLD/'sonuc.json').read_text())['gelistirme']['ag']['esik']
    reader=v6.fit(*v8.teaching(80601,3072))
    return first,t0,model,t1,alarm,cut,reader
def group(offset):
    first,t0,model,t1,alarm,cut,reader=models()
    env=v9.environment(.05,offset)
    hist=v9.history(env,32,alarm,cut,reader)
    clean=env[0]^(env[2]<2)
    hist['cumulative']=np.pad(hist['read'].cumsum(1),((0,0),(1,0)))
    bundle=v9.trials(90644+offset,N)
    at=hist['entry'][:,None]+np.arange(1,9)
    live=(at>=hist['start'][:,None])&(at<hist['end'][:,None])
    rng=np.random.default_rng(90645+offset)
    err,unif=rng.normal(0,.55,(N,8)),rng.random((N,8))
    parts=[]
    old={10000:'ana',10100:'yeni'}.get(offset)
    if old: prior=json.loads((v10.HERE/'sonuc.json').read_text())['grup'][old]
    for wi,(name,kind) in enumerate([('yarar','yarar'),('ortak','ortak_ariza'),('dalga','dalga')]):
        x,z=v10.simulate(bundle,kind,live,err,unif,0.)
        g,w=v9.decide(hist['entry'],hist['close'],lambda i,l,h:x[i,l:h],first,t0)['ag8']
        dec=v10.delayed_policy(g,w,x,z,np.full(N,4),12,model['ag'],t1['ag8']['ag'])
        if old:
            check=v10.score(hist,g,w,dec,'acik',wi==0)
            assert check==prior[name]['ag8']['ag_dort_12_acik'],(name,check)
        keep=np.flatnonzero(dec[0])
        score=model['ag'](x[keep],z[keep])
        assert np.all(score>t1['ag8']['ag'])
        parts.append(dict(a=hist['a'][keep],b=hist['b'][keep],truth=clean[keep],useful=np.full(len(keep),wi==0),
                      score=score,x=x[keep],late=z[keep],world=np.full(len(keep),wi),
                      block=keep//128+offset,idx=keep,offset=np.full(len(keep),offset)))
    return join(parts)
def join(parts):return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}
def build(name):
    d=join([group(o) for o in OFF[name]])
    perm=np.random.default_rng(718000+OFF[name][0]).permutation(len(d['b']))
    d={k:v[perm] for k,v in d.items()}
    DATA.mkdir(exist_ok=True)
    tmp=DATA/f'{name}.{os.getpid()}.npz'
    np.savez_compressed(tmp,**d)
    tmp.replace(DATA/(name+'.npz'))
    return d
def load(name):
    path=DATA/(name+'.npz')
    if not path.exists():return build(name)
    with np.load(path,allow_pickle=False) as f:return {k:f[k] for k in f.files}
def feedback(d,seed,n=16):
    """Simülatör. Eylem ve ihtiyaç çarpımıyla yönlendirilmiş ölçüm. Eşli dünyaların rastgeleliği ortak."""
    rng=np.random.default_rng(seed)
    _,ix=np.unique(d['offset']*N+d['idx'],return_inverse=True)
    shape=(max(32,n),int(ix.max())+1)
    direction=rng.choice([-1.,1.],shape)
    wind=rng.choice([-1.,1.],shape)
    noise=rng.normal(0,.42,shape)+rng.normal(0,.55,shape)
    return np.where(d['useful'][:,None],1.,(direction*wind)[:n,ix].T)+(direction*noise)[:n,ix].T
def stat(d):
    good=d['useful']; exact=(d['truth']==d['b']).all(1)
    return dict(n=len(good),correct=int((good&exact).sum()),wrong=int((~(good&exact)).sum()),
                content_if_useful=int((good&~exact).sum()),all_wrong_content=int((~exact).sum()),
                by_world=np.bincount(d['world'],minlength=3).tolist())
if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    rows={}
    for name in OFF:
        rows[name]=stat(build(name))
        print(name,rows[name],flush=True)
    assert rows['ana']['wrong']==58 and rows['ana']['correct']==863
    (OUT/'t01.json').write_text(json.dumps(rows,indent=2)+'\n')
