"""Ek kontrol. Temel frekans aramasında yalnız beklenen tepe yerleri ve ölçülmüş spektrum."""
from hazir import *
SCALES=1+np.arange(-30,31)/1000
def narrow(q):
    return np.concatenate((np.repeat(q[:,:1024],2,axis=1),q[:,1024:2048],
                q[:,2048:].reshape(len(q),1024,2).min(2)),axis=1).reshape(len(q),16,256)
def seek(q,memory):
    # Kaydedilmiş 16 yerden 1–4096 spektrum koordinatları.
    raw=np.frombuffer(memory,'u1').reshape(80,16)
    freq=raw.astype(float)+256*np.arange(16)
    freq=np.where(freq<2048,np.floor(freq/2)+1,np.where(freq<3072,freq-1024+1,(freq-3072)*2+2049.5))
    expected=np.rint(freq[:,None,:]*SCALES[None,:,None]).astype(int)-1
    valid=(expected>=0)&(expected<4096)
    bins=np.clip(expected,0,4095)
    result=[]
    for z in np.array_split(q,(len(q)+15)//16):
        # Frekansın yakın çevresindeki ölçüler arasında sırasını bul. Eşitliklere ortalama sıra.
        u=z.reshape(-1,32,128)
        hist=np.zeros((len(u)*32,256),int)
        np.add.at(hist,(np.arange(len(u)*32)[:,None],u.reshape(-1,128)),1)
        rank=1+hist.cumsum(1)-(hist+1)/2
        points=np.log(128/np.maximum(1,rank[np.arange(len(u)*32)[:,None],u.reshape(-1,128)]))
        pts=points.reshape(-1,4096)[:,bins]
        s=np.where(valid,pts,0).sum(-1).max(1)
        s[:,30]+=np.log(len(SCALES))
        result.extend(s.argmax(1).tolist())
    return SCALES[result]
def warp(q,s):
    f=s[:,None]*np.arange(1,4097)[None,:]-1
    j=np.clip(f.round().astype(int),0,4095)
    return narrow(np.take_along_axis(q,j,1))
def test(i,rev,name):
    p.NARROW=False
    if name=='random':
        with np.load(ROOT/'veri'/'hiz.npz') as z:q=z['query'];rates=z['rate']
    elif name=='normal':
        _,q=p.load(i)
        q=q[:,1:4]
    else:
        _,q=p.load(i,True)
        q=q[:,['fresh','stretch','trim'].index(name)]
    nets,trust,cuts=load_weights(True)
    g,_=p.load(i)
    gal,order,y=m.split(i,rev);y=np.tile(y,3)
    raw=g[gal].tobytes()
    u=q[order].transpose(1,0,2,3).reshape(-1,4096)
    scales=seek(u,raw)
    ref=narrow(u)
    corrected=warp(u,scales)
    assert np.array_equal(warp(u,np.ones(len(u))),ref)
    def run(x):
        j,f=p.decision(p.measure(x,raw,nets)['net'])
        conf=trust(f)[:,1]
        return m.base.counts(y,j,conf,cuts['neural']),m.base.correctness(y,j,conf,cuts['neural'])
    a,ok=run(ref);b,new=run(corrected)
    if name!='random':
        expected=json.loads((ROOT/'tepe'/'sonuc.json').read_text())['first' if i==3 else 'hold']['reverse' if rev else 'main']['narrow']
        assert a==(expected['neural']['noise'] if name=='normal' else expected['stress'][name])
    out=dict(original=a,search=b,changed=int(sum(scales!=1)),paired=m.compare(new,ok))
    if name in ['random','stretch']:
        target=np.tile(rates[order],3) if name=='random' else .01
        out['within_0p2pct_old']=int(sum((y>=0)&(np.abs(scales-1/(1+target))<=.002)))
    return out
def run_all():
    out={}
    for name in ['normal','fresh','trim','stretch','random']:
        out[name]={}
        for rev,key in [(False,'main'),(True,'reverse')]:
            d=test(3 if name=='random' else 4,rev,name)
            print(name,key,d,flush=True)
            out[name][key]=d
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--output',type=Path,default=ROOT/'tepe'/'hiz.json')
    a.parse_args().output.write_text(json.dumps(run_all(),indent=2,sort_keys=True)+'\n')
