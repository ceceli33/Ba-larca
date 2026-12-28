"""CPU / NumPy.  Eğitim sinyali, satırda birlikte gelen iki ölçümdür."""
import os
for k in ["OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","BLIS_NUM_THREADS"]:
    os.environ[k]="1"
from pathlib import Path
import json, time, argparse
import numpy as np

D, H, N, K = 8, 16, 256, 8
SEEDS = list(range(37001,37009))
def unit(x):
    return x / np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def pixels(r, ids, test):
    n=len(ids)
    y,x=np.mgrid[-5.5:6:1,-5.5:6:1]
    angle=(ids*np.pi/4+r.normal(0,.105 if test else .055,n))[:,None,None]
    z=np.cos(angle)*x+np.sin(angle)*y-r.uniform(-2.1 if test else -1.6,2.1 if test else 1.6,(n,1,1))
    ridge=np.exp(-.5*(z/r.uniform(.65,1.45,(n,1,1)))**2)
    amp=r.uniform(45,101,(n,1,1))*r.choice([-1,1],(n,1,1))
    raw=r.uniform(101,155,(n,1,1))+amp*ridge+r.normal(0,14 if test else 9,ridge.shape)
    return np.rint(raw).clip(0,255).astype(np.uint8)

def pcm(r, ids, test):
    n=len(ids)
    f=np.fft.rfftfreq(1024,1/16000)
    center=(np.array([850,2200,3900,6100])[ids]+r.normal(0,180 if test else 95,n))[:,None]
    spec=np.fft.rfft(r.normal(size=(n,1024)))
    wave=np.fft.irfft(spec*np.exp(-.5*((f-center)/310)**2),n=1024)
    wave=wave/wave.std(axis=1,keepdims=True)+r.normal(0,.72 if test else .45,wave.shape)
    return np.rint(wave*r.uniform(2200,5800,(n,1))).clip(-32768,32767).astype('<i2')

def preprocess(P,S):
    x=P.reshape(len(P),-1).astype(float)
    x=unit(x-x.mean(axis=1,keepdims=True))
    s=S.astype(float)
    energy=(abs(np.fft.rfft(s,axis=1)[:,1:])**2).reshape(len(S),16,32).mean(axis=2)
    y=np.log(1+energy)
    return x,unit(y-y.mean(axis=1,keepdims=True))

def pairs(r,perm,n,test=False):
    label=r.integers(4,size=n)
    return preprocess(pixels(r,label,test),pcm(r,perm[label],test))

def trials(r,perm):
    # Dört ayrı yön. İlk ikinin sırası adil, hedef bunlardan rastgele biri.
    ids=np.argsort(r.random((N,4)),axis=1)
    target=r.integers(2,size=N)
    x,y=preprocess(pixels(r,ids.flatten(),True),pcm(r,perm[ids.flatten()],True))
    return x.reshape(N,4,-1),y.reshape(N,4,-1),target

def simple(x):
    p=x.reshape(-1,12,12)
    q=np.stack([(d*d).mean(axis=(1,2)) for d in
                (p[:,1:]-p[:,:-1], p[:,:,1:]-p[:,:,:-1],
                 p[:,1:,1:]-p[:,:-1,:-1], p[:,1:,:-1]-p[:,:-1,1:])],axis=1)
    # Ölçülen yön enerjilerini o karedeki ortalamaya göre karşılaştır.
    return unit(q-q.mean(axis=1,keepdims=True))

def init(r):
    p={"M":np.eye(D)}
    for name,dim in [('v',144),('a',16)]:
        p[name+'W']=r.normal(0,.52,(dim,H))
        p[name+'b']=r.normal(0,.27,H)
        p[name+'U']=r.normal(0,1/np.sqrt(H),(H,D))
    return p

def encode(p,x,name):
    h=np.tanh(x@p[name+'W']+p[name+'b'])
    return h@p[name+'U'],h

def softmax(a):
    e=np.exp(a-a.max(axis=1,keepdims=True))
    return e/e.sum(axis=1,keepdims=True)

