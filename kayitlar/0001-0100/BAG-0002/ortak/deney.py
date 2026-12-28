"""BAG-0002 · Üç giriş, on kavram ve işaretin belirsizliği."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
import argparse,json,hashlib,struct
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits
from olcum import read
import bicimler,baglam
BASE=Path(__file__).resolve().parent
WORDS='sıfır bir iki üç dört beş altı yedi sekiz dokuz'.split()
# Türkçe biçimden tutarlı 32 bileşenli ikili bir çıpa. Bir sözlük ya da cümle modeli öğrenmiyor.
def textcode(word):
    bits=np.unpackbits(np.frombuffer(hashlib.sha256(word.encode('utf8')).digest()[:4],np.uint8))
    return (2*bits.astype(float)-1)
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
ANCHOR=unit(np.array([textcode(t) for t in WORDS]))
def train(x,y,seed):
    rng=np.random.default_rng(seed)
    mu=x.mean(0);sd=x.std(0)
    sd=np.maximum(sd,.05*sd.max())
    z=((x-mu)/sd).clip(-5,5)
    k=64
    pars=[rng.normal(size=(z.shape[1],k))/z.shape[1]**.5,np.zeros(k),
          rng.normal(size=(k,32))/k**.5,np.zeros(32)]
    m=[np.zeros_like(p) for p in pars];v=[np.zeros_like(p) for p in pars]
    t=0
    for ep in range(28):
        ids=rng.permutation(len(y))
        for start in range(0,len(ids),48):
            t+=1
            row=ids[start:start+48]; target=y[row]
            a=z[row]
            h=np.tanh(a@pars[0]+pars[1])
            r=h@pars[2]+pars[3]
            norm=np.maximum(np.linalg.norm(r,axis=-1,keepdims=True),1e-8)
            e=r/norm
            logits=9*e@ANCHOR.T
            probs=np.exp(logits-logits.max(1,keepdims=True))
            probs/=probs.sum(1,keepdims=True)
            probs[np.arange(len(row)),target]-=1
            de=9*probs@ANCHOR/len(row)
            dr=(de-e*(de*e).sum(1,keepdims=True))/norm
            dh=(dr@pars[2].T)*(1-h*h)
            for j,g in enumerate([a.T@dh,dh.sum(0),h.T@dr,dr.sum(0)]):
                m[j]=.9*m[j]+.1*g
                v[j]=.999*v[j]+.001*g*g
                pars[j]-=.006*(m[j]/(1-.9**t))/(np.sqrt(v[j]/(1-.999**t))+1e-8)
    return [mu,sd,*pars]
def save(model):
    # Ağırlıklar int8, ölçekler, giriş dönüşümü ve bias float32. İki boyut başlıkta.
    mu,sd,w,b,u,c=model
    buf=bytearray(struct.pack('<HH',len(mu),len(b)))
    for t in [mu,sd,b,c]:buf+=t.astype('<f4').tobytes()
    for t in [w,u]:
        scale=np.float32(abs(t).max()/127)
        buf+=struct.pack('<f',scale)
        buf+=np.rint(t/scale).clip(-127,127).astype('i1').tobytes()
    return bytes(buf)
def load(buf):
    d,k=struct.unpack_from('<HH',buf);i=4
    def take(n,tp='<f4'):
        nonlocal i
        a=np.frombuffer(buf,dtype=tp,count=n,offset=i)
        i+=a.nbytes
        return a.astype(float)
    mu,sd,b,c=take(d),take(d),take(k),take(32)
    w=(take(1)*take(d*k,'i1')).reshape(d,k)
    u=(take(1)*take(k*32,'i1')).reshape(k,32)
    assert i==len(buf)
    return [mu,sd,w,b,u,c]
def embed(x,model):
    mu,sd,w,b,u,c=model
    z=((x-mu)/sd).clip(-5,5)
    return unit(np.tanh(z@w+b)@u+c)
def coded(x,b):
    if b==32:return unit(x.astype('<f4').astype(float))
    # Her vektörde aralık sabit. 4 bit 16 B, 2 bit 8 B, 1 bit 4 B.
    steps=2**b-1
    q=np.rint((np.clip(x/.45,-1,1)+1)*.5*steps).astype('u1')
    raw=np.packbits(((q[:,:,None]>>np.arange(b-1,-1,-1))&1).reshape(len(x),-1),axis=1)
    assert raw.nbytes==4*b*len(x)
    restored=np.unpackbits(raw,axis=1).reshape(len(x),32,b)@(1<<np.arange(b-1,-1,-1))
    assert (restored==q).all()
    return unit(restored*2/steps-1)
def classify(q,ref=ANCHOR):
    scores=q@ref.T
    scores=np.round(scores,12)  # Aynı kesirli puanlardaki hesaplama yuvarlamasında ret.
    pred=scores.argmax(1)
    tied=np.sum(scores==scores.max(1,keepdims=True),axis=1)!=1
    pred[tied]=-1
    return pred
def summarize(y,p):
    return dict(n=len(y),correct=int((p==y).sum()),tie=int((p==-1).sum()))
def centers(x,y):
    return unit(np.stack([x[y==k].mean(0) for k in range(10)]))
def one(seed,trainsets,tests):
    models={};meta={};result={};aux={};preds={}
    for chan,(x,y) in trainsets.items():
        s=seed+(100 if chan=='audio' else 0)
        trained=train(x,y,s)
        payload=save(trained)
        a=load(payload)
        models[chan]=a
        meta[chan]=dict(n_train=len(y),parameters=sum(p.size for p in trained[2:]),
                        bytes_int8=len(payload),bytes_float32=4*sum(p.size for p in trained)+4)
        wrong=load(save(train(x,np.random.default_rng(s+900).permutation(y),s)))
        aux[chan]=dict(full=trained,wrong=wrong,ref=centers(coded(embed(x,a),4),y))
    for name,(x,y,speakers) in tests.items():
        ch='image' if name=='image' else 'audio'
        a=models[ch]
        q=embed(x,a)
        rr={}
        for b in [1,2,4,8,32]:
            p=classify(coded(q,b))
            rr[str(b)]=summarize(y,p)
            if b==4:preds[name]=p
        p=preds[name]
        rr['fp32_model']=summarize(y,classify(coded(embed(x,aux[ch]['full']),4)))
        rr['shuffled']=summarize(y,classify(coded(embed(x,aux[ch]['wrong']),4)))
        t,labels=trainsets[ch]
        norm=lambda z:unit(((z-a[0])/a[1]).clip(-5,5))
        rr['simple_centroid']=summarize(y,classify(norm(x),centers(norm(t),labels)))
        other='image' if ch=='audio' else 'audio'
        rr['other_modality']=summarize(y,classify(coded(q,4),aux[other]['ref']))
        if speakers is not None:
            rr['sources']={s:summarize(y[speakers==s],p[speakers==s]) for s in sorted(set(speakers))}
        rr['per_label']=[summarize(y[y==i],p[y==i]) for i in range(10)]
        z=coded(q,4)
        g=np.random.default_rng(seed+33)
        masks=g.random(z.shape).argsort(1)
        for n in [8,16]:
            rr[f'missing_{n}']=summarize(y,classify(z*(masks>=n)))
            rr[f'flip_{n}']=summarize(y,classify(z*np.where(masks>=n,1,-1)))
        result[name]=rr
    out={'seed':seed,'networks':meta,'tests':result}
    if seed==711:
        out['formats']=bicimler.evaluate(lambda X:classify(coded(embed(X,models['image']),4)))
        pair=lambda name:list(zip(tests[name][1].tolist(),preds[name].tolist()))
        out['intent']=baglam.evaluate(pair('image'),pair('new'))
        out['intent_known']=baglam.evaluate(pair('image'),pair('known'))
        # Gerçek sınıfı aynı kalırken olay kimliğinin kaybolması
        y=tests['image'][1];p=preds['image']
        out['capacity']=dict(classes=10, queries=len(p), accepted=int((p>=0).sum()),
             distinct_predicted_codes=int(len(set(p[p>=0]))),
             true_same_label_pairs=int(sum((y==k).sum()*((y==k).sum()-1)//2 for k in range(10))),
             anchor_bytes=40)
        assert out['formats']['raw']['correct']==result['image']['4']['correct']
    return out
def run():
    x,y=load_digits(return_X_y=True)
    au=read(BASE/'fsdd.csv')
    trainsets={'image':(x[:1250],y[:1250]),'audio':au['train'][:2]}
    tests={'image':(x[1250:],y[1250:],None),'known':au['known'],'new':au['new']}
    assert len(x)==1797 and [len(au[k][0]) for k in ('train','known','new')]==[120,80,100]
    assert not set(au['train'][2])&set(au['new'][2])
    return {'primary':711,'words':WORDS,'runs':[one(i,trainsets,tests) for i in range(711,716)]}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True,type=Path)
    dest=p.parse_args().output
    obj=run();dest.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
