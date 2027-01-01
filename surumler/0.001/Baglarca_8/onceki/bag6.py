"""Bağlarca 6. Inference reads one packed network. No training or event store."""
import numpy as np

def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-7)

def features(x,f,b,s):
    phase=(unit(x.astype('f')) @ f)*np.float32(s)+b
    return np.cos(phase)*np.float32(np.sqrt(2/f.shape[1]))

def unpack(p):
    def plane(name,n):
        return (np.unpackbits(p[name]).reshape(n,-1).astype('f')*2-1)
    return (plane('p',28),p['a'].astype('f'),p['w'].astype('f')*p['u'],
            plane('q',64),p['b'].astype('f'),p['d'].astype('f')*p['v'])

def load(path):
    with np.load(path,allow_pickle=False) as f:
        return unpack(dict(f))

def encode(net,c,x):
    f,b,w,_,_,_=net
    if c not in range(5) or x.ndim!=2 or x.shape[1]!=28 or x.dtype!=np.int8:
        raise ValueError("Kanal 0..4 ve int8[N,28] bekleniyor")
    return features(x,f,b,1.85) @ w[c]

def decode(net,raw):
    _,_,_,f,b,w=net
    z=np.where(raw>=0,np.float32(1),np.float32(-1))
    y=features(z,f,b,2.85) @ w
    return np.clip(np.rint(y),-128,127).astype('i1').reshape(-1,5,28)

def recall(net,c,x):
    y=decode(net,encode(net,c,x))
    similarity=(unit(x.astype('f'))*unit(y[:,c].astype('f'))).sum(1)
    return y,similarity

if __name__=='__main__':
    import json,sys
    from pathlib import Path
    model=load(Path(__file__).with_name('bag6.npz'))
    for line in sys.stdin:
        query=json.loads(line)
        a=np.asarray(query['ipucu'])
        if a.shape!=(28,) or a.dtype.kind not in 'iu' or a.min() < -128 or a.max()>127:
            raise ValueError('28 işaretli bayt gerekir')
        y,s=recall(model,query['kanal'],a.astype('i1')[None])
        print(json.dumps(dict(tahmin=y[0].tolist(),uyum=float(s[0]),kabul=bool(s[0]>=.80))))
