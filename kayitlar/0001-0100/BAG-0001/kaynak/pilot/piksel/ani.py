"""Keşif. Daha önce tek kez kaydedilen olayı başka örneklerden ayır."""
import pilot as b
from pilot import np
from pathlib import Path
import json

L, B=16,32
def batch(r,perm,num):
    # Her defterde aynı türden dört olay yer alır. Satır konumunu karıştır.
    ids=np.stack([r.permutation(np.repeat(np.arange(4),4)) for _ in range(num)]).ravel()
    return b.pixels(r,ids,True),b.pcm(r,perm[ids],True)

def measure(r,raw):
    # Aynı sayısal kayda ayrı bir sensör gürültüsü ekle.
    p,s=raw
    P=np.rint(p+r.normal(0,8,p.shape)).clip(0,255).astype(np.uint8)
    S=np.rint(s+r.normal(0,1100,s.shape)).clip(-32768,32767).astype('<i2')
    return b.preprocess(P,S)

def rep(data,kind,net,j):
    x,y=data
    if kind=='learned':
        u,w=b.features(net,x,y)
    elif kind=='fixed':
        u,w=x@j[0],y@j[1]
    elif kind=='full':
        u,w=x,y
    else:
        raise ValueError(kind)
    return tuple(b.unit(t).reshape(-1,L,t.shape[-1]) for t in (u,w))

def retrieve(mem,q,direction):
    # Her satırda bir anahtar ve karşı duyunun değeri var.
    key,value=mem[direction],mem[1-direction]
    sim=q@key.transpose(0,2,1)
    idx=sim.argmax(axis=-1)
    returned=value[np.arange(len(q))[:,None],idx]
    return returned,sim.max(axis=-1)

def trial(r,perm):
    raw=batch(r,perm,B)
    mem=measure(r,raw)
    replay=measure(r,raw)
    new=measure(r,batch(r,perm,B))
    order=np.stack([r.permutation(L) for _ in range(B)])
    return mem,replay,new,order

def one(seed):
    r,tr,gen,proj=[np.random.default_rng(q) for q in np.random.SeedSequence(seed).spawn(4)]
    perm=r.permutation(4)
    net=b.init(tr)
    b.train(net,tr,*b.pairs(r,perm,512),False)
    j=[np.linalg.qr(proj.normal(size=(n,8)))[0] for n in (144,16)]
    dev=trial(gen,perm)
    test=trial(gen,perm)
    row={'seed':seed}
    for mode in ['learned','fixed','full']:
        row[mode]={}
        for d,name in [(1,'to_visual'),(0,'to_audio')]:
            dm=rep(dev[0],mode,net,j)
            dn=rep(dev[2],mode,net,j)
            # Yalnızca daha önce kaydedilmemiş geliştirme örnekleri.
            _,null=retrieve(dm,dn[d],d)
            cut=float(np.sort(null.ravel())[-26])
            m=rep(test[0],mode,net,j)
            q=rep(test[1],mode,net,j)
            new=rep(test[2],mode,net,j)
            order=test[3]
            # Testte sunum sırası yazma sırasından bağımsız.
            lookup=q[d][np.arange(B)[:,None],order]
            answer,score=retrieve(m,lookup,d)
            golden=m[1-d][np.arange(B)[:,None],order]
            good=(answer==golden).all(axis=-1)
            _,negative=retrieve(m,new[d],d)
            row[mode][name]=dict(threshold=cut,forced_hits=int(good.sum()),
                hits=int(np.sum(good & (score>cut))),wrong=int(np.sum(~good & (score>cut))),
                reject=int((score<=cut).sum()),false_links=int((negative>cut).sum()),n=B*L)
    return row
if __name__=='__main__':
    rows=[one(seed) for seed in range(92001,92009)]
    totals={k:{d:{a:sum(row[k][d][a] for row in rows) for a in rows[0][k][d] if a!='threshold'}
               for d in rows[0][k]} for k in ('learned','fixed','full')}
    print(totals)
    Path('ani.json').write_text(json.dumps(dict(counts=totals,seeds=rows),indent=2)+'\n')
