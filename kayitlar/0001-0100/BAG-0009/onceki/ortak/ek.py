"""Gürültü tabanı ve ölçüme özgü güç ölçeği. BAG-0008 ek deneyi."""
import importlib.util
from pathlib import Path
S=importlib.util.spec_from_file_location('bag8',Path(__file__).with_name('deney.py'))
m=importlib.util.module_from_spec(S)
S.loader.exec_module(m)
import numpy as np,json,argparse,hashlib
base=m.base
Net=base.Net
HERE=m.HERE
def inputs(x,edges):
    x=m.normalize(x)
    # Eşit yayılmış veya dar bantlı parazitte alt düzey her frekansta farklıdır.
    v=np.sort(x,axis=-1)
    low=v[...,:2].mean(-1,keepdims=True)
    peak=v[...,7:]
    sd=x.std(-1,keepdims=True)
    a=np.exp(x);b=np.exp(low)
    signal=np.maximum(a-b,1e-9)
    amount=signal.mean((1,2),keepdims=True).clip(.025,1)
    scale=-np.log(amount)
    corrected=np.log((signal/amount).clip(.0001))
    flat=x+scale
    # En az iki düşük değer. Yerel belirsizliğin göstergesi.
    f=[x,low,peak,sd,x-low,x-peak,scale,corrected,flat,
       low+scale,np.exp(np.minimum(low-x,0)),np.log(a.mean(2,keepdims=True)),
       np.log(signal.mean(2,keepdims=True).clip(1e-6)/amount),
       np.log(a.mean(1,keepdims=True)),(x-low).mean(1,keepdims=True),
       (v[:,:,2:3]-v[:,:,:1]),np.broadcast_to(np.arange(8)[None,:,None],low.shape)]
    for t in edges.transpose(2,0,1):
        u=x-np.logaddexp(t-scale,low)
        f.extend((u,np.clip(u,-.35,.35),np.tanh(4*u),np.tanh(corrected-t),np.tanh(2*(flat-t))))
    return np.stack(np.broadcast_arrays(*f),axis=-1).reshape(len(x)*64,-1)
def train(kind,seed=8111):
    g,q=m.get_pairs()
    z=m.normalize(g)
    if kind=='quant':e=np.quantile(z,[.45,.72,.9],axis=(0,2)).T[:,None,:]
    elif kind=='shared':e=np.broadcast_to([-3,-1.15,.55],(8,1,3)).copy()
    elif kind=='wide':e=np.broadcast_to([-5.,-2.,0.],(8,1,3)).copy()
    elif kind=='hybrid':e=.5*(np.quantile(z,[.4,.7,.9],axis=(0,2)).T[:,None,:]+np.array([-3,-1.15,.55]))
    e=e.astype('<f4')
    code=base.code(z,e)
    prior=(np.eye(4)[code].sum((0,2))+2)/(len(z)*8+8)
    x=inputs(q.reshape(-1,8,8),e)
    labels=np.repeat(code,4,axis=0).ravel()
    return e,prior.astype('<f4'),Net(x,labels,seed,4,32,36,512,.005)
