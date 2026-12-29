"""Saklı eylem ağında ölçüm kusurları ve gözlem bütçesi. Sonradan eklenen kontroller."""
if __name__ == '__main__':
    from gecici import standalone
    standalone('saglamlik.py')
from dinle import *
from ek import mix
def run_checks():
    m,t,p,_,X,_=networks()
    tests=[('normal',0,0),('quarter',.25,0),('other',-.15,.8),('gain',0,2)]
    out={}
    for name,rev in [('main',False),('reverse',True)]:
        gal,q,lab=old.split(X,3,rev)
        raw=pack(m.store(gal).astype('u1'))
        y=np.tile(lab,3)
        data=out[name]={}
        for tag,coef,gain in tests:
            def transform(x):
                return x if tag=='normal' else mix(x,coef,gain)
            u=transform(reads(q)[:480])
            def ask(indices):return transform(repeat(q,indices))
            r=data[tag]={}
            for budget in ([0,15,30,60,120,240,480] if tag=='normal' else [0,120]):
                initial,take,answer=decide(m,t[1],p,raw,u,ask,budget)
                if not budget:base=initial.copy()
                assert np.array_equal(base,initial)
                row=r[str(budget)]=dict(requests=len(take),first_correct=int(sum(initial==y)),
                    right=int(sum((y>=0)&(answer==y))),false=int(sum((y<0)&(answer>=0))),
                    wrong=int(sum((y>=0)&(answer>=0)&(answer!=y))),
                    reject=int(sum((y>=0)&(answer<0))),total=int(sum(answer==y)),
                    fixed=int(sum((initial!=y)&(answer==y))),spoiled=int(sum((initial==y)&(answer!=y))))
                assert row['total']==row['right']+240-row['false']
                if budget==120:
                    # Galeri sırası ve adres eşlemesi değişse de kararlar aynı kalmalı.
                    perm=np.random.default_rng(71219).permutation(80)
                    raw2=pack(unpack(raw)[perm].astype('u1'))
                    a,b,c=decide(m,t[1],p,raw2,u,ask,budget)
                    conv=lambda j:np.where(j<0,-1,perm[j])
                    assert np.array_equal(initial,conv(a)) and np.array_equal(answer,conv(c))
                    assert np.array_equal(take,b)
                    row['order_invariant']=True
                    if tag=='normal':
                        saved=json.loads((D/'eylem.json').read_text())['7121'][name]['learned']
                        assert all(row[k]==saved[k] for k in ('right','false','wrong','reject','total','fixed','spoiled'))
            # Aynı bozulmayı temiz seslere de uygula, ikinci kanal sağlanmaz.
            a,_,_=decide(m,t[1],p,raw,transform(q[:,0]),ask,0)
            r['clean']=dict(right=int(sum((lab>=0)&(a==lab))),false=int(sum((lab<0)&(a>=0))))
    return out
if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--output',type=Path,default=D/'saglamlik.json')
    cmd.parse_args().output.write_text(json.dumps(run_checks(),sort_keys=True,indent=2)+'\n')
