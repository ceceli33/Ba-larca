"""Bağlarca DK-T01. Aynı olayın arka plan gürültüsünü yenile."""
import sys, copy, json
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'kaynak'/'pilot'/'piksel'
sys.path.insert(0,str(src))
import ani as a
from ani import b, np
sys.path.pop(0)
ref=json.loads((src/'ani.json').read_text(encoding='utf-8'))['counts']

class Independent:
    """Yalnız 14 piksel ve 0,72 ses ek gürültülerini değiştir. Diğer çekilişler aynı kalsın."""
    def __init__(self,gen,extra):
        self.gen=gen
        self.extra=extra
        self.checked=[]
    def __getattr__(self,x):
        return getattr(self.gen,x)
    def normal(self,*args,**kwargs):
        obs=self.gen.normal(*args,**kwargs)
        if len(args)==3 and args[1] in (14,.72):
            self.checked.append(args[1])
            return self.extra.normal(*args,**kwargs)
        return obs

def select(m,q,order,d,cut):
    lookup=q[d][np.arange(a.B)[:,None],order]
    scores=lookup@m[d].transpose(0,2,1)
    returned=scores.argmax(-1)
    right=returned==order
    accepted=scores.max(-1)>cut
    return dict(hits=int((accepted & right).sum()),wrong=int((accepted & ~right).sum()),
                forced_hits=int(right.sum()),reject=int((~accepted).sum()),n=int(order.size))

def run(seed):
    gen0,tr,gen,proj=[np.random.default_rng(q) for q in np.random.SeedSequence(seed).spawn(4)]
    perm=gen0.permutation(4)
    net=b.init(tr)
    b.train(net,tr,*b.pairs(gen0,perm,512),False)
    j=[np.linalg.qr(proj.normal(size=(n,8)))[0] for n in (144,16)]
    dev=a.trial(gen,perm)
    # İlk iki gürültü dizisini değiştir, bütün diğer çekilişleri doğrula.
    start=copy.deepcopy(gen)
    mem,q,new,order=a.trial(gen,perm)
    mod=Independent(start,np.random.default_rng([seed,882]))
    same_event=a.batch(mod,perm,a.B)
    assert mod.checked==[14,.72]
    a.measure(start,same_event)  # ilk ölçümün çekilişlerini tüket
    q2=a.measure(start,same_event)
    assert all((x==y).all() for x,y in zip(a.measure(start,a.batch(start,perm,a.B)), new))
    assert (order==np.stack([start.permutation(a.L) for _ in range(a.B)])).all()
    result={}
    for mode in ['learned','fixed','full']:
        dm,dn,m,orig,fresh,other=[a.rep(t,mode,net,j) for t in [dev[0],dev[2],mem,q,q2,new]]
        result[mode]={}
        for d,key in [(1,'to_visual'),(0,'to_audio')]:
            null=(dn[d]@dm[d].transpose(0,2,1)).max(-1)
            cut=float(np.sort(null.ravel())[-26])
            test_null=(other[d]@m[d].transpose(0,2,1)).max(-1)
            old=select(m,orig,order,d,cut)
            old['false_links']=int((test_null>cut).sum())
            fresh_trial=select(m,fresh,order,d,cut)
            fresh_trial['false_links']=old['false_links']
            result[mode][key]={'old':old,'renewed':fresh_trial,'threshold':cut,
                                'bytes_per_event':sum(v.nbytes for v in m)//order.size}
    return result

if __name__=='__main__':
    rows={str(i):run(i) for i in range(92001,92009)}
    counts={}
    for mode in ref:
        counts[mode]={}
        for key in ref[mode]:
            samples=[row[mode][key] for row in rows.values()]
            counts[mode][key]={arm:{name:sum(s[arm][name] for s in samples) for name in ref[mode][key]} for arm in ['old','renewed']}
            assert counts[mode][key]['old']==ref[mode][key]
            print(mode,key,samples[0]['bytes_per_event'],counts[mode][key])
    Path(sys.argv[1] if len(sys.argv)>1 else 'gurultu_tekrar.json').write_text(json.dumps(dict(counts=counts,per_seed=rows),indent=2)+'\n')
