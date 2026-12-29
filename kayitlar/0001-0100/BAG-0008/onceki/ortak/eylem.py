"""Ek deney. Hatırla, yeni say veya bir kez daha dinle."""
from ek import load_model
from deney import *
def primary(model,ref,u,network):
    best,feat=model.inspect(u,ref)
    p=network(feat)
    # 0 = doğru adres ilk, 1 = yeni, 2 = yanlış adres ilk. Son bit ek gözlemin başarısı.
    p=p.reshape(-1,3,2)
    rewards=np.c_[p[:,0].sum(1),p[:,1].sum(1),p[:,:,1].sum(1)]
    return best,rewards
def final(model,ref,u,threshold):
    j,features=model.inspect(u,ref)
    return np.where(features[:,0]>threshold,j,-1)
def fit_actions(X,m,t,seed,scramble=False):
    inputs=[];targets=[]
    rng=np.random.default_rng(7111)
    x=X[1]
    # Aynı 160 kaydın 12 farklı arşivi. Her kişi ve rakam için dört söyleyiş seç.
    for _ in range(12):
        gal=np.concatenate([rng.choice(np.arange(i,i+8),4,replace=False) for i in range(0,160,8)])
        rng.shuffle(gal)
        ref=m.store(x[gal,0])
        y=np.full(160,-1,dtype=int);y[gal]=np.arange(80)
        y=np.tile(y,3)
        a=reads(x)[:480];b=repeat(x,np.arange(480))
        merged=final(m,ref,mean_power(a,b),t)
        for u in (a,b):
            j,f=m.inspect(u,ref)
            kind=np.where(y<0,1,np.where(j==y,0,2))
            inputs.append(f);targets.append(2*kind+(merged==y))
    y=np.concatenate(targets)
    if scramble:y=rng.permutation(y)
    return Net(np.vstack(inputs),y,seed,6,12,24,128,.005)
def summarize(y,pred,first):
    correct=pred==y
    fixed=np.sum(correct&~(first==y))
    spoiled=np.sum(~correct&(first==y))
    return dict(right=int(sum(correct&(y>=0))),false=int(sum((pred>=0)&(y<0))),
       wrong=int(sum(~correct&(pred>=0)&(y>=0))),reject=int(sum((pred<0)&(y>=0))),
       total=int(sum(correct)),fixed=int(fixed),spoiled=int(spoiled),delta=int(fixed-spoiled))
def test(X,m,t,net,reverse=False):
    gal,q,lab=old.split(X,3,reverse)
    y=np.tile(lab,3)
    ref=m.store(gal)
    u=reads(q)
    best,p=primary(m,ref,u,net)
    direct=np.where(p[:,0]>p[:,1],best,-1)
    out={'clean':summarize(lab,direct[480:],direct[480:])}
    u=u[:480];p=p[:480];direct=direct[:480]
    benefit=p[:,2]-p[:,:2].max(1)
    selected=select(benefit,min(120,int(sum(benefit>0))))
    assert (benefit[selected]>0).all() and len(selected)<=120
    plans={'none':np.array([],int),'learned':selected,'copy':selected,
           'uncertain':select(-abs(p[:,0]-p[:,1]),len(selected)),
           'near_cut':select(-abs(m.inspect(u,ref)[1][:,0]-t),len(selected)),
           'all':np.arange(480)}
    for key,take in plans.items():
        pred=direct.copy()
        if len(take):
            other=u[take] if key=='copy' else repeat(q,take)
            # Kopya kontrolünde de son karar kuralı devreye girer.
            pred[take]=final(m,ref,mean_power(u[take],other),t)
        s=summarize(y,pred,direct)
        s.update(requests=len(take),fresh=0 if key=='copy' else len(take),
                 by_kind=[int(sum(take//160==k)) for k in range(3)])
        out[key]=s
    out['random']=out['none']['total']+len(selected)*out['all']['delta']/480
    out['upper']=out['none']['total']+min(len(selected),out['all']['fixed'])
    out['selected']=sorted(selected.tolist())
    out['first_actions']={'recall':int(sum(direct>=0)),'reject':int(sum(direct<0))}
    return out
def run_actions():
    X=old.data()
    model,thresholds=load_model((HERE/'ogrenci.bin').read_bytes())
    t=thresholds[1]
    results={}
    for seed in [7121,7122,7123,7124,7125,'shuffled']:
        net=fit_actions(X,model,t,7121 if seed=='shuffled' else seed,seed=='shuffled')
        out={tag:test(X,model,t,net,rev) for tag,rev in [('main',False),('reverse',True)]}
        out['bytes']=sum(p.nbytes for p in net.par)
        out['sha256']=digest(net.par)
        results[str(seed)]=out
    return results
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--output',type=Path,default=HERE/'eylem.json')
    a.parse_args().output.write_text(json.dumps(run_actions(),indent=2,sort_keys=True)+'\n')
