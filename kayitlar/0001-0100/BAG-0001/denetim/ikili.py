"""Ölçüm sırasına duyarlılık için ikili fark denetimi. Denetim paketindeki gurultu.py gerekir."""
from gurultu import a,b,np,Path,json,copy,Independent
from unittest.mock import patch
import sys

def keys(n, count):
    r=np.random.default_rng([384748,n])
    cols=[]
    while len(cols)*n//2<count:
        cols.append(r.permutation(n).reshape(-1,2))
    return np.concatenate(cols)[:count,:].copy()

def shifted(raw,k):
    # Sıfır olmayan bir kaymada kopya kenarı bir örnek veya bir sütun doldurur.
    if not k:
        return raw
    if k>0:
        return np.concatenate((np.repeat(raw[...,:1],k,axis=-1),raw[...,:-k]),-1)
    return np.concatenate((raw[...,-k:],np.repeat(raw[...,-1:],-k,axis=-1)),-1)

def packed(z,idx,k):
    x=shifted(z,k).reshape(len(z),-1)
    bits=x[:,idx[:,0]]>x[:,idx[:,1]]
    return np.packbits(bits,axis=-1).reshape(a.B,a.L,len(idx)//8)

def scores(mem,q,idx,offsets):
    # Negatif Hamming uzaklığı. Eşitlik durumlarında ilk satır seçilir.
    def unpack(z):
        return 2*np.unpackbits(z,axis=-1).astype(np.int16)-1
    known=unpack(mem).transpose(0,2,1)
    return np.maximum.reduce([(unpack(packed(q,idx,k))@known-len(idx))//2 for k in offsets])

def original_data(seed):
    r,_,gen,_=[np.random.default_rng(q) for q in np.random.SeedSequence(seed).spawn(4)]
    perm=r.permutation(4)
    with patch.object(b,'preprocess',lambda x,y:(x,y)):
        dev=a.trial(gen,perm)
        start=copy.deepcopy(gen)
        m,orig,n,order=a.trial(gen,perm)
        mod=Independent(start,np.random.default_rng([seed,882]))
        fresh=a.batch(mod,perm,a.B)
        assert mod.checked==[14,.72]
        a.measure(start,fresh)
        q=a.measure(start,fresh)
        assert all((x==y).all() for x,y in zip(a.measure(start,a.batch(start,perm,a.B)),n))
    return dev,m,orig,q,n,order

def run(seed):
    dev,m,orig,q,n,order=original_data(seed)
    output={}
    for d,rowname,dim,widths in [(1,'to_visual',1024,(64,128,256,512,896)),(0,'to_audio',144,(64,128))]:
        out={}
        for w in widths:
            idx=keys(dim,w)
            dm=packed(dev[0][d],idx,0)
            mem=packed(m[d],idx,0)
            for mode,offs in [('center',[0]),('search',[-1,0,1])]:
                dev_null=scores(dm,dev[2][d],idx,offs).max(-1)
                threshold=int(np.sort(dev_null.ravel())[-26])
                out[f'{w}_{mode}']={'threshold':threshold,'bytes':mem.nbytes//order.size,'index_bytes_uint16':idx.astype(np.uint16).nbytes}
                for case,raw,k in [('same',orig[d],0),('renewed',q[d],0),('shift1',q[d],1),('shift4',q[d],4)]:
                    s=scores(mem,shifted(raw,k),idx,offs)[np.arange(a.B)[:,None],order]
                    known=s.argmax(-1)==order
                    positive=s.max(-1)>threshold
                    tie=(s==s.max(-1,keepdims=True)).sum(-1)>1
                    test_null=scores(mem,shifted(n[d],k),idx,offs).max(-1)
                    out[f'{w}_{mode}'][case]=dict(hits=int((known&positive).sum()),wrong=int((~known&positive).sum()),
                        reject=int((~positive).sum()),ties=int((tie&positive).sum()),false_links=int((test_null>threshold).sum()),n=order.size)
        output[rowname]=out
    return output

if __name__=='__main__':
    rows=[run(seed) for seed in range(92001,92009)]
    totals={}
    for d in rows[0]:
        totals[d]={}
        for mode,item in rows[0][d].items():
            totals[d][mode]={}
            for case in ['same','renewed','shift1','shift4']:
                r={k:sum(row[d][mode][case][k] for row in rows) for k in item[case]}
                assert r['hits']+r['wrong']+r['reject']==r['n']==4096
                totals[d][mode][case]=r
            print(d,mode,[list(round(r[k]/r['n']*100,2) for k in ['hits','false_links']) for r in totals[d][mode].values()])
    Path(sys.argv[1] if len(sys.argv)>1 else 'ikili_tekrar.json').write_text(json.dumps(dict(counts=totals,seeds=list(range(92001,92009)),rows=rows),indent=2)+'\n')