def get_p(q,model):
    e,prior,net=model
    out=[]
    v=q.reshape(-1,8,8)
    for z in np.array_split(v,(len(v)+511)//512):
        out.append(net(inputs(z,e)).reshape(-1,8,8,4))
    return np.vstack(out).reshape(*q.shape[:2],8,8,4)
def choose(netconf,f):
    return netconf(f)[:,1]
def best(p,prior,raw,weight):
    n,s=p.shape[:2]
    ref=base.unpack(raw)
    pc=np.log(p.clip(1e-8))
    a=pc-weight*np.log(prior.astype(float))[:,None,:]
    allscores=(a.reshape(n*s,-1)@np.eye(4)[ref].reshape(len(ref),-1).T).reshape(n,s,-1)
    j,rk=base.ranking(allscores.max(1))
    rows=np.arange(n)
    loc=allscores[rows,:,j].argmax(1)
    probs=p[rows,loc];ll=pc[rows,loc]
    cost=np.take_along_axis(ll,ref[j,...,None],axis=-1)[...,0]
    excess=ll.max(-1)-cost
    expected=(ll*probs).sum(-1)
    spread=(probs*np.square(ll-expected[...,None])).sum(-1)
    sd=np.sqrt(spread.sum((1,2))).clip(.2)
    gap=rk[:,0]-rk[:,1]
    entropy=-expected.sum((1,2))
    logsum=cost.sum((1,2))
    mismatch=(cost-expected).sum(-1)
    # İkinci adres başka bir galeri kaydı olmalı. Zaman rakibi ayrı sayılmaz.
    feat=np.c_[logsum,(logsum+entropy)/sd,sd,entropy,logsum+entropy,
            np.log1p(gap),gap/(sd+1),np.log1p(rk[:,0]-rk[:,4]),
            np.median(mismatch,axis=1),np.abs(mismatch).sum(1),
            mismatch.min(1),np.sort(cost.reshape(n,64),axis=1)[:,:4].sum(1),
            np.log1p(excess.sum((1,2))),np.log1p(excess.max((1,2))),
            (excess>.5).sum((1,2)),(excess>2).sum((1,2)),
            (cost< -3).sum((1,2)),np.minimum(cost,-1).sum((1,2)),
            (rk[:,0]-rk[:,20])/(1+sd)]
    return j,feat,loc
def loadgroup(i,model,n=4):
    g,q=m.read(i)
    _,order,_=m.split(i)
    u=m.order_views(q,order,n)
    return g,get_p(u,model),order
def trust(past,model,weight,seed):
    g,p,order=past
    r=np.random.default_rng(81092)
    labels=[];xs=[]
    for j in range(6):
        gal=np.concatenate([r.permutation(np.arange(i,i+8))[:4] for i in range(0,160,8)])
        r.shuffle(gal)
        y=np.full(160,-1);y[gal]=np.arange(80)
        raw=m.store(g[gal],model,True)
        ids,feat,loc=best(p,model[1],raw,weight)
        xs.append(feat)
        labels.append((ids==np.tile(y[order],4)).astype(int))
    return Net(np.vstack(xs),np.concatenate(labels),seed+42,2,12,23,128,.004)
def evaluate(part,i,model,net,weight,cut=None,rev=False):
    g,p,order=part
    gal,other,y=m.split(i,rev)
    assert np.array_equal(order,other)
    raw=m.store(g[gal],model,True)
    assert len(set(np.frombuffer(raw,'V16').tolist()))==80
    ids,feat,loc=best(p,model[1],raw,weight)
    return m.classify((ids,feat,loc,np.tile(y,len(ids)//160),order),cut,net)
def bundle(model,net,cut,weight):
    e,prior,cell=model
    data=[e,prior,*cell.par,*net.par]
    return b''.join(p.astype('<f4').tobytes() for p in data)+np.array([cut,weight],'<f8').tobytes()
def restore(blob):
    shapes=[(8,1,3),(8,4),(32,),(32,),(32,32),(32,),(32,4),(4,),(19,),(19,),(19,12),(12,),(12,2),(2,)]
    a=[];off=0
    for shape in shapes:
        n=int(np.prod(shape))
        a.append(np.frombuffer(blob,'<f4',n,off).reshape(shape));off+=4*n
    assert off+16==len(blob)
    cell=Net.__new__(Net);cell.par=a[2:8]
    net=Net.__new__(Net);net.par=a[8:]
    cut,w=np.frombuffer(blob,'<f8',2,off)
    return (a[0],a[1],cell),net,float(cut),float(w)
def develop(path):
    out={}
    for kind in ['quant','shared','wide','hybrid']:
        model=train(kind)
        past=loadgroup(1,model)
        cal=loadgroup(2,model)
        for w in [0.,.5,1.]:
            tag=kind+'_'+str(w)
            net=trust(past,model,w,8111)
            cut,s,_=evaluate(cal,2,model,net,w)
            assert s['noise']['false']<=12 and s['clean']['false']<=4
            out[tag]=dict(cut=cut,noise=s['noise'],clean=s['clean'],weight=w)
            print(tag,s['noise'],s['clean']['total'],flush=True)
    score=lambda name:(out[name]['noise']['total']+out[name]['clean']['total'],-out[name]['noise']['false'])
    tag=max(out,key=score)
    print('Seçim',tag,flush=True)
    weight=out[tag]['weight']
    model=train(tag.split('_')[0]);net=trust(loadgroup(1,model),model,weight,8111)
    blob=bundle(model,net,out[tag]['cut'],weight)
    model,net,cut,weight=restore(blob)
    _,check,_=evaluate(loadgroup(2,model),2,model,net,weight,cut)
    assert check['noise']==out[tag]['noise'] and check['clean']==out[tag]['clean']
    path.write_bytes(blob)
    return dict(calibration=out,selected=tag,bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--weights',type=Path,required=True)
    p.add_argument('--output',type=Path,default=HERE/'ayar.json')
    a=p.parse_args()
    a.output.write_text(json.dumps(develop(a.weights),indent=2,sort_keys=True)+'\n')
