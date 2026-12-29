"""Dört kayıtlı modeli hiç eğitmeden oku. Karıştırılmış eğitim kontrolü ayrı kurulur."""
from hazir import *
def power(i,rev):
    path=ROOT/'ortak'
    model,(trust,t)=m.restore((path/'ogrenci.bin').read_bytes())
    row=m.compute(model,True,i,['scan'])['scan','reverse' if rev else 'main']
    _,ans,correct=m.classify(row,t,trust)
    if i==3:
        assert ans==json.loads((path/'sonuc.json').read_text())['relative']['results']['scan_trust']['reverse' if rev else 'main']
    model,net,t,w=p.alt.restore((path/'ek.bin').read_bytes())
    inputs=p.alt.loadgroup(i,model,6)
    _,extra,ok=p.alt.evaluate(inputs,i,model,net,w,t,rev)
    g,q=m.read(i);gal,order,y=m.split(i,rev)
    x=m.order_views(q,order)
    rng=np.random.default_rng(812874)
    rg=g[gal]+rng.uniform(-10,10,(80,1,1))*m.DB
    uq=x+rng.uniform(-10,10,(len(x),1,1,1))*m.DB
    raw=m.store(rg,model,True)
    assert raw==m.store(g[gal],model,True)
    _,changed,ok2=p.alt.evaluate((g,p.alt.get_p(uq,model),order),i,model,net,w,t,rev)
    assert changed==extra and np.array_equal(ok,ok2)
    return ans,extra,correct
def full(i,rev,narrow,control,correct):
    nets,trust,cuts=load_weights(narrow)
    nets['shuffle']=control
    parts=p.poses(i,nets,rev)
    answer=p.evaluate(parts,trust,cuts)
    idx,f,_,y,_=parts['net']
    ok=m.base.correctness(y,idx,trust(f)[:,1],cuts['neural'])[160:640]
    answer['paired_to_grid']=m.compare(ok,correct)
    gal,order,labels=m.split(i,rev)
    g,q=p.load(i)
    raw=g[gal].tobytes()
    perm=np.random.default_rng(81077).permutation(80)
    sample=q[order[:17],:4].transpose(1,0,2,3).reshape(-1,16,256)
    score=p.measure(sample,g[gal[perm]].tobytes(),{'net':nets['net']})['net']
    j,fx=p.decision(score)
    u=np.concatenate([np.arange(17)+k*160 for k in range(4)])
    assert np.array_equal(perm[j],idx[u]) and np.allclose(fx,f[u],rtol=0,atol=1.e-8)
    answer['order_check']=len(u)
    if i==4:
        _,stress=p.load(i,True)
        answer['stress']={}
        for j,k in enumerate(['fresh','stretch','trim']):
            obs=stress[order,j].transpose(1,0,2,3).reshape(-1,16,256)
            score=p.measure(obs,raw,{'net':nets['net']})['net']
            ids,vec=p.decision(score)
            conf=trust(vec)[:,1]
            answer['stress'][k]=m.base.counts(np.tile(labels,3),ids,conf,cuts['neural'])
    return answer
def run():
    summary={}
    controls={}
    for narrow in [False,True]:
        p.NARROW=narrow
        controls[narrow]=p.train(8123,True)
    for i,key in [(4,'hold'),(3,'first')]:
        branch=summary[key]={}
        for rev,role in [(False,'main'),(True,'reverse')]:
            baseline,extra,ok=power(i,rev)
            b=branch[role]={'grid':baseline,'extra':extra}
            for mode,tag in [(False,'equal'),(True,'narrow')]:
                b[tag]=full(i,rev,mode,controls[mode],ok)
                print(key,role,tag,b[tag]['neural']['noise'],b[tag]['neural']['clean'],flush=True)
    return summary
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--output',type=Path,default=ROOT/'tepe'/'sonuc.json')
    a.parse_args().output.write_text(json.dumps(run(),indent=2,sort_keys=True)+'\n')