def loss_grad(p,x,y,freeze):
    v,hv=encode(p,x,'v')
    a,ha=encode(p,y,'a')
    scores=(v@p['M'])@a.T/np.sqrt(D)
    row,col=softmax(scores),softmax(scores.T)
    loss=-.5*(np.log(row.diagonal()).mean()+np.log(col.diagonal()).mean())
    dz=(.5*(row+col.T)-np.eye(len(v)))/(len(v)*np.sqrt(D))
    grad={'M':v.T@dz@a}
    if not freeze:
        for name,inp,h,delta in [('v',x,hv,(dz@a)@p['M'].T),('a',y,ha,(dz.T@v)@p['M'])]:
            grad[name+'U']=h.T@delta
            dh=(delta@p[name+'U'].T)*(1-h*h)
            grad[name+'b']=dh.sum(axis=0)
            grad[name+'W']=inp.T@dh
    return loss,grad

def train(p,r,X,Y,freeze):
    keys=['M'] if freeze else list(p)
    m={k:np.zeros_like(p[k]) for k in keys}
    v={k:np.zeros_like(p[k]) for k in keys}
    step=0
    trace=[]
    for epoch in range(18):
        losses=[]
        for idx in r.permutation(len(X)).reshape(-1,32):
            step+=1
            loss,g=loss_grad(p,X[idx],Y[idx],freeze)
            losses.append(loss)
            for k in keys:
                m[k]=.9*m[k]+.1*g[k]
                v[k]=.999*v[k]+.001*g[k]**2
                p[k]-=(.027 if freeze else .009)*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8)
        trace.append(float(np.mean(losses)))
    return trace

def gradcheck():
    r=np.random.default_rng(987)
    p=init(r)
    x,y=unit(r.normal(size=(6,144))),unit(r.normal(size=(6,16)))
    _,g=loss_grad(p,x,y,False)
    errors=[]
    for k,t in p.items():
        vec=unit(r.normal(size=t.size)).reshape(t.shape)
        eps=1.e-5
        plus=loss_grad({**p,k:t+eps*vec},x,y,False)[0]
        minus=loss_grad({**p,k:t-eps*vec},x,y,False)[0]
        errors.append(abs((plus-minus)/(2*eps)-(g[k]*vec).sum()))
    assert max(errors)<1e-6
    return max(errors)

def features(p,x,y):
    if p is None:
        return simple(x),y
    return encode(p,x,'v')[0],encode(p,y,'a')[0]

def choose(m,v,a,n):
    # Son n çifti yalnız gözlemle. Sonuç veya ortam etiketi girmez.
    v,a=v[:,-n:],a[:,-n:]
    corr=v.transpose(0,2,1)@a
    scores=corr.reshape(len(v),-1)@unit(m.reshape(2,-1)).T
    return scores.argmax(axis=1)

def compare(v,a,mat,qv,qa):
    # İlk iki adayın içinden seçilen sorgu, dört aday için de geçerli.
    image=(v@mat@qa[:,:,None]).squeeze(-1)
    sound=(a@mat.transpose(0,2,1)@qv[:,:,None]).squeeze(-1)
    return image,sound

def evaluate(p,m,world,query,hist,wrong,rnd,shuf):
    x,y,qi=query
    v,a=features(p,x.reshape(N*4,-1),y.reshape(N*4,-1))
    v,a=v.reshape(N,4,-1),a.reshape(N,4,-1)
    def history(data):
        u,w=features(p,*data)
        return u.reshape(N,K,-1), w.reshape(N,K,-1)
    h=history(hist)
    z=history(wrong)
    routes={'only_A':np.zeros(N,dtype=int),'overwrite_B':np.ones(N,dtype=int),
            'known':np.full(N,world),'random':rnd,'misleading':choose(m,*z,K)}
    for k in [1,2,4,8]:
        routes['hist'+str(k)]=choose(m,*h,k)
    qv,qa=v[np.arange(N),qi],a[np.arange(N),qi]
    out={}
    for key,rt in routes.items():
        si,sa=compare(v,a,m[rt],qv,qa)
        out[key]={'pair_v':int((si[:,:2].argmax(axis=1)==qi).sum()),
                  'pair_a':int((sa[:,:2].argmax(axis=1)==qi).sum()),
                  'route':int((rt==world).sum())}
        if key=='hist8':
            # Dört adayın önce sırasını karıştır. Sorgu sinyali değişmez.
            ii=np.arange(N)[:,None]
            order=shuf[0]
            for name,scores in [('four_v',si),('four_a',sa)]:
                out[key][name]=int((order[np.arange(N),scores[ii,order].argmax(axis=1)]==qi).sum())
            sv,_=compare(v,a,m[rt],qv,qa[shuf[1]])
            out[key]['shuffle_audio']=int((sv[:,:2].argmax(axis=1)==qi).sum())
    return out

