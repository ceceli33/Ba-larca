"""Ek kontrol. Öğrenciyi ortak kayıttan yüklemek ve kararları yeniden kurmak için de kullanılır."""
from deney import *
def choose_cut(idx,c,y):
    levels=np.unique(c)
    candidates=np.r_[np.nextafter(levels[0],-np.inf),.5*(levels[1:]+levels[:-1]),levels[-1]]
    yes=c[:,None]>candidates
    bad=yes&(y[:,None]<0)
    wrong=bad[:480].sum(0)
    clean=bad[480:].sum(0)
    right=((idx==y)[:,None]&yes).sum(0)
    good=(wrong<=12)&(clean<=4)
    take=max(np.flatnonzero(good),key=lambda j:(right[j]-wrong[j]-clean[j],-wrong[j]-clean[j],candidates[j]))
    return float(candidates[take])

def rerun(model,X):
    out={'trust':{},'odds':{}}
    for name,i,rev in [('cal',2,False),('main',3,False),('reverse',3,True)]:
        gal,q,lab=old.split(X,i,rev)
        y=np.tile(lab,4)
        u=reads(q)
        ref=model.store(gal)
        idx,c,f=model.predict(u,ref)
        for kind,a in [('trust',c),('odds',f[:,0])]:
            r=out[kind]
            if name=='cal':r['cut']=choose_cut(idx,a,y)
            t=r['cut']
            z=r[name]=table(y,idx,a,t)
            if name=='cal':continue
            take=select(-abs(a[:480]-t))
            v=repeat(q,take)
            h=mean_power(u[take],v)
            j,b,g=model.predict(v,ref)
            k,d,e=model.predict(h,ref)
            if kind=='odds':b=g[:,0];d=e[:,0]
            same=(idx[take]==j)
            start=correctness(y[:480],idx[:480],a[:480],t)
            for key,picks,conf in [('agree',idx[take],np.where(same,(a[take]+b)/2,-np.inf)),
                    ('both',idx[take],np.where(same,np.minimum(a[take],b),-np.inf)),
                    ('pool',k,d),('copy',idx[take],a[take])]:
                ids=idx[:480].copy();p=a[:480].copy()
                ids[take]=picks;p[take]=conf
                valid=correctness(y[:480],ids,p,t)
                s=counts(y[:480],ids,p,t)
                s.update(fixed=int(sum(valid&~start)),spoiled=int(sum(start&~valid)),
                         delta=int(sum(valid)-sum(start)),agree=int(same.sum()) if key!='copy' else 120)
                assert s['delta']==s['fixed']-s['spoiled']
                z[key]=s
            assert z['copy']['delta']==0
    return out

def mix(x,coef,gain):
    prev=np.concatenate([x[:,:,:1],x[:,:,:-1]],axis=-1)
    after=np.concatenate([x[:,:,1:],x[:,:,-1:]],axis=-1)
    other=np.where(np.asarray(coef)>=0,prev,after)
    return np.log((1-abs(coef))*np.exp(x)+abs(coef)*np.exp(other))+gain*np.log(10)/10
def adjacent(x,edges):
    pre=np.concatenate([x[:,:,:1],x[:,:,:-1]],axis=-1)
    post=np.concatenate([x[:,:,1:],x[:,:,-1:]],axis=-1)
    return np.c_[cues(x,edges),(pre-x).ravel(),(post-x).ravel()]
def fit_adj(X,model,aug):
    rng=np.random.default_rng(7901)
    def more(x):
        if not aug:return x.copy()
        return mix(x,rng.uniform(-.40,.40,(len(x),1,1)),rng.uniform(-1,1,(len(x),1,1)))
    train=X[0].reshape(-1,8,8)
    target=np.repeat(code(X[0,:,0],model.edges),7,axis=0).ravel()
    net=Net(adjacent(np.vstack([train,more(train)]),model.edges),np.tile(target,2),SEED,4,24,26,512,.007)
    def assess(u,ref):
        p=net(adjacent(u,model.edges)).reshape(-1,8,8,4)
        logp=np.log(p.clip(1e-8))-np.log(model.prior.astype(float))[:,None,:]
        scores=logp.reshape(len(u),-1)@np.eye(4)[ref].reshape(len(ref),-1).T
        return scores.argmax(1),scores.max(1)
    out={'bytes':sum(p.nbytes for p in [model.edges,model.prior]+net.par),'weights':digest(net.par)}
    for label,i,rev in [('cal',2,False),('main',3,False),('reverse',3,True)]:
        gal,q,lab=old.split(X,i,rev)
        y=np.tile(lab,4)
        u=reads(q)
        ref=model.store(gal)
        assert np.allclose(mix(u,.25,0),perturb(u,True))
        out[label]={}
        for key,coef,gain in [('regular',0,0),('quarter',.25,0),('other',-.15,.8),('gain',0,2)]:
            idx,c=assess(u if key=='regular' else mix(u,coef,gain),ref)
            if label=='cal':
                out['cut']=choose_cut(idx,c,y)
                out[label][key]=table(y,idx,c,out['cut'])
                break
            out[label][key]=table(y,idx,c,out['cut'])
    return out

def export_model(model,cut):
    # Parametrelerle birlikte saklanan eşikler. İkincil ek eşiği açıkça ayır.
    meta=np.array([cut['trust']['cut'],cut['odds']['cut']],dtype='<f8')
    return b''.join(p.astype('<f4').tobytes() for p in model.par)+meta.tobytes()
def load_model(data):
    assert len(data)==3216
    shapes=[(8,1,3),(8,4),(19,),(19,),(19,24),(24,),(24,4),(4,),
            (10,),(10,),(10,8),(8,),(8,2),(2,)]
    pos=0;params=[]
    for shape in shapes:
        n=int(np.prod(shape))
        params.append(np.frombuffer(data,'<f4',count=n,offset=pos).reshape(shape))
        pos+=n*4
    assert pos==3200
    obj=Student.__new__(Student)
    obj.par=params
    obj.edges,obj.prior=params[:2]
    obj.cell=Net.__new__(Net)
    obj.trust=Net.__new__(Net)
    obj.cell.par=params[2:8]
    obj.trust.par=params[8:]
    return obj,np.frombuffer(data,'<f8',count=2,offset=pos)

def student_bytes():
    """Yerel geçici dosya yoksa öğrenci ağını açık ölçülerden bellekte üret."""
    path = HERE/'ogrenci.bin'
    if path.exists():
        raw = path.read_bytes()
    else:
        x = old.data()
        model = Student(x, SEED)
        raw = export_model(model, rerun(model, x))
    expected = json.loads((HERE/'ek.json').read_text())['sha256']
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Öğrenci ağı özeti farklı.')
    return raw


def extra(dest):
    X=old.data()
    out={'seeds':{},'time':{}}
    for seed in range(SEED,SEED+5):
        m=Student(X,seed)
        r=rerun(m,X)
        out['seeds'][seed]=r
        if seed==SEED:
            raw=export_model(m,r)
            obj,thr=load_model(raw)
            assert np.array_equal(thr,[r['trust']['cut'],r['odds']['cut']])
            assert rerun(obj,X)==r
            if dest:dest.write_bytes(raw)
            out.update(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
            for tag in ('repeat','augmented'):
                out['time'][tag]=fit_adj(X,m,tag=='augmented')
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'ek.json')
    p.add_argument('--weights',type=Path)
    args=p.parse_args()
    args.output.write_text(json.dumps(extra(args.weights),indent=2,sort_keys=True)+'\n')
