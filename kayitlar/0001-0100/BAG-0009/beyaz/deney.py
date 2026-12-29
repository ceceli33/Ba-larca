"""T04. Adayı arşive bir kez yaz, yeniden dinleme kararını ilk ölçümden ver."""
import os,sys,argparse,json,hashlib
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'onceki'))
import hazir as h
from hiz import narrow
import numpy as np
p=h.p;m=p.m;base=m.base
frozen,trust,cuts=h.load_weights(True)
cut=cuts['neural']
def query(i):
    with np.load((ROOT if i==5 else ROOT/'onceki')/'veri'/f'tepe{i}.npz') as z:
        g=z['narrow'];q=z['query'][:,:4]
    with np.load(ROOT/'veri'/f'ek{i}.npz') as z:
        extra=z['query']
    return g,q,extra
def metrics(x):
    idx,ft=p.decision(x)
    return idx,ft,trust(ft)[:,1]
def combine(a,b):
    ia,fa,ca=metrics(a)
    ib,fb,cb=metrics(b)
    ic,fc=p.decision(a+b)
    r=np.arange(len(ic))
    s=a.sum(-1);t=b.sum(-1)
    xa=s[r,ic];xb=t[r,ic]
    f=np.column_stack([fc,np.minimum(xa,xb),np.maximum(xa,xb),ia==ib,ia==ic,ib==ic,
          xa-s.max(1),xb-t.max(1),np.minimum(ca,cb),np.maximum(ca,cb),
          np.minimum(fa[:,1],fb[:,1]),np.maximum(fa[:,1],fb[:,1])])
    return ic,f
def first(i,rev,source):
    g,q,extra=source
    gal,order,lab=m.split(i,rev);raw=g[gal].tobytes()
    u=q[order].transpose(1,0,2,3).reshape(-1,4096)
    a=p.measure(narrow(u),raw,frozen)['net']
    def again(rows):
        # Yalnız ilk karar açıklandıktan sonra bu satırları ölç. Temiz tekrar özdeş.
        item=order[rows%160];j=rows//160
        second=q[item,0].copy()
        second[j>0]=extra[item[j>0],j[j>0]-1]
        x=second.reshape(-1,4096)
        return p.measure(narrow(x),raw,frozen)['net'],(x==u[rows]).all(1)
    return a,again,np.tile(lab,4),order
def train():
    source=query(1)
    inp=[];out=[];hint=[];value=[]
    for rev in (False,True):
        a,get,y,_=first(1,rev,source)
        idx,feat,cf=metrics(a)
        rows=np.flatnonzero((cf<=cut)&(np.arange(len(cf))>=160))
        b,dup=get(rows)
        assert not dup.any()
        j,f=combine(a[rows],b)
        inp.append(f);out.append((j==y[rows]).astype(int))
        hint.append(feat[rows]);value.append((j==y[rows]).astype(int))
    def fit(X,Y,s):
        return p.Net(np.vstack(X),np.concatenate(Y),s,2,10,28,48,.003)
    return fit(hint,value,9509),fit(inp,out,9529)
def parts(i,rev,nets,source):
    a,get,y,order=first(i,rev,source)
    idx,ft,cf=metrics(a)
    utility=nets[0](ft)[:,1]
    rows=np.flatnonzero(cf<=cut)
    b,dup=get(rows)
    jj,ff=combine(a[rows],b)
    jc=idx.copy();joint=np.zeros(len(idx))
    jc[rows]=jj;joint[rows]=nets[1](ff)[:,1]
    joint[rows[dup]]=-1
    return y,idx,cf,utility,jc,joint,order
def choose(data):
    y,idx,cf,u,jc,joint,order=data
    ok=cf>cut
    noisy=np.arange(len(y))>=160
    wrong=int(((y<0)&ok&noisy).sum())
    assert wrong<=12 and ((y<0)&ok&~noisy).sum()<=4
    scores=np.sort(u[~ok&noisy])[::-1]
    # Hiç soru sormama dahil. Eşikte kalan sorulmaz.
    best=None
    for k in range(min(len(scores)-1,96)+1):
        ask=1. if k==0 else (scores[k-1]+scores[k])/2
        requested=(~ok)&(u>ask)
        use=requested&noisy
        if use.sum()>96:continue
        thresholds=np.r_[1.,0.,np.unique(joint[use])]
        new=use[:,None]&(joint[:,None]>thresholds)
        gains=((jc==y)[:,None]&new).sum(0)
        false=((y<0)[:,None]&new).sum(0)
        for z in np.flatnonzero(false+wrong<=12):
            key=(20*int(gains[z]-false[z])-int(use.sum()),-int(false[z]),-int(use.sum()),float(thresholds[z]),float(ask))
            if best is None or key>best:best=key
    loose=m.choose_cut(idx[np.r_[160:640,0:160]],cf[np.r_[160:640,0:160]],y[np.r_[160:640,0:160]])
    return best[-1],best[-2],loose
