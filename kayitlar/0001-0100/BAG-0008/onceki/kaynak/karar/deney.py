"""T01, T09, T10. Ses kaydı değişti mi? Yeni ölçüm gerekir mi?"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from pathlib import Path
import argparse,json,hashlib
HERE=Path(__file__).resolve().parent
KINDS=('ends','middle','white')
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
def data():
    x=np.load(HERE/'enerji.npz',allow_pickle=False)['energy'].astype(float)
    ids=[r.split(',')[1] for r in (HERE/'kaynak.csv').read_text().splitlines()]
    assert x.shape==(4,160,7,8,8) and np.isfinite(x).all() and len(set(ids))==len(ids)==640
    return x
def split(x,idx,reverse=False):
    rng=np.random.default_rng(61100+idx)
    # Örnek sırası veya isimler modele girmiyor.
    stored=np.flatnonzero((np.arange(160)%8<4)^reverse)
    rng.shuffle(stored)
    labels=np.full(160,-1);labels[stored]=np.arange(80)
    order=rng.permutation(160)
    return x[idx,stored,0],x[idx,order],labels[order]
def pack(z):
    u=unit(z-z.mean(-1,keepdims=True))*np.sqrt(8)
    symbol=np.digitize(u,[-.8,0,.8]).astype('u1')
    s=symbol.reshape(len(z),16,4)
    raw=((s[:,:,0]<<6)|(s[:,:,1]<<4)|(s[:,:,2]<<2)|s[:,:,3]).tobytes()
    assert len(raw)==16*len(z)
    return raw
def decode(raw):
    b=np.frombuffer(raw,'u1')
    sym=((b[:,None]>>np.array([6,4,2,0]))&3).reshape(-1,8,8).astype(float)
    return unit(sym-sym.mean(-1,keepdims=True))
def pairs(q,ref):
    z=q-q.mean(-1,keepdims=True)
    profile=np.einsum('qbt,gbt->qgb',unit(z),ref)
    strength=np.broadcast_to(z.std(-1)[:,None,:],profile.shape)
    return np.concatenate([profile,strength,profile*strength],axis=-1)
def all_q(q,ch):
    return np.concatenate([q[:,j] for j in range(1+ch,7,2)])
def sigmoid(z):return 1/(1+np.exp(-np.clip(z,-40,40)))
def fit(x,y,seed):
    """Standartlaştırma ve öğrenme sadece geçmiş gruplarla."""
    mu=x.mean(0);sd=x.std(0).clip(1e-6)
    z=(x-mu)/sd
    rng=np.random.default_rng(seed)
    w=[rng.normal(size=(z.shape[1],8))/z.shape[1]**.5,np.zeros(8),
       rng.normal(size=(8,1))/8**.5,np.zeros(1)]
    m=[np.zeros_like(a) for a in w];v=[np.zeros_like(a) for a in w]
    step=0
    for epoch in range(45):
        for ix in np.array_split(rng.permutation(len(z)),(len(z)+127)//128):
            h=np.tanh(z[ix]@w[0]+w[1])
            e=(sigmoid(h@w[2]+w[3])-y[ix,None])/len(ix)
            dh=(e@w[2].T)*(1-h*h)
            step+=1
            for j,d in enumerate([z[ix].T@dh,dh.sum(0),h.T@e,e.sum(0)]):
                m[j]=.9*m[j]+.1*d
                v[j]=.999*v[j]+.001*d*d
                w[j]-=.006*m[j]/(1-.9**step)/(np.sqrt(v[j]/(1-.999**step))+1e-8)
    return lambda xx:sigmoid(np.tanh((xx-mu)/sd@w[0]+w[1])@w[2]+w[3]).ravel()
def train_scorer(part,seed=61001,shuffle=False):
    clean,q,lab=part
    ref=decode(pack(clean))
    xv=[];yv=[]
    for j in (0,1):
        p=pairs(all_q(q,j),ref)
        y=np.tile(lab,3)
        pos=np.flatnonzero(y>=0)
        xv.extend(p[pos,y[pos]]);yv.extend(np.ones(len(pos)))
        # Her sorguda üç farklı kuralla yanıltıcı aday ara. Doğru olanı negatiflere alma.
        cos=p[:,:,:8]
        for scores in (cos.mean(2),cos[:,:,1:7].mean(2),np.mean(p[:,:,16:],axis=2)):
            scores[pos,y[pos]]=-np.inf
            xv.extend(p[np.arange(len(p)),scores.argmax(1)])
            yv.extend(np.zeros(len(y)))
    yv=np.array(yv)
    if shuffle:yv=np.random.default_rng(61123).permutation(yv)
    return fit(np.array(xv),yv,seed)
def weights(p):
    amp=p[:,:,8:16]
    return (p[:,:,:8]*amp).sum(2)/np.maximum(1e-9,amp.sum(2))
def methods(f,control):
    def mlp(g):return lambda p:g(p.reshape(-1,p.shape[2])).reshape(p.shape[:2])
    return {'all':lambda p:p[:,:,:8].mean(2),'band':lambda p:p[:,:,1:7].mean(2),
            'dynamic':weights,'neural':mlp(f),'shuffled':mlp(control)}
def top(s):
    return s.max(1),s.argmax(1)
def threshold(s,y):
    return float(np.sort(s[y<0].max(1))[-13])
def counts(s,y,t):
    val,idx=top(s)
    old=y>=0
    hit=(idx==y)
    yes=val>t
    ok=(hit&yes)|(~old&~yes)
    return dict(old=int(sum(old)),new=int(sum(~old)),first=int(hit.sum()),right=int(sum(hit&yes)),
           wrong=int(sum(~hit&old&yes)),reject=int(sum(old&~yes)),false=int(sum(~old&yes)),
           total=int(ok.sum()),passed=bool(len(y)==480 and sum(hit&yes)>=192 and sum(~old&yes)<=12))
def evaluate(probes,fn,t):
    gallery,q,lab=probes
    ref=decode(pack(gallery))
    def score(u):return fn(pairs(u,ref))
    s=score(all_q(q,0));y=np.tile(lab,3)
    assert np.allclose(s[:,::-1],fn(pairs(all_q(q,0),ref[::-1])),atol=1e-12,rtol=0)
    out={'clean':counts(score(q[:,0]),lab,t),'total':counts(s,y,t)}
    for i,k in enumerate(KINDS):out[k]=counts(s[160*i:160*i+160],lab,t)
    return out
def record(part,fn):
    c,q,lab=part
    ref=decode(pack(c))
    p=pairs(all_q(q,0),ref)
    return p,fn(p),np.tile(lab,3)
def decision(s,y,t):
    val,ids=top(s)
    return np.where(y>=0,(val>t)&(ids==y),val<=t)
def cues(p,s,t):
    q=np.sort(s,axis=1)
    best=s.argmax(1)
    return np.c_[q[:,-1],q[:,-1]-q[:,-2],q[:,-2],abs(q[:,-1]-t),p[np.arange(len(p)),best,:16]]
def gain_training(part,fn,t,seed=61222):
    c,q,lab=part
    p,s,y=record(part,fn)
    second=fn(pairs(all_q(q,1),decode(pack(c))))
    gain=decision((s+second)/2,y,t).astype(float)-decision(s,y,t)
    return fit(cues(p,s,t),(1+gain)/2,seed)
def select_by(rank):
    order=np.random.default_rng(61009).permutation(len(rank))
    return order[np.argsort(-rank[order],kind='stable')[:120]]
def choose(p,s,t,gain):
    x=cues(p,s,t)
    return {'small_gap':select_by(-x[:,1]),'threshold':select_by(-x[:,3]),
            'learned':select_by(gain(x)),'none':np.array([],int),'all':np.arange(len(p))}
def active(part,fn,t,gain):
    c,q,lab=part
    p,s,y=record(part,fn)
    ids=choose(p,s,t,gain)
    s1=fn(pairs(all_q(q,1),decode(pack(c))))
    start=decision(s,y,t)
    end=decision((s+s1)/2,y,t)
    result={}
    for name,take in ids.items():
        joined=s.copy()
        joined[take]=(s[take]+s1[take])/2
        after=decision(joined,y,t)
        z=counts(joined,y,t)
        z.update(requests=int(len(take)),fixed=int((~start&after).sum()),
                 spoiled=int((start&~after).sum()),by_kind=[int(sum(take//160==k)) for k in range(3)])
        result[name]=z
    assert np.array_equal(decision((s+s)/2,y,t),start)
    result['same_read']=int(start.sum())
    result['random_expected']=float(.75*start.sum()+.25*end.sum())
    result['oracle_ceiling']=int(start.sum()+min(120,(end&~start).sum()))
    return result
def run():
    X=data()
    train,past,cal,last=[split(X,i) for i in range(4)]
    rev=split(X,3,True)
    raw=pack(last[0])
    assert len(set(np.frombuffer(raw,'V16').tolist()))==80
    out={'T01':{'gallery_bytes':len(raw),'gallery_sha':hashlib.sha256(raw).hexdigest(),
                'observations':len(X)*160,'test_pcm':160,'unique_codes':80},
         'T09':{},'T10':{},'sensitivity':{}}
    procs=methods(train_scorer(train),train_scorer(train,shuffle=True))
    for name,fn in procs.items():
        _,s,y=record(cal,fn)
        t=threshold(s,y)
        assert counts(s,y,t)['false']<=12
        out['T09'][name]={'cut':round(t,8),'tuning':counts(s,y,t),
             'main':evaluate(last,fn,t),'reverse':evaluate(rev,fn,t)}
        if name!='shuffled':
            g=gain_training(past,fn,t)
            out['T10'][name]={'main':active(last,fn,t,g),'reverse':active(rev,fn,t,g)}
    for j in range(5):
        fn=methods(train_scorer(train,61001+j),None)['neural']
        _,s,y=record(cal,fn);t=threshold(s,y)
        z=active(last,fn,t,gain_training(past,fn,t,61222+j))
        out['sensitivity'][str(j)]={k:(v['total'] if isinstance(v,dict) else v) for k,v in z.items()}
    return out
if __name__=='__main__':
    par=argparse.ArgumentParser()
    par.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    par.parse_args().output.write_text(json.dumps(run(),sort_keys=True,indent=2)+'\n')
