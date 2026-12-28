"""DK-T03 • Her duyuda 8 yer. Genel öğrenilen örüntü ile sabit ayrıntı izdüşümü arasında bölüşüm."""
from pathlib import Path
import sys, json, copy
sys.path.insert(0,str(Path(__file__).resolve().parent/'kaynak'/'pilot'/'piksel'))
import ani as a
from ani import b, np
from bellek import quant, dequant
class Fresh:
    def __init__(self,g,r):self.g=g;self.r=r
    def __getattr__(self,n):return getattr(self.g,n)
    def normal(self,*args,**kw):
        q=self.g.normal(*args,**kw)
        if len(args)==3 and args[1] in (14,.72):return self.r.normal(*args,**kw)
        return q
def prep(seed):
    r,tr,g,proj=[np.random.default_rng(q) for q in np.random.SeedSequence(seed).spawn(4)]
    perm=r.permutation(4); net=b.init(tr)
    b.train(net,tr,*b.pairs(r,perm,512),False)
    j=[np.linalg.qr(proj.normal(size=(n,8)))[0] for n in (144,16)]
    dev=a.trial(g,perm)
    cp=copy.deepcopy(g)
    m,q,new,order=a.trial(g,perm)
    raw=a.batch(Fresh(cp,np.random.default_rng([seed,882])),perm,a.B)
    a.measure(cp,raw);q2=a.measure(cp,raw)
    reps=[]
    for data in (dev[0],dev[2],m,q,q2,new):
        reps.append([a.rep(data,mode,net,j) for mode in ('learned','fixed')])
    return reps,order
def rep(both,d,n,bits):
    neural,fixed=both
    # Konumlar önceden sabit: ilk n nöron ve ilk 8-n izdüşümü. İki alt vektör önce birim normlu.
    v=np.concatenate([neural[d][...,:n],fixed[d][...,:8-n]],axis=-1)
    v=b.unit(v)
    if bits==64:return v
    codes=quant(v,bits)
    packed=((codes[...,::2]<<4)|codes[...,1::2])
    assert packed.nbytes==a.B*a.L*4
    x=np.empty_like(codes);x[...,::2]=packed>>4;x[...,1::2]=packed&15
    assert (x==codes).all()
    return b.unit(dequant(x,4))
def one(seed):
    data,order=prep(seed);rows={}
    for n in [0,2,4,6,8]:
        for bits in [4,64]:
            for d in (0,1):
                dm,dn,m,q,q2,new=[rep(pair,d,n,bits) for pair in data]
                cut=float(np.sort((dn@dm.transpose(0,2,1)).max(-1).ravel())[-26])
                result=dict(n=int(order.size),fp=int(((new@m.transpose(0,2,1)).max(-1)>cut).sum()))
                for k,z in [('replay',q),('fresh',q2)]:
                    scores=z[np.arange(a.B)[:,None],order]@m.transpose(0,2,1)
                    p=scores.max(-1); match=(scores.argmax(-1)==order)
                    ties=(scores==p[...,None]).sum(-1)>1
                    ok=(p>cut)&~ties
                    result[k]=int((ok&match).sum());result[k+'_ties']=int(ties.sum())
                rows['%s_n%d_b%d'%(['image','audio'][d],n,bits)]=result
    return rows
if __name__=='__main__':
    rows={str(i):one(i) for i in range(92001,92009)}
    total={key:{met:sum(r[key][met] for r in rows.values()) for met in first} for key,first in list(rows.values())[0].items()}
    print(total)
    Path(sys.argv[1]).write_text(json.dumps(dict(rows=rows,total=total),indent=2))
