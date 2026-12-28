"""DK3-T09 · Oyla birleştirilmiş ikili kod ve aynı boyda rol tablosu."""
import argparse
import json
from math import comb
from pathlib import Path
import numpy as np


SEEDS = list(range(941,949))
N = 64
LOADS = (1,2,4,8)
SIZES = (4,8,16)
POPCOUNT = np.unpackbits(np.arange(256,dtype="u1")[:,None],axis=1).sum(1,dtype=np.uint8)


def table(roles,values,d):
    # 16 bit varlık maskesi. Kapasite aşılırsa ilk yazılanlar kalır.
    mask=np.zeros((N,16),dtype="u1")
    seq=np.zeros((N,(d-16)//4),dtype="u1")
    for i in range(N):
        keep=dict(zip(roles[i,:seq.shape[1]],values[i]))
        keys=sorted(keep)
        mask[i,keys]=1
        seq[i,:len(keys)]=[keep[j] for j in keys]
    return np.c_[np.packbits(mask,axis=1), (seq[:,::2]<<4)|seq[:,1::2]]


def table_read(raw):
    mask=np.unpackbits(raw[:,:2],axis=1)
    vals=np.stack([raw[:,2:]>>4,raw[:,2:]&15],axis=2).reshape(N,-1).astype(int)
    rank=mask.cumsum(axis=1,dtype=int)-1
    # Sorgu sırasında doğru rol listesi veya yük verilmez.
    found=(mask!=0)&(rank<vals.shape[1])
    return np.where(found,np.take_along_axis(vals,rank.clip(0,vals.shape[1]-1),1),-1)


def vote(rng,roles,values,R,V):
    bits=np.unpackbits(R[roles]^V[values],axis=2)
    total=bits.sum(1)*2
    ties=rng.integers(0,2,size=total.shape,dtype="u1")
    k=roles.shape[1]
    return np.packbits((total>k)|((total==k)&(ties==1)),axis=1)


def read(raw,R,V,cut):
    # Toplu çalıştırma, her rol ayrı karşılaştırılır.
    keys=raw[:,None,:]^R[None,:,:]
    dist=POPCOUNT[keys[:,:,None,:]^V[None,None,:,:]].sum(axis=3)
    best=dist.min(axis=2)
    tied=(dist==best[:,:,None]).sum(2)>1
    closest=np.where(tied,-1,dist.argmin(axis=2))
    return closest,np.where(best<=cut,closest,-1)


def measure(gold,answer):
    exists=gold>=0
    accepted=answer>=0
    return np.array([np.sum(exists&(answer==gold)),
                     np.sum(exists&accepted&(answer!=gold)),
                     np.sum(exists&~accepted),
                     np.sum(~exists&accepted),
                     np.sum(np.all(answer==gold,axis=1))],dtype=int)


def run():
    out=[]
    base=("tablo","oy","eşikli_oy")
    for size in SIZES:
        d=8*size
        names=base+("üç_kopya",) if size==16 else base
        # Bağımsız 16 rastgele aday için birleşim üst sınırı ile %5.
        cut=max(i for i in range(d) if 16*20*sum(comb(d,j) for j in range(i+1))<=2**d)
        for k in LOADS:
            changes=[0,1,round(.1*d)]
            counts=np.zeros((len(changes),len(names),5),int)
            for seed in SEEDS:
                # Aynı rol ve değer örnekleri bütün boyutlarda kullanılır.
                g=np.random.default_rng([seed,k])
                rng=np.random.default_rng([seed,size,81])
                roles=np.array([g.permutation(16)[:k] for _ in range(N)])
                values=g.integers(0,16,(N,k))
                gold=np.full((N,16),-1)
                np.put_along_axis(gold,roles,values,axis=1)
                R,V=rng.integers(0,256,(2,16,size),dtype="u1")
                assert R.nbytes+V.nbytes==32*size
                direct=table(roles,values,d)
                bundle=vote(rng,roles,values,R,V)
                assert direct.shape==bundle.shape==(N,size)
                assert direct.nbytes==bundle.nbytes==N*size
                if size==16:
                    # Ek kontrol. Üç bağımsız 5 baytlık bölüm, bir boş bayt.
                    mini=table(roles,values,40)
                    robust=np.c_[mini,mini,mini,np.zeros(N,dtype="u1")]
                    assert robust.nbytes==bundle.nbytes
                corruption=np.array([rng.permutation(d) for _ in range(N)])
                for j,n in enumerate(changes):
                    flip=np.packbits(corruption<n,axis=1)
                    assert np.all(POPCOUNT[flip].sum(1)==n)
                    x=table_read(direct^flip)
                    y,z=read(bundle^flip,R,V,cut)
                    guesses=[x,y,z]
                    if size==16:
                        u,v,w=np.split((robust^flip)[:,:15],3,axis=1)
                        guesses.append(table_read((u&v)|(u&w)|(v&w)))
                    for a,pred in enumerate(guesses):
                        counts[j,a]+=measure(gold,pred)
            nbank=N*len(SEEDS)
            for j,n in enumerate(changes):
                row=dict(bytes=size,load=k,flip=n,threshold=cut,codebook_bytes=32*size,
                         min_lossless_bits=(comb(16,k)*16**k-1).bit_length(),
                         present=nbank*k,absent=nbank*(16-k),records=nbank)
                for a,key in enumerate(names):
                    h,w,m,f,full=map(int,counts[j,a])
                    assert h+w+m==row["present"] and f<=row["absent"]
                    row[key]=dict(hit=h,wrong=w,miss=m,false_accept=f,exact_records=full)
                if n==0:
                    assert row["tablo"]["hit"]==nbank*min(k,(d-16)//4)
                    assert not row["tablo"]["wrong"] and not row["tablo"]["false_accept"]
                    if k==1:
                        assert row["oy"]["hit"]==nbank
                out.append(row)
    return dict(seeds=SEEDS,records_per_seed=N,role_count=16,value_count=16,rows=out)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Denetimler açık olmalı.")
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    args.output.write_text(json.dumps(run(),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
