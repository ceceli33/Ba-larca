"""Ek sınama. Tek ipucuyla karşı yönde 8 bileşenli bir puan vektörü üret."""
import pilot as b
from pilot import np
import json,tempfile
from pathlib import Path

def infer(net,mem,context,sign,inp):
    u,w=b.features(net,*context)
    route=b.choose(mem,u.reshape(b.N,b.K,-1),w.reshape(b.N,b.K,-1),b.K)
    mat=mem[route]
    q=b.encode(net,inp,sign)[0]
    # Her çıktı, eksik taraftaki hangi özelliklerin eşleşme puanını
    # yükselteceğini gösterir. Aday, hedef ve sınıf ismi gerekmez.
    return ((mat if sign=='a' else mat.transpose(0,2,1))@q[:,:,None]).squeeze(-1)

def xonly(r,ids):
    pix=b.pixels(r,ids,True).reshape(len(ids),144).astype(float)
    return b.unit(pix-pix.mean(axis=1,keepdims=True))

def yonly(r,ids):
    return b.preprocess(np.zeros((len(ids),12,12)),b.pcm(r,ids,True))[1]

def evaluate(q,proto,truth,same,twin):
    # Bu fonksiyonda ilk kez değerlendirme anahtarı ve sınıf ortalamaları görülür.
    pred=(q@proto.T).argmax(axis=1)
    score=np.sum(q*(same-twin),axis=1)
    return dict(class_hits=int((pred==truth).sum()),instance_wins=int((score>0).sum()),
                ties=int((score==0).sum()),n=len(q))

def one(seed):
    r,fit,test,cal=[np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(4)]
    A=r.permutation(4)
    B=r.permutation(4)
    while (A==B).any():
        B=r.permutation(4)
    da,db=[b.pairs(r,perm,512) for perm in (A,B)]
    p=b.init(fit)
    b.train(p,fit,*da,False)
    saved=p['M'].copy()
    b.train(p,fit,*db,True)
    mem=np.stack([saved,p.pop('M')])
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'test.npz'
        np.savez(f,mem=mem,**p)
        with np.load(f,allow_pickle=False) as z:
            assert all(np.array_equal(p[k],z[k]) for k in p) and np.array_equal(mem,z['mem'])
            p={k:z[k] for k in p}
            mem=z['mem']
    row={'seed':seed,'reload_exact':True}
    ids=np.repeat(np.arange(4),64)
    proto_v=b.encode(p,xonly(cal,ids),'v')[0].reshape(4,64,-1).mean(axis=1)
    proto_a=b.encode(p,yonly(cal,ids),'a')[0].reshape(4,64,-1).mean(axis=1)
    for w,perm in zip('AB',[A,B]):
        context=b.pairs(test,perm,b.N*b.K,True)
        vx=test.permutation(np.repeat(np.arange(4),b.N//4))
        ay=perm[vx]
        x=xonly(test,vx)
        y=yonly(test,ay)
        # Çıktılar gizlenen taraftan örnek almadan, ayrı ayrı üretilir.
        qv=infer(p,mem,context,'a',y)
        qa=infer(p,mem,context,'v',x)
        true_v=b.encode(p,x,'v')[0]
        true_a=b.encode(p,y,'a')[0]
        twin_v=b.encode(p,xonly(test,vx),'v')[0]
        twin_a=b.encode(p,yonly(test,ay),'a')[0]
        row[w]={'v':evaluate(qv,proto_v,vx,true_v,twin_v),
                'a':evaluate(qa,proto_a,ay,true_a,twin_a)}
    return row
if __name__=='__main__':
    rows=[one(seed) for seed in range(81701,81709)]
    totals={d:{k:sum(row[w][d][k] for row in rows for w in 'AB') for k in rows[0]['A'][d]} for d in 'va'}
    result={'counts':totals,'seeds':rows}
    print(totals)
    Path('iz.json').write_text(json.dumps(result,indent=2)+'\n')
