"""BAG-0010 T02–T04. Tek sorgudan adayların ve güvenin yeniden değerlendirilmesi."""
from pathlib import Path
import os,sys,importlib.util,argparse,json,hashlib
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'onceki'
spec=importlib.util.spec_from_file_location('guven9',OLD/'hiz'/'deney.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
import numpy as np
base=h.m.base
Net=base.Net
OLD9=(OLD/'hiz'/'agirlik.bin').read_bytes()
assert hashlib.sha256(OLD9).hexdigest()==json.loads((OLD/'hiz'/'sonuc.json').read_text())['sha256']
models,joint=h.load(OLD9)
oldnet,oldconf,oldgate=models[0]
basegate=h.oldcut['neural']
names=('ordinary','speed','clean')

def softlogit(p):
    p=np.clip(p,1e-8,1-1e-8)
    return np.log(p)-np.log1p(-p)
def sigmoid(q):
    return 1/(1+np.exp(-np.clip(q,-40,40)))
def logit(net,x):
    mean,sd,w,b,v,c=net.par
    pred=np.tanh(((x-mean)/sd)@w+b)@v+c
    return pred[...,1]-pred[...,0]

def bandscore(u,raw):
    # BAG-0008'in aynı 14 girdisi. Eşitlikli sıra için doğrudan karşılaştırma yerine histogram.
    q=u.astype(float)*.5
    codes=np.frombuffer(raw,'u1').reshape(80,16).astype(int)
    n=len(q)
    hst=hist(u.reshape(-1,256))
    ranks=hst.cumsum(1)+.5-.5*hst
    r=np.arange(n)[:,None,None]
    b=np.arange(16)
    z=q[r,b,codes]
    logrank=np.log(ranks.reshape(n,16,256)[r,b,u[r,b,codes]])
    lo=q.min(2)[:,None];med=np.median(q,axis=2)[:,None]
    fields=[logrank,z-lo,med-z,z,med-lo,lo,b/15,np.exp(-logrank)]
    for gap in [1,3,6]:
        left=q[r,b,(codes-gap).clip(0,255)]
        right=q[r,b,(codes+gap).clip(0,255)]
        fields.extend((np.minimum(left,right)-z,np.maximum(left,right)-z))
    x=np.stack(np.broadcast_arrays(*fields),-1)
    p=h.oldnet['net'](x.reshape(-1,14)).reshape(n,80,16,2)
    values=np.log(p[...,1].clip(1e-7))-np.log(p[...,0].clip(1e-7))
    j,v=h.prev.p.decision(values)
    return j,h.oldtrust(v)[:,1],values

def hist(x):
    offsets=256*np.arange(len(x),dtype=int)[:,None]
    return np.bincount((offsets+x).ravel(),minlength=len(x)*256).reshape(len(x),256)

def peak_profile(u,raw):
    # Aday başına 121 oran. Tüm 16 tepe yerinin kaymış karşılığını tek tek ara.
    # Gürültü tabanı her sorgu ve her bant için kendi içinde ayrı hesaplanır.
    codes=np.frombuffer(raw,'u1').reshape(80,16)
    total=np.zeros((len(u),80,len(h.S)),np.float32)
    halves=[np.zeros_like(total),np.zeros_like(total)]
    start=0
    for b,w in enumerate(h.BANDS):
        x=u[:,start:start+w]
        count=hist(x);r=np.arange(len(u))[:,None]
        rank=(count.cumsum(1)-.5*count+.5)[r,x]
        drop=(x.astype(float)-x.min(1,keepdims=True))*.5
        sharp=(np.median(x,axis=1)-x.min(1))[:,None]*.5
        # Yassı bantta güçlü tepe varsayımının etkisi zayıftır.
        reliability=.16+.75*sigmoid((sharp-14)/3)
        likelihood=.55*w/(rank**1.75)*np.exp(-drop/10)
        p=np.pad(likelihood,((0,0),(2,2)))
        density=.46*likelihood+.22*(p[:,1:-3]+p[:,3:-1])+.05*(p[:,:-4]+p[:,4:])
        support=np.log(1-reliability+reliability*density).astype('f4')
        loc=codes[:,b].astype(float)
        hz=start+1+(loc//2 if w==128 else 2*loc+.5 if w==512 else loc)
        pos=np.rint(hz[:,None]*h.S).astype('i4')-1-start
        valid=(pos>=0)&(pos<w)
        total+=np.take(support,np.clip(pos,0,w-1),axis=1)*valid
        # BAG-0009'daki aynı puanı ikinci arama için de hesapla.
        l0=w/(1.7*rank*rank)
        r0=np.pad(l0,((0,0),(2,2)))
        average=.58*l0+.18*(r0[:,1:-3]+r0[:,3:-1])+.03*(r0[:,:-4]+r0[:,4:])
        z=np.log(.35+.65*average).astype('f4')
        halves[b%2]+=np.take(z,np.clip(pos,0,w-1),axis=1)*valid
        start+=w
    optimum=total.argmax(-1)
    maximum=total.max(-1).astype(float)
    pooled=np.log(np.exp(total-maximum[:,:,None]).mean(-1))+maximum
    extended=maximum,pooled,total[:,:,60].astype(float),np.log1p(abs(optimum-60))
    e,o=[z.astype(float) for z in halves]
    total=e+o
    joint=total.argmax(-1)
    peak=h.get(total,joint)
    atzero=total[:,:,60]
    best_e=e.argmax(-1);best_o=o.argmax(-1)
    a=h.get(e,best_e);b=h.get(o,best_o)
    # Önericinin hiç görmediği frekans grubundaki oy.
    confirm_e=h.get(o,best_e)
    confirm_o=h.get(e,best_o)
    held=confirm_e+confirm_o
    features=[peak,atzero,a+b,np.minimum(a,b),np.maximum(a,b),
              np.minimum(h.get(e,joint),h.get(o,joint)),peak-total.mean(-1),
              np.log1p(abs(joint-60)),np.abs(joint-60)==0,peak-np.maximum(0,atzero),
              held,np.minimum(confirm_e,confirm_o),np.maximum(confirm_e,confirm_o),
              np.log1p(np.abs(best_e-best_o)),held-atzero,
              np.maximum(a+confirm_e,b+confirm_o)]
    return np.stack(features,-1),extended

def evidence(score):
    # Bir adayın kendi skoru ve rakipleriyle karşılaştırması.
    order=np.sort(score,axis=1)
    mean=score.mean(1,keepdims=True)
    sd=score.std(1,keepdims=True).clip(.001)
    return [score,score-order[:,[-1]],score-order[:,[-2]],(score-mean)/sd]

def features(raw,u):
    assert len(raw)==1280 and u.dtype==np.uint8 and u.ndim==2 and u.shape[1]==4096
    a,ca,sa=bandscore(h.prev.narrow(u),raw)
    scale=h.prev.seek(u,raw)
    b,cb,sb=bandscore(h.prev.warp(u,scale),raw)
    x,extended=peak_profile(u,raw)
    item=(x,None,(a,ca),None)
    c,f=h.inspect(item,oldnet)
    cc=oldconf(f)[:,1]
    old9=h.address(x,oldnet)
    fixed=ca>basegate
    chosen=np.where(fixed,a,c)
    confidence=np.where(fixed,ca,cc)
    # Kilit puanı 2 olasılık değildir. Yalnız eski eylemi oluştururken ayrı saklanır.
    results={'previous':(chosen,confidence,fixed|(cc>oldgate)),
             'previous_joint':(np.where(ca>joint[0],a,c),np.where(ca>joint[0],ca,cc),
                               (ca>joint[0])|(cc>joint[1])),
             'coarse':(b,cb,cb>basegate)}
    maxp,pool,zero,dist=extended
    fields=[]
    for s in (sa,sb):
        top=np.sort(s,axis=2)
        fields.extend(evidence(s.sum(2)))
        fields.extend([top[:,:,-1],top[:,:,-4:].sum(2),top[:,:,:4].sum(2),
                       (s>0).sum(2),np.median(s,axis=2)])
    for v in (x[:,:,0],old9,x[:,:,10],maxp,pool):
        fields.extend(evidence(v))
    fields.extend([x[:,:,1],x[:,:,3],x[:,:,5],x[:,:,7],x[:,:,11],x[:,:,13],zero,dist])
    # Her kaynağın güveni ve aynı adrese oy verip vermediği.
    for idx,conf in [(a,ca),(b,cb),(c,cc)]:
        same=idx[:,None]==np.arange(80)
        fields.extend([same,same*conf[:,None]])
    cx=np.stack(fields,-1)
    context=np.column_stack([ca,cb,cc,a==b,a==c,b==c,np.log1p(np.abs(scale-1)*1000),
                             scale==1,maxp.max(1),pool.max(1)])
    return dict(results=results,cx=cx,context=context,fixed=fixed)

def process(raw,u):
    # Her satır bağımsız. Geçici belleği sınırlamak için en çok 96 satırlık parçalar.
    blocks=[features(raw,z) for z in np.array_split(u,(len(u)+95)//96)]
    out={k:np.concatenate([r[k] for r in blocks]) for k in ('cx','context','fixed')}
    out['results']={k:tuple(np.concatenate(seq) for seq in zip(*(r['results'][k] for r in blocks)))
                    for k in blocks[0]['results']}
    return out

def build(g,q,i,reverse):
    gal,order,y=h.m.split(i,reverse)
    assert g.shape==(160,16) and g.dtype==np.uint8 and q.shape[0]==160 and q.shape[2:]==(16,256)
    u=q[order].transpose(1,0,2,3).reshape(-1,4096)
    z=process(g[gal].tobytes(),u)
    z['y']=np.tile(y,q.shape[1])
    return z

def read(i,rev):
    assert i in (0,1,2,3,4,5)
    with np.load((OLD if i==5 else OLD/'onceki')/'veri'/f'tepe{i}.npz',allow_pickle=False) as data:
        g=data['narrow'];q=data['query'][:,:4]
    with np.load(OLD/'veri'/f'hiz{i}.npz',allow_pickle=False) as z:r=z['query']
    row=build(g,np.concatenate([q[:,1:],r,q[:,:1]],1),i,rev)
    return row

def fit_addr(data):
    parts=[];targets=[]
    for row in data:
        x,y=row['cx'],row['y']
        pos=np.flatnonzero(y>=0)
        parts.append(x[pos,y[pos]]);targets.extend([1]*len(pos))
        # Bir aday birkaç güçlü kuralla öne çıkıyorsa eğitimde onu bir kez say.
        hard=np.zeros(x.shape[:2],bool)
        for k in (0,9,18,22,30,34):
            s=x[:,:,k].copy();s[pos,y[pos]]=-np.inf
            ix=np.argsort(-s,axis=1)[:,:2]
            hard[np.arange(len(x))[:,None],ix]=True
        hard[pos,y[pos]]=False
        parts.append(x[hard]);targets.extend([0]*int(hard.sum()))
    return Net(np.vstack(parts),np.array(targets),10002,2,16,24,192,.0035)

def ask(row,net):
    x=row['cx']
    s=logit(net,x)
    rank=np.sort(s,axis=1)
    original=row['results']['previous'][0]
    chosen=np.argmax(s,axis=1)
    keys=[original,chosen]
    r=np.arange(len(x))
    def evidence_for(idx):
        z=s[r,idx]
        return np.column_stack([x[r,idx],row['context'],z,z-rank[:,-1],z-rank[:,-2],z-rank[:,-5],
                                z-s.mean(1),idx==original,idx==chosen])
    return [(k,evidence_for(k)) for k in keys]

def fit_trust(data,net):
    pairs=[ask(row,net) for row in data]
    result=[]
    for j in range(2):
        x=np.vstack([r[j][1] for r in pairs])
        y=np.concatenate([r[j][0]==item['y'] for r,item in zip(pairs,data)]).astype(int)
        result.append(Net(x,y,10003,2,12,27,96,.003))
    return result

def predict(row,nets):
    for (idx,x),key,net in zip(ask(row,nets[0]),('same_candidate','learned'),nets[1:]):
        row['results'][key]=(idx,net(x)[:,1],None)

def calibrate(rows,k):
    p=np.concatenate([z['results'][k][1] for z in rows])
    y=np.concatenate([z['results'][k][0]==z['y'] for z in rows])
    x=np.column_stack([softlogit(p),np.ones(len(p))])
    pars=np.array([1.,0.])
    for _ in range(12):
        est=sigmoid(x@pars)
        hess=x.T@(x*(est*(1-est))[:,None])+np.eye(2)*1.e-5
        step=np.linalg.solve(hess,x.T@(est-y))
        pars-=step
        pars[0]=np.clip(pars[0],.1,5.)
    return pars

def choose(rows,k):
    levels=np.unique(np.r_[0.,1.,np.concatenate([r['results'][k][1] for r in rows])])
    t=np.r_[0.,.5*(levels[:-1]+levels[1:]),1.]
    good=np.ones(len(t),bool)
    total=np.zeros(len(t),int);errors=np.zeros(len(t),int)
    for row in rows:
        idx,p,_=row['results'][k]
        y=row['y']
        accept=p[:,None]>t
        bad=accept&(y[:,None]<0)
        good&=(bad[:480].sum(0)<=12)&(bad[480:960].sum(0)<=12)&(bad[960:].sum(0)<=4)
        errors+=bad.sum(0)
        total+=(np.where(accept,idx[:,None],-1)==y[:,None]).sum(0)
    j=max(np.flatnonzero(good),key=lambda q:(total[q],-errors[q],t[q]))
    return float(t[j])

def classical(row):
    idx,p,yes=row['results']['previous']
    y=row['y']
    unlocked=(idx==y)&~row['fixed']
    t=[]
    for sl in [slice(480),slice(480,960)]:
        need=192-int(((idx==y)&row['fixed'])[sl].sum())
        if need<=0:continue
        pool=np.sort(p[sl][unlocked[sl]])
        if len(pool)<need:return 0.
        t.append(np.nextafter(pool[-need],-np.inf))
    return min([oldgate]+t)

def adjust(p,v):
    return sigmoid(softlogit(p)*v[0]+v[1])

def tune(rows,nets):
    for r in rows:predict(r,nets)
    out=[classical(rows[0]),choose(rows,'coarse')]
    for name in ('same_candidate','learned'):
        a=calibrate(rows,name)
        out.extend([*a,choose(rows,name)])
    return np.array(out,dtype='<f8')

def score(row,nets,t):
    predict(row,nets)
    idx,p,_=row['results']['previous']
    row['results']['loose']=idx,p,row['fixed']|(p>t[0])
    j,c,_=row['results']['coarse']
    row['results']['coarse_tuned']=j,c,c>t[1]
    for k,i in [('same_candidate',2),('learned',5)]:
        idx,p,_=row['results'][k]
        conf=adjust(p,t[i:i+2])
        cut=float(adjust(t[i+2],t[i:i+2]))
        assert np.array_equal(conf>cut,p>t[i+2])
        row['results'][k]=idx,conf,conf>cut
        row['results'][k+'_raw']=idx,p,conf>cut

def serial(nets,t):
    sizes=np.array([len(net.par[0]) for net in nets],dtype='<u4')
    return sizes.tobytes()+b''.join(z.astype('<f4').tobytes() for net in nets for z in net.par)+t.tobytes()

def restore(blob):
    sizes=np.frombuffer(blob,'<u4',3).tolist()
    nets=[];offset=12
    for size,width in zip(sizes,(16,12,12)):
        net=Net.__new__(Net);net.par=[]
        for shape in [(size,),(size,),(size,width),(width,),(width,2),(2,)]:
            n=int(np.prod(shape))
            net.par.append(np.frombuffer(blob,'<f4',n,offset).reshape(shape))
            offset+=n*4
        nets.append(net)
    assert offset+64==len(blob)
    return nets,np.frombuffer(blob,'<f8',8,offset)

def deploy(raw,u,blob):
    nets,t=restore(blob)
    row=process(raw,u)
    j,x=ask(row,nets[0])[1]
    p=nets[2](x)[:,1]
    return j,adjust(p,t[5:7]),float(adjust(t[7],t[5:7]))

def count(row,k,sl=slice(None)):
    idx,p,yes=(x[sl] for x in row['results'][k])
    y=row['y'][sl]
    z=base.counts(y,idx,yes.astype(float),.5)
    z['lost_first']=z['first']-z['right']
    z['brier']=round(float(np.mean((p-(idx==y))**2)),7)
    return z

def summary(row,sl=slice(None),by=True):
    z={k:count(row,k,sl) for k in row['results']}
    y=row['y'][sl]
    def correct(k):
        idx,p,yes=row['results'][k]
        return np.where(yes[sl],idx[sl],-1)==y
    good=correct('learned')
    z['paired']={k:h.m.compare(good,correct(k)) for k in ('previous','coarse','same_candidate')}
    if by:
        start=sl.start or 0
        z['by_kind']={name:{k:count(row,k,slice(start+i*160,start+(i+1)*160)) for k in ('previous','learned','coarse')}
                      for i,name in enumerate(('ends','middle','white'))}
    return z

def test(g,q,i,reverse,blob):
    nets,t=restore(blob)
    z=build(g,q,i,reverse);score(z,nets,t)
    return summary(z)

def full_report(row,nets,t):
    score(row,nets,t)
    return {k:summary(row,sl,k!='clean') for k,sl in zip(names,(slice(0,480),slice(480,960),slice(960,None)))}

def run():
    def both(i):return [read(i,v) for v in (False,True)]
    net=fit_addr(both(0))
    nets=[net,*fit_trust(both(1),net)]
    cal=both(2)
    t=tune(cal,nets)
    blob=serial(nets,t)
    nets,t=restore(blob)
    report=dict(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest(),thresholds=t.tolist(),
                cut=float(adjust(t[7],t[5:7])))
    for i in range(2,6):
        group=cal if i==2 else both(i)
        r=report[str(i)]={k:full_report(z,nets,t) for k,z in zip(('main','reverse'),group)}
        print(i,report['cut'],[(a,b,r[a][b]['learned']) for a in r for b in names],flush=True)
    return report,blob
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--weights',type=Path,default=HERE/'agirlik.bin')
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    args=p.parse_args()
    r,b=run()
    args.weights.write_bytes(b)
    args.output.write_text(json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+'\n')