def timing(p,m,query,hist):
    x,y,qi=query
    # İki adaylı iki yön. 8 bağlam çifti işlenir. Giriş ölçekleme ve FFT hariç.
    def run():
        u,w=features(p,*hist)
        rt=choose(m,u.reshape(N,K,-1),w.reshape(N,K,-1),K)
        v,a=features(p,x[:,:2].reshape(N*2,-1),y[:,:2].reshape(N*2,-1))
        v,a=v.reshape(N,2,-1),a.reshape(N,2,-1)
        return [t.argmax(axis=1) for t in compare(v,a,m[rt],v[np.arange(N),qi],a[np.arange(N),qi])]
    run()
    vals=[]
    for _ in range(11):
        t=time.process_time_ns()
        run()
        vals.append((time.process_time_ns()-t)/1000/N)
    return float(np.median(vals))

def run(seed,timed):
    r,randtrain,randtest=[np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(3)]
    A=r.permutation(4)
    B=r.permutation(4)
    while (A==B).any():
        B=r.permutation(4)
    sets=[pairs(r,perm,512) for perm in (A,B)]
    p=init(randtrain)
    initial={k:t.copy() for k,t in p.items()}
    trace_a=train(p,randtrain,*sets[0],False)
    prior={k:t.copy() for k,t in p.items()}
    trace_b=train(p,randtrain,*sets[1],True)
    assert all(np.array_equal(p[k],prior[k]) for k in p if k!='M')
    m=np.stack([prior['M'],p['M']])
    linear=np.stack([simple(x).T@y/len(x) for x,y in sets])
    row={'seed':seed,'loss_A_first_last':[trace_a[0],trace_a[-1]],'loss_B_first_last':[trace_b[0],trace_b[-1]],
         'changed_l2':{k:float(np.linalg.norm(t-initial[k])) for k,t in prior.items()},
         'B_bridge_change_l2':float(np.linalg.norm(m[1]-m[0])),
         'frozen_encoders_unchanged':True,
         'values':{'neural':sum(v.size for k,v in p.items() if k!='M')+m.size,'basic':linear.size},
         'us_per_trial':{}}
    for i,perm in enumerate((A,B)):
        query=trials(randtest,perm)
        hist=pairs(randtest,perm,N*K,True)
        wrong=pairs(randtest,(B,A)[i],N*K,True)
        rnd=randtest.integers(2,size=N)
        shuf=(np.argsort(randtest.random((N,4)),axis=1),randtest.permutation(N))
        w='AB'[i]
        row[w]={}
        for name,net,mem in [('neural',p,m),('basic',None,linear)]:
            row[w][name]=evaluate(net,mem,i,query,hist,wrong,rnd,shuf)
            if timed and i==0:
                row['us_per_trial'][name]=timing(net,mem,query,hist)
        for name in ['v','a']:
            reset={k:(initial[k] if k.startswith(name) else p[k]) for k in p}
            row[w]['reset_'+name]=evaluate(reset,m,i,query,hist,wrong,rnd,shuf)['known']
    return row

def aggregate(rows):
    def avg(rows):
        return {k:sum(r[k] for r in rows) for k in rows[0]}
    ans={}
    for w in 'AB':
        ans[w]={}
        for name in ['neural','basic']:
            ans[w][name]={k:avg([r[w][name][k] for r in rows]) for k in rows[0][w][name]}
        for name in ['reset_v','reset_a']:
            ans[w][name]=avg([r[w][name] for r in rows])
    return ans

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=Path('sonuc.json'))
    parser.add_argument('--timing',action='store_true')
    args=parser.parse_args()
    err=gradcheck()
    rows=[run(seed,args.timing) for seed in SEEDS]
    result={'numpy':np.__version__,'grad_max_error':err,'N_per_world':N*len(rows),'seeds':rows,'counts':aggregate(rows)}
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('Her ortam ve yön için sınama sayısı',result['N_per_world'])
    for w in 'AB':
        for name in ['neural','basic']:
            print(w,name)
            for k,s in result['counts'][w][name].items():
                print(k, ' '.join('%s %.2f'%(m,c*100/(len(rows)*N)) for m,c in s.items()))
        print(result['counts'][w]['reset_v'],result['counts'][w]['reset_a'])
