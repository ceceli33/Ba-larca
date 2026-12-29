"""T02–04. Kararlar yalnız sıkıştırılmış duyusal ölçülerden hesaplanır."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
import numpy as np
from pathlib import Path
import argparse,json,hashlib
HERE=Path(__file__).resolve().parent
FILTERS=('ham','alt','ust','cift','dar')
MASKS=('alt','ust','iki_uc','orta','beyaz','konusma')
CASES=['temiz']+[f'{kind}_{snr}' for snr in (0,10) for kind in MASKS]
MARKS=('alt','orta','ust')
def decode(buf):
    assert buf.dtype==np.uint8 and buf.shape==(2,160,5,13,64)
    x=np.stack((buf>>4,buf&15),axis=-1).reshape(buf.shape[:-1]+(128,)).astype(float)
    assert ((x[...,::2]*16+x[...,1::2])==buf).all()
    x-=x.mean(axis=-1,keepdims=True)
    norm=np.linalg.norm(x,axis=-1,keepdims=True)
    assert np.min(norm)>0
    return x/norm

def top(data,margin=False):
    rng=np.random.default_rng(63060)
    idx=rng.permutation(80)
    gallery=data[idx,0]
    scores=np.round(data@gallery.T,9)
    peak=scores.max(axis=-1)
    unique=(scores==peak[...,None]).sum(-1)==1
    choice=np.where(unique,idx[scores.argmax(-1)],-1)
    assert np.all(choice[:80,0]==np.arange(80))
    assert np.all(peak[:80,0]==1)
    if margin:peak=np.round(peak-np.partition(scores,-2,axis=-1)[...,-2],9)
    return choice,np.where(unique,peak,-2.0)

def decision(x,reverse=False,margin=False):
    if reverse:x=np.roll(x,80,axis=1)
    result={};all_top={}
    for f,name in enumerate(FILTERS):
        _,dev=top(x[0,:,f],margin)
        threshold=float(np.sort(dev[80:],axis=0)[-5].max())
        assert ((dev[80:]>threshold).sum(axis=0)<=4).all()
        winner,sim=top(x[1,:,f],margin)
        accepted=(sim>threshold)&(winner>=0)
        correct=winner[:80]==np.arange(80)[:,None]
        all_top[name]=correct
        scores={}
        for k,condition in enumerate(CASES):
            yes=accepted[:80,k];ok=correct[:,k]
            entry=dict(first=int(ok.sum()),used=int((yes&ok).sum()),wrong=int((yes&~ok).sum()),
                    rejected=int((~yes).sum()),new_false=int(accepted[80:,k].sum()),
                    dev_new_false=int((dev[80:,k]>threshold).sum()),ties=int((winner[:,k]<0).sum()),
                    by_speaker=[int(ok.reshape(4,2,10)[:,j].sum()) for j in range(2)])
            assert entry['used']+entry['wrong']+entry['rejected']==80
            scores[condition]=entry
        result[name]=dict(threshold=threshold,counts=scores)
    d=all_top['cift'];b=all_top['ham']
    diffs={s:[int((d[:,i]&~b[:,i]).sum()),int((b[:,i]&~d[:,i]).sum())] for i,s in enumerate(CASES)}
    p=result['cift']['counts']['iki_uc_0'];difference=p['first']-result['ham']['counts']['iki_uc_0']['first']
    return dict(methods=result,paired_gained_lost=diffs,gain=difference,
                target=bool(difference>=8 and p['new_false']<=4))

def alt_reader(x,inner,drift):
    # İlk sayımlardan sonra. Kayıt sabit, yalnızca okuma biçimi değişir.
    a=x.reshape(*x.shape[:-1],8,16)
    if inner:a=a[...,1:12]
    if drift:a=a-a.mean(axis=-2,keepdims=True)
    a=a.reshape(*x.shape[:-1],-1)
    a=a-a.mean(axis=-1,keepdims=True)
    n=np.linalg.norm(a,axis=-1,keepdims=True)
    assert (n>0).all()
    return a/n

def evaluate():
    path=HERE/'olcum.npz'
    with np.load(path,allow_pickle=False) as z:
        assert len(set(z['files']))==len(set(z['pcm']))==480
        assert len(set(z['names'].ravel()))==320 and len(set(z['masknames'].ravel()))==160
        assert not set(z['names'].ravel())&set(z['masknames'].ravel())
        for g,start in enumerate([23,31]):
            expected=[f'{d}_{s}_{num}.wav' for num in range(start,start+8)
                      for s in ('lucas','yweweler') for d in range(10)]
            assert expected==list(z['names'][g])
        x=decode(z['packed']);gain=z['gain'][1]
        detect=z['detected'][1];bits=z['targets'][1]
        assert detect.shape==(160,5,2,3) and bits.shape==(160,3)
        assert (bits.sum(axis=0)==80).all()
    output=dict(plan_sha256=hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest(),
        source_pcm_count=480,record_bytes=64,main=decision(x),reversed=decision(x,True))
    output['median_dB']={};output['markers']={}
    for f,name in enumerate(FILTERS):
        db=gain[:,f,:]
        output['median_dB'][name]=dict(signal=round(float(np.median(db[:,0])),4),
             snr={s:round(float(np.median(db[:,0]-db[:,i+1])),4) for i,s in enumerate(MASKS)})
        z={}
        for i,k in enumerate(MARKS):
            ok=detect[:,f,:,i]==bits[:,None,i]
            tones=[round(float(np.median(db[bits[:,i]==j,7+i])),4) for j in range(2)]
            z[k]=dict(tone_db=tones,quiet=int(ok[:,0].sum()),floor=int(ok[:,1].sum()),
                      floor_by_bit=[int(ok[bits[:,i]==j,1].sum()) for j in range(2)])
        output['markers'][name]=z
    output['exploratory']={}
    for key,inner,drift in [('inner',True,False),('temporal',False,True),('both',True,True)]:
        mod=alt_reader(x,inner,drift)
        output['exploratory'][key]={}
        for flag,name in ((False,'main'),(True,'reversed')):
            stats=decision(mod,flag)['methods']
            output['exploratory'][key][name]={k:stats[k] for k in ('ham','cift')}
    # İlk skoru kullanmanın bütün orta bant sorgularını reddettiği görüldükten sonra.
    output['margin_control']={}
    for key,mod in [('direct',x),('temporal',alt_reader(x,False,True))]:
        output['margin_control'][key]={}
        for flag,name in ((False,'main'),(True,'reversed')):
            output['margin_control'][key][name]=decision(mod,flag,margin=True)['methods']['ham']
    return output
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    cli.parse_args().output.write_text(json.dumps(evaluate(),sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
