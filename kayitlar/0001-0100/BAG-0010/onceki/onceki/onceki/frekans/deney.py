"""BAG-0007 T02–03. Alt ve üst sınırları sorgudan seç, temiz izi yalnız eğitimde hedef al."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
import numpy as np
import argparse,json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'kaynak'
CASES=['temiz']+[f'{k}_{s}' for s in [0,10] for k in ('alt','ust','iki_uc','orta','beyaz','konusma')]
SEEDS=[70201,70202,70203,70204,70205]
def load():
    with np.load(SRC/'frekans/olcum.npz',allow_pickle=False) as z:
        tr,cal=z['packed']
        old=set(z['pcm'])
        assert len(old)==480
    with np.load(SRC/'aktarim/ek.npz',allow_pickle=False) as z:
        test=z['packed']
        assert z['files'][:160].tolist()==[f'{d}_{s}_{i}.wav' for i in range(39,47)
                                   for s in ('george','nicolas') for d in range(10)]
        assert len(set(z['pcm']))==320 and not old.intersection(z['pcm'][:160])
    assert all(z.shape==(160,5,13,64) and z.dtype==np.uint8 for z in (tr,cal,test))
    return tr,cal,test

def unpack(p):
    return np.stack([p>>4,p&15],-1).reshape(*p.shape[:-1],8,16).astype(float)
def centered(x):
    z=x-x.mean(-2,keepdims=True)
    return z,z/np.maximum(np.linalg.norm(z,axis=-2,keepdims=True),1e-10)
def cues(x):
    # Her satır ayrı sorgu. Bir sorguda başka sorguların veya koşulların bilgisi yok.
    z,u=centered(x)
    m=x.mean(-2);s=x.std(-2)
    def neighbors(x):
        return (x[...,[0]+list(range(15))]+x[...,list(range(1,16))+[15]])/2
    def shared(x):return np.broadcast_to(x,m.shape)
    return np.stack([m,s,x.max(-2),x.min(-2),np.abs(np.diff(x,axis=-2)).mean(-2),
                     neighbors(m),neighbors(s),np.sum(u*neighbors(u),axis=-2),
                     s.mean(-1,keepdims=True)+0*m,m.mean(-1,keepdims=True)+0*m,
                     shared(s.max(-1,keepdims=True)),shared(np.arange(16))],axis=-1)
def learn(tr,seed,shuffle=False):
    x=unpack(tr[:,0])
    u=centered(x)[1]
    # Sürekli hedef, aynı kanalın temiz zaman yönüyle örtüşmesi.
    y=(u*u[:,0:1]).sum(-2).reshape(-1,1)
    if shuffle:y=np.random.default_rng(70211).permutation(y)
    feat=cues(x).reshape(len(y),-1)
    mu=feat.mean(0);sd=feat.std(0).clip(1e-9)
    d=(feat-mu)/sd
    g=np.random.default_rng(seed)
    w=[g.normal(0,1/np.sqrt(d.shape[1]),(d.shape[1],12)),np.zeros(12),g.normal(0,1/np.sqrt(12),(12,1)),np.zeros(1)]
    a=[np.zeros_like(p) for p in w];b=[p.copy() for p in a]
    step=0
    for epoch in range(32):
        for idx in np.array_split(g.permutation(len(y)),len(y)//256):
            h=np.tanh(d[idx]@w[0]+w[1])
            o=np.tanh(h@w[2]+w[3])
            e=(o-y[idx])*(1-o*o)/len(idx)
            dh=(e@w[2].T)*(1-h*h)
            step+=1
            for i,v in enumerate((d[idx].T@dh,dh.sum(0),h.T@e,e.sum(0))):
                a[i]=a[i]*.9+.1*v;b[i]=b[i]*.999+.001*v*v
                w[i]-=.005*a[i]/(1-.9**step)/(np.sqrt(b[i]/(1-.999**step))+1e-8)
    def predict(c):
        h=np.tanh((c-mu)/sd@w[0]+w[1])
        return np.tanh(h@w[2]+w[3])[...,0].clip(0,.985)
    return predict

def windows(k):
    return np.stack([((np.arange(16)>=i)&(np.arange(16)<i+k)).astype(float) for i in range(17-k)])
ONE=windows(6)
THREE=windows(3)
TWO=np.stack([v+w for i,v in enumerate(THREE) for w in THREE[i+3:]])
assert len(TWO)==66 and (TWO.sum(1)==6).all() and TWO.max()==1
def six(x):
    m=np.zeros_like(x)
    np.put_along_axis(m,np.argsort(-x,axis=-1,kind='stable')[...,:6],1.,axis=-1)
    return m
def evidence(r):
    # Sıfır ortalama yüzünden 8 boyuttan 7 kalır. Birim küredeki t kosinüsünün
    # boş model ağırlığı (1-t²)^2. Sayısal integral kararlılık için t-1 ile.
    k=r*(7-r*r)/(1-r*r)
    t,w=np.polynomial.legendre.leggauss(64)
    w=w*(1-t*t)**2
    b=-np.log(np.exp(k[...,None]*(t-1))@(w/w.sum()))
    return k,b
def score_all(p,model,shuf=None):
    q=unpack(p[:,0]).reshape(-1,8,16)
    perm=np.random.default_rng(70212).permutation(80)
    idx=13*perm
    z,u=centered(q)
    sim=np.einsum('ntb,gtb->ngb',u,u[idx])
    inputs=cues(q)
    rel=model(inputs)
    norm=(z*z).sum(1)
    varied=six(norm)
    bands={'tek6':ONE[((rel**2)@ONE.T).argmax(1)],'iki3':TWO[((rel**2)@TWO.T).argmax(1)],
           'serbest6':six(rel),'yumusak':np.ones_like(rel),'sabit6':np.broadcast_to(ONE[1],rel.shape),
           'degisken6_ag':varied}
    assert all((x.sum(1)==6).all() for n,x in bands.items() if n!='yumusak')
    out={}
    def add(name,s):
        s=np.round(s.reshape(160,13,80),9)
        peak=s.max(-1)
        valid=(s==peak[...,None]).sum(-1)==1
        out[name]=(np.where(valid,perm[s.argmax(-1)],-1),np.where(valid,peak,-1e10))
    def apply(reliability,masks):
        k,b=evidence(reliability)
        for n,v in masks.items():
            add(n,np.einsum('nb,ngb->ng',k*v,sim)+((b-k)*v).sum(-1,keepdims=True))
    apply(rel,bands)
    if shuf is not None:
        apply(shuf(inputs),{'karisik':bands['yumusak']})
        apply(norm/(norm+8),{'basit':bands['yumusak']})
        # BAG-0006 kosinüs kontrolleri. Altı kanalda ortak bir ölçek.
        a=unpack(p[:,3]).reshape(-1,128);a-=a.mean(-1,keepdims=True)
        a/=np.linalg.norm(a,axis=-1,keepdims=True)
        add('cift',a@a[idx].T)
        den=np.sqrt((varied*norm).sum(-1,keepdims=True)*(varied@norm[idx].T))
        add('degisken6',np.einsum('ntb,gtb->ng',z*varied[:,None],z[idx])/np.maximum(den,1e-12))
        # Ek inceleme: yalnız puanlayıcıyı değiştir. Her kanalın katkısını w ile tart.
        for name,mask in bands.items():
            v=rel**2 if name=='yumusak' else mask
            den=np.sqrt((v*norm).sum(-1,keepdims=True)*(v@norm[idx].T))
            add(name+'_kos',np.einsum('ntb,gtb->ng',z*v[:,None],z[idx])/np.maximum(den,1e-12))
        assert all(np.array_equal(x,y) for x,y in zip(out['degisken6_ag_kos'],out['degisken6']))
    where={}
    for i,s in enumerate(CASES):
        m=bands['iki3'][i::13].astype(int)
        split=1+((m[:,1:]>m[:,:-1]).sum(-1))-(1-m[:,0])
        assert ((split==1)|(split==2)).all()
        where[s]={'ayrik':int((split==2).sum()),'secim':m.sum(0).tolist(),
                  'guven':np.round(rel[i::13].mean(0),4).tolist()}
    return out,where

def evaluate(dev,out):
    counts={}; paired={}; decisions={}
    for n,(winner,val) in out.items():
        cut=float(np.sort(dev[n][1][80:],axis=0)[-5].max())
        assert (dev[n][1][80:]>cut).sum(0).max()<=4
        yes=val>cut
        hit=winner[:80]==np.arange(80)[:,None]
        correct=np.vstack((hit&yes[:80],~yes[80:]))
        decisions[n]=correct
        item={'esik':cut,'kosullar':{}}
        for i,s in enumerate(CASES):
            ok=hit[:,i];a=yes[:80,i]
            item['kosullar'][s]=dict(ilk=int(ok.sum()),dogru=int((a&ok).sum()),
                yanlis_adres=int((a&~ok).sum()),ret=int((~a).sum()),yanlis_yeni=int(yes[80:,i].sum()),
                toplam=int(correct[:,i].sum()))
        for j,tag in [(1,'esit'),(7,'hafif')]:
            rows=[item['kosullar'][s] for s in CASES[j:j+6]]
            item[tag]={k:sum(r[k] for r in rows) for k in rows[0]}
        item['asan']=[s for s in CASES if item['kosullar'][s]['yanlis_yeni']>4]
        counts[n]=item
    for a,b in [('iki3','tek6'),('yumusak','degisken6'),('yumusak','degisken6_ag'),('yumusak','basit'),('iki3_kos','tek6_kos'),('yumusak_kos','degisken6'),('tek6_kos','degisken6')]:
        if b not in decisions:continue
        x,y=decisions[a],decisions[b]
        paired[a+'__'+b]={s:[int(u),int(v)] for s,u,v in zip(CASES,(x&~y).sum(0),(~x&y).sum(0))}
    return {'yontem':counts,'eslesmis':paired}
def run():
    train,cal,test=load()
    main=learn(train,SEEDS[0]);shuf=learn(train,SEEDS[0],True)
    dev,_=score_all(cal,main,shuf)
    out,where=score_all(test,main,shuf)
    rev,_=score_all(np.roll(test,80,axis=0),main,shuf)
    res={'plan':hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest(),
         'ana':evaluate(dev,out),'ters':evaluate(dev,rev),'kanallar':where,'baslangic':{}}
    for seed in SEEDS:
        if seed==SEEDS[0]:ev=res['ana']
        else:
            model=learn(train,seed)
            ev=evaluate(score_all(cal,model,shuf)[0],score_all(test,model,shuf)[0])
        res['baslangic'][str(seed)]={n:ev['yontem'][n]['esit'] for n in ('tek6','iki3','yumusak','degisken6_ag','tek6_kos','iki3_kos','yumusak_kos')}
    return res
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    cli.parse_args().output.write_text(json.dumps(run(),indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf8')
