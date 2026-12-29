"""T08–10 ilk göreli model. Eğitim fonksiyonları ve hücre ağı ortak.
Yalnız ilk dört grup. Kayıtlı WAV dosyaları gerekmez.
"""
import os, argparse, hashlib, importlib.util, json
from pathlib import Path
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[v]='1'
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
DATA=ROOT/'veri'
MAIN=ROOT/'ortak'
spec=importlib.util.spec_from_file_location('ana8',MAIN/'deney.py')
B=importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
NAMES=('clean','ends','middle','white','voice','hard_white')
PAIRS=(('lucas','yweweler',15),('lucas','yweweler',7),('george','nicolas',31),('jackson','theo',39))

def records():
    seen=set()
    counts=[]
    src=ROOT/'onceki'/'kaynak'
    old={r.split(',')[1] for r in (src/'karar'/'kaynak.csv').read_text().splitlines()}
    with np.load(src/'aktarim'/'ek.npz',allow_pickle=False) as z:
        old.update(z['pcm'].tolist())
    assert len(old)==800
    for i,(a,b,start) in enumerate(PAIRS):
        lines=(DATA/f'grup{i}.csv').read_text().splitlines()
        assert len(lines)==160
        group=set()
        for j,line in enumerate(lines):
            name,pcm,background=line.split(',')
            who=(a,b)[j//8%2]
            assert name==f'{j//16}_{who}_{start+j%8}.wav'
            assert pcm not in seen and len(pcm)==64
            assert background.endswith(f'_{15+j%8}.wav')
            seen.add(pcm);group.add(pcm)
        counts.append(len(group&old))
        with np.load(DATA/f'grup{i}.npz',allow_pickle=False) as z:
            assert ('train' in z.files)==(i==0)
            assert z['meta'].shape==(160,4)
            for j,m in enumerate(z['meta']):
                r=np.random.default_rng(802000+i*160+j)
                lim=8*(16,20,21,24)[i]
                ll=i+3
                expected=[r.integers(-lim,lim+1),r.integers(-lim,lim+1),
                          r.uniform(-ll,ll),r.uniform(-1.5*ll,1.5*ll)]
                assert np.array_equal(m,expected)
    assert counts==[160,0,0,0] and len(seen)==640
    return {'unique_target_pcm':len(seen),'old_overlaps':counts,'metadata_checked':len(seen)}

def norm(x):
    level=np.exp(x)
    return np.log(level/level.mean(axis=(-2,-1),keepdims=True))

def independent(model,i,rev):
    assert i in (1,2,3)
    edges,prior,net=model
    with np.load(DATA/f'grup{i}.npz',allow_pickle=False) as z:
        g=norm(z['archive'].astype(float))
        q=norm(z['query'][:,:4 if i==1 else 6].astype(float))
    rng=np.random.default_rng(81100+i)
    gal=rng.permutation([j for j in range(160) if bool(j%8>=4)==rev])
    sequence=rng.permutation(160)
    addresses={int(j):addr for addr,j in enumerate(gal)}
    y=np.tile([addresses.get(int(j),-1) for j in sequence],q.shape[1])
    codes=np.stack([np.searchsorted(edges[b,0],g[gal,b],side='left') for b in range(8)],1)
    bits=np.stack([codes>>1,codes&1],axis=-1).reshape(80,128)
    raw=np.packbits(bits.astype('u1'),axis=1).tobytes()
    assert len(raw)==1280 and raw==B.store(np.array(g[gal]),model,False)
    obs=np.concatenate([q[sequence,k] for k in range(q.shape[1])])
    # Her zaman konumunda arşivdeki her kaydın 64 puanını doğrudan topla.
    pr=np.vstack([net(B.base.cues(part,edges)) for part in np.array_split(obs.reshape(-1,8,8),32)])
    pr=pr.reshape(len(obs),13,8,8,4)
    ll=np.log(np.maximum(pr,1e-8)/prior[:,None,:])
    b,t=np.indices((8,8))
    scores=np.stack([ll[:,:,b,t,r].sum((2,3)) for r in codes],axis=1)
    best_by_addr=scores.max(2)
    rank=np.argsort(-best_by_addr,axis=1,kind='stable')
    rows=np.arange(len(obs));idx=rank[:,0]
    win=scores[rows,idx].argmax(1)
    p=pr[rows,win];logp=ll[rows,win]
    best=best_by_addr[rows,idx]
    cell=logp[rows[:,None,None],b,t,codes[idx]]
    mean=(p*logp).sum(-1)
    sd=np.sqrt((p*(logp-mean[...,None])**2).sum((1,2,3))).clip(.1)
    expected=mean.sum((1,2))
    dev=(cell-mean).sum(2)
    f=np.column_stack([best,best-best_by_addr[rows,rank[:,1]],best-expected,
                       (best-expected)/sd,expected,sd,cell.min((1,2)),dev.min(1),
                       np.abs(dev).mean(1),best-best_by_addr[rows,rank[:,4]]])
    return idx,f,win,y,sequence

def pick(idx,c,y):
    # Kirli ve temiz gruplar ayrı sınırlarla tek ortak eşiği belirler.
    levels=sorted(set(c[:640]))
    candidates=[np.nextafter(levels[0],-np.inf)]+[(a+b)/2 for a,b in zip(levels,levels[1:])]+[levels[-1]]
    valid=[]
    for threshold in candidates:
        accepted=c[:640]>threshold
        fp=accepted&(y[:640]<0)
        if fp[:160].sum()>4 or fp[160:].sum()>12:continue
        decisions=np.where(accepted,idx[:640],-1)
        valid.append((int((decisions==y[:640]).sum()),-int(fp.sum()),threshold))
    return float(max(valid)[2])

def tally(row,network,t):
    idx,f,offset,y,order=row
    pred=np.where(network(f)[:,1]>t,idx,-1)
    def count(rows):
        z={k:0 for k in ('old','new','first','right','false','reject','wrong','total')}
        for j in rows:
            if y[j]<0:
                z['new']+=1
                if pred[j]>=0:z['false']+=1
            else:
                z['old']+=1
                if idx[j]==y[j]:z['first']+=1
                z['right' if pred[j]==y[j] else 'reject' if pred[j]<0 else 'wrong']+=1
            if pred[j]==y[j]:z['total']+=1
        return z
    res={k:count(range(j*160,j*160+160)) for j,k in enumerate(NAMES)}
    res['noise']=count(range(160,640))
    res['chosen']=np.bincount(offset[160:640],minlength=13).tolist()
    res['per_speaker']=[count(j for j in range(160,640) if (order[j%160]//8)%2==speaker) for speaker in (0,1)]
    res['goal']=res['noise']['false']<=12 and res['noise']['right']>=192 and res['clean']['false']<=4
    return res

def run():
    if not __debug__:raise RuntimeError('Denetimde -O kullanılmamalı.')
    report=records()
    original=json.loads((MAIN/'sonuc.json').read_text())['relative']
    expected=original['results']['scan_trust']
    # Hücre eğitimi yalnız grup0. Güven eğitimi yalnız grup1.
    model=B.fit(True,8008)
    train=B.compute(model,True,1,['scan'])
    for rev,key in ((False,'main'),(True,'reverse')):
        independent_train=independent(model,1,rev)
        for j,(a,b) in enumerate(zip(independent_train,train['scan',key])):
            if j==1:assert np.allclose(a,b,rtol=0,atol=1e-8)
            else:assert np.array_equal(a,b)
    trust=B.trust_net(train,'scan',8008)
    # Grup2, ana yön, yalnız temiz ve ilk üç gürültü koşulu.
    cal=B.compute(model,True,2,['scan'])['scan','main']
    cut=pick(cal[0],trust(cal[1])[:,1],cal[3])
    digest=hashlib.sha256(B.saved(model,(trust,cut))).hexdigest()
    assert digest==original['sha256'] and cut==expected['threshold']
    report.update(weight_sha256=digest,cut=cut)
    for k,i,rev in [('tune',2,False),('main',3,False),('reverse',3,True)]:
        row=independent(model,i,rev)
        if i==2:
            t=pick(row[0],trust(row[1])[:,1],row[3])
            assert abs(cut-t)<1e-9
        result=tally(row,trust,cut)
        assert result==expected[k],k
        report[k]=result
    return dict(report,verified=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=HERE/'denetim.json')
    path=parser.parse_args().output
    path.write_text(json.dumps(run(),indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
