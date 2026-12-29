"""Ek denetim. Saklama sırasında süzme ile okurken bant seçimini ayır."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
import argparse,json,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent
NAMES=['clean']+[k+str(s) for s in (0,10) for k in ('low','high','ends','middle','white','voice')]
def unpack(p):
    return np.stack([p>>4,p&15],axis=-1).reshape(*p.shape[:-1],8,16).astype(float)
def scores(data,method):
    s=unpack(data[:,3 if method=='filtered' else 0])
    if method in ('inner','time_inner'):s=s[:,:,:,1:12]
    if method.startswith('time'):s=s-s.mean(2,keepdims=True)
    else:s=s-s.mean((2,3),keepdims=True)
    idx=np.random.default_rng(61234).permutation(80)
    ref=s[idx,0]
    mask=np.ones(s.shape[:2]+(s.shape[-1],))
    if method=='time_pick6':
        variation=(s*s).sum(2)
        mask.fill(0)
        np.put_along_axis(mask,np.argsort(-variation,axis=2,kind='stable')[:,:,:6],1.,axis=2)
    # Her sorgunun seçtiği kanallarda sorguyu ve her kayıtlı adayı ayrı normalize et.
    q=mask[:,:,None,:]*s
    den=np.sqrt((q*q).sum((2,3))[:,:,None]*(mask@(ref*ref).sum(1).T))
    sim=np.einsum('nctf,gtf->ncg',q,ref)/np.maximum(den,1e-12)
    sim=np.round(sim,9)
    val=sim.max(2)
    gap=np.round(val-np.partition(sim,-2,axis=2)[:,:,-2],9)
    win=np.where(gap>0,idx[sim.argmax(2)],-1)
    return win,np.where(gap>0,val,-2.),np.where(gap>0,gap,-2.)
def run():
    with np.load(HERE.parent/'frekans/olcum.npz',allow_pickle=False) as z:
        dev=z['packed'][0]
        prev=set(z['pcm'])
    with np.load(HERE/'ek.npz',allow_pickle=False) as z:
        test=z['packed']
        assert test.shape==(160,5,13,64)
        assert len(set(z['pcm']))==320 and not set(z['pcm'][:160])&prev
        assert z['files'][:160].tolist()==[f'{d}_{p}_{i}.wav' for i in range(39,47)
                   for p in ('george','nicolas') for d in range(10)]
    report={}
    for method in ('full','filtered','inner','time_full','time_inner','time_pick6'):
        cal=scores(dev,method)
        out=scores(test,method)
        correct=out[0][:80]==np.arange(80)[:,None]
        entry={}
        for i,rule in [(1,'value'),(2,'gap')]:
            cut=np.sort(cal[i][80:],axis=0)[-5].max()
            assert (cal[i][80:]>cut).sum(0).max()<=4
            yes=out[i]>cut
            result={'cut':float(cut)}
            for j,name in enumerate(NAMES):
                accept=yes[:80,j];ok=correct[:,j]
                result[name]=dict(first=int(ok.sum()),right=int(sum(accept&ok)),
                    wrong=int(sum(accept&~ok)),reject=int(sum(~accept)),
                    false=int(sum(yes[80:,j])))
            entry[rule]=result
        report[method]=entry
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    p.parse_args().output.write_text(json.dumps(run(),sort_keys=True,indent=2)+'\n')