def store(nets,t):
    return b''.join(v.astype('<f4').tobytes() for net in nets for v in net.par)+np.array(t,'<f8').tobytes()
def load(blob):
    offset=0;nets=[]
    for features in (10,21):
        n=p.Net.__new__(p.Net);n.par=[]
        for shape in [(features,),(features,),(features,10),(10,),(10,2),(2,)]:
            count=int(np.prod(shape))
            n.par.append(np.frombuffer(blob,'<f4',count,offset).reshape(shape));offset+=count*4
        nets.append(n)
    assert offset+24==len(blob)
    return nets,np.frombuffer(blob,'<f8',3,offset)
def evaluate(data,levels,i,rev,save=False):
    ask,accept,loose=levels
    y,idx,cf,u,jc,joint,order=data
    yes=cf>cut;request=(~yes)&(u>ask)
    noise=np.arange(len(y))>=160
    matched=np.zeros_like(yes)
    rng=np.random.default_rng(9800+i)
    for sl in (noise,~noise):
        allowed=np.flatnonzero(~yes&sl)
        matched[rng.permutation(allowed)[:int((request&sl).sum())]]=True
    original=base.correctness(y,idx,cf,cut)
    def report(mode):
        requested={'learned':request,'copy':request,'all':~yes,'random':matched}.get(mode,np.zeros_like(yes))
        extra=requested&(joint>accept)&(mode!='copy')
        selected=np.where(extra,jc,idx)
        keep=yes|extra if mode!='loose' else cf>loose
        ok=base.correctness(y,selected,keep,.5)
        z={}
        for name,sl in [('noise',noise),('clean',~noise),('white',np.arange(640)>=480),('ends',np.arange(640)//160==1),('middle',np.arange(640)//160==2)]:
            counts=base.counts(y[sl],selected[sl],keep[sl],.5)
            calls=int(requested[sl].sum())
            corrected=int((~original&ok&sl).sum());spoiled=int((original&~ok&sl).sum())
            counts.update(asked=calls,fixed=corrected,spoiled=spoiled,net=round(corrected-spoiled-.05*calls,2),
                          saved_reject=int(((y>=0)&~yes&ok&sl).sum()))
            z[name]=counts
        if save and mode=='learned':
            # Bir sesin üç gürültüdeki sonuçları birlikte yeniden örneklenir.
            delta=(ok[noise].astype(int)-original[noise].astype(int)).reshape(3,160).sum(0)
            boot=np.random.default_rng(9991).integers(0,160,(5000,160))
            z['interval_by_clip']=np.quantile(delta[boot].sum(1),[.025,.975]).round(3).tolist()
        return z
    out={k:report(k) for k in ['frozen','loose','random','all','learned','copy']}
    assert out['copy']['noise']['total']==out['frozen']['noise']['total']
    return out
def online(i,rev,blob,source):
    # Asıl yol. Aynı örnek üstünde tüm alternatiflerin maliyeti bu ölçüme katılmaz.
    nets,(ask,accept,_)=load(blob)
    a,get,y,order=first(i,rev,source)
    idx,ft,cf=metrics(a)
    req=(cf<=cut)&(nets[0](ft)[:,1]>ask)
    yes=cf>cut
    rows=np.flatnonzero(req)
    if len(rows):
        b,dup=get(rows)
        jj,f=combine(a[rows],b)
        use=(nets[1](f)[:,1]>accept)&~dup
        idx[rows[use]]=jj[use];yes[rows[use]]=True
    return base.counts(y[160:],idx[160:],yes[160:],.5),int(req[160:].sum())
def test(i,rev,blob,verify=False):
    nets,t=load(blob)
    source=query(i)
    d=parts(i,rev,nets,source)
    result=evaluate(d,t,i,rev,True)
    if verify:
        counts,n=online(i,rev,blob,source)
        row=result['learned']['noise']
        assert all(row[k]==v for k,v in counts.items()) and row['asked']==n
    return result
def run(args):
    if args.test:
        blob=args.weights.read_bytes()
        out={k:test(args.test,r,blob,True) for k,r in [('main',False),('reverse',True)]}
    else:
        nets=train()
        t=choose(parts(2,False,nets,query(2)))
        blob=store(nets,t);args.weights.write_bytes(blob)
        out={'levels':list(map(float,t)),'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest()}
        for i in (2,3,4):
            out[str(i)]={k:test(i,r,blob,i==4) for k,r in [('main',False),('reverse',True)]}
            print(i,[(k,v['noise']['total'],v['noise']['asked'],v['noise']['false'],v['white']['right']) for k,v in out[str(i)]['main'].items()],flush=True)
        assert out['4']['main']['frozen']['noise']['total']==440
    args.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--weights',type=Path,required=True)
    parser.add_argument('--test',type=int)
    run(parser.parse_args())
