"""BAG-0007 T08–10 ana öğrenci denetimi. Eğitim ve ağ çıktıları ortak.
Adres, puan, eşik, kısıtlı ikinci gözlem ve sayım başka yoldan hesaplanır.
"""
from pathlib import Path
import argparse, hashlib, importlib.util, json, os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[v]='1'
import numpy as np

HERE=Path(__file__).resolve().parent
MAIN=HERE.parent/'ortak'
SRC=HERE.parent/'kaynak'/'karar'
spec=importlib.util.spec_from_file_location('bag7_ortak',MAIN/'deney.py')
B=importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
def sha(data):return hashlib.sha256(data).hexdigest()

def divide(x,i,reverse):
    # Sıra tohumunu koru. Beklenen doğru adresi kayıtların kendisinden bul.
    rng=np.random.default_rng(61100+i)
    pool=[j for j in range(160) if (j%8>=4)==reverse]
    gallery=x[i,rng.permutation(pool),0]
    q=x[i,rng.permutation(160)]
    lookup={row.tobytes():n for n,row in enumerate(gallery)}
    assert len(lookup)==80
    lab=np.array([lookup.get(row.tobytes(),-1) for row in q[:,0]])
    assert np.count_nonzero(lab<0)==80
    assert all(np.array_equal(a,b) for a,b in zip((gallery,q,lab),B.old.split(x,i,reverse)))
    return gallery,q,lab

def archive(model,gal):
    # 64 adet iki bitlik hücreyi tek 128 bitlik tamsayıda biriktir.
    buf=bytearray()
    for row in gal:
        number=0
        for b in range(8):
            for v in row[b]:
                digit=sum(int(v>edge) for edge in model.edges[b,0])
                number=4*number+digit
        buf.extend(number.to_bytes(16,'big'))
    bits=np.unpackbits(np.frombuffer(buf,dtype=np.uint8)).reshape(80,8,8,2)
    ref=2*bits[...,0]+bits[...,1]
    assert len(buf)==1280 and np.array_equal(ref,model.store(gal))
    return ref,sha(buf)

def independent(model,u,ref):
    # Ortak öğrenilmiş hücre ağı. Adres puanı matris çarpımı olmadan hesaplanır.
    p=model.cell(B.cues(u,model.edges)).reshape(len(u),8,8,4)
    ll=np.log(np.maximum(p,1e-8)/model.prior[:,None,:])
    b,t=np.indices((8,8))
    score=np.column_stack([ll[:,b,t,r].sum((1,2)) for r in ref])
    ranks=np.argsort(-score,axis=1,kind='stable')[:,:5]
    idx=ranks[:,0]
    first=np.arange(len(u))
    best=score[first,idx]
    taken=ll[first[:,None,None],b,t,ref[idx]]
    mean=(ll*p).sum(-1)
    spread=np.sqrt((p*np.square(ll-mean[...,None])).sum((1,2,3))).clip(.1)
    dev=(taken-mean).sum(-1)
    expected=mean.sum((1,2))
    delta=best-expected
    features=np.column_stack([best,best-score[first,ranks[:,1]],delta,delta/spread,
                              expected,spread,taken.min((1,2)),dev.min(1),np.abs(dev).mean(1),
                              best-score[first,ranks[:,4]]])
    conf=model.trust(features)[:,1]
    j,c,f=model.predict(u,ref)
    assert np.array_equal(idx,j)
    assert np.allclose(f,features,rtol=0,atol=1e-10) and np.allclose(c,conf,rtol=0,atol=1e-10)
    return idx,conf

def score(lab,idx,conf,cut,block):
    z=dict.fromkeys(['old','new','first','right','wrong','reject','false','total'],0)
    correct=[]
    for j in block:
        y=lab[j%160]
        known=y>=0
        yes=conf[j]>cut
        z['old' if known else 'new']+=1
        if known:
            if idx[j]==y:z['first']+=1
            z['reject' if not yes else 'right' if idx[j]==y else 'wrong']+=1
            good=yes and idx[j]==y
        else:
            if yes:z['false']+=1
            good=not yes
        correct.append(bool(good))
    z['total']=sum(correct)
    return z,np.array(correct)

def shifted(u,shift):
    if not shift:return u
    prev=np.take(u,[0,0,1,2,3,4,5,6],axis=-1)
    return np.logaddexp(np.log(.75)+u,np.log(.25)+prev)

def audit():
    if not __debug__:raise RuntimeError('Denetim için Python -O kullanmayın.')
    expected=json.loads((MAIN/'sonuc.json').read_text())['primary']
    with np.load(SRC/'enerji.npz',allow_pickle=False) as f:x=f['energy'].astype(float)
    assert x.shape==(4,160,7,8,8) and np.isfinite(x).all()
    sources=[line.split(',')[1] for line in (SRC/'kaynak.csv').read_text().splitlines()]
    assert len(set(sources))==len(sources)==640
    # Öğrencinin kurucusuna son iki grubun belleğini bile verme.
    model=B.Student(x[:2].copy())
    weights=sha(b''.join(v.tobytes() for v in model.par))
    assert weights==expected['weights']
    result={'weights':weights,'train_groups_only':[0,1],'unique_pcm':len(sources)}
    for name,i in [('cal',2),('main',3),('reverse',3),('shift',3)]:
        gallery,q,lab=divide(x,i,name=='reverse')
        ref,gallery_hash=archive(model,gallery)
        if name=='main':assert gallery_hash==expected['gallery_sha256']
        u=shifted(q[:,[1,3,5,0]].transpose(1,0,2,3).reshape(640,8,8),name=='shift')
        idx,c=independent(model,u,ref)
        if name=='cal':
            a=sorted((c[j] for j in range(480) if lab[j%160]<0),reverse=True)[12]
            b=sorted((c[j] for j in range(480,640) if lab[j%160]<0),reverse=True)[4]
            cut=float(max(a,b))
            assert abs(cut-expected['threshold'])<1e-10
            result['cut']=float(f'{cut:.12g}')
        z=result[name]={'gallery_sha256':gallery_hash,'addresses_checked':len(u)}
        for kind,block in [('noise',range(480)),('ends',range(160)),('middle',range(160,320)),
                           ('white',range(320,480)),('clean',range(480,640))]:
            z[kind],ok=score(lab,idx,c,cut,block)
            if kind=='noise':before=ok
            assert z[kind]==expected[name][kind],(name,kind)
        if name=='cal':continue
        # Sıra ilk puanlarla sabitlenir. Ardından tek tek 120 ek okuma yapılır.
        draw=np.random.default_rng(7791).permutation(480).tolist()
        take=sorted(draw,key=lambda j:abs(c[j]-.5))[:120]
        check=expected[name]['second']['doubt']
        assert len(set(take))==120 and sorted(take)==check['selected']
        newidx=idx.copy()
        newc=c.copy()
        for j in take:
            extra=shifted(q[j%160,2+2*(j//160)],name=='shift')
            merged=np.logaddexp(u[j],extra)-np.log(2)
            a,b=independent(model,merged[None],ref)
            newidx[j],newc[j]=a[0],b[0]
        s,after=score(lab,newidx,newc,cut,range(480))
        s.update(fixed=int((after&~before).sum()),spoiled=int((before&~after).sum()),
                 delta=int(after.sum()-before.sum()),fresh=len(take),
                 by_kind=[sum(j//160==h for j in take) for h in range(3)])
        assert all(v==check[k] for k,v in s.items())
        z['doubt']=s
    result['verified']=True
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=HERE/'denetim.json')
    path=parser.parse_args().output
    path.write_text(json.dumps(audit(),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
