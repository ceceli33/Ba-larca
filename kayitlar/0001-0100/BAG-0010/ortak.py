"""T09. Bağımsız doğrulama ve eşleşme güveni. Veri özetleri önceki arşivleri korur."""
from pathlib import Path
import os,importlib.util,json,argparse,hashlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np
ROOT=Path(__file__).resolve().parent
def mod(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path)
    v=importlib.util.module_from_spec(s);s.loader.exec_module(v);return v
src=mod('kaynak10','veri/kaynak.py')
g=mod('guven10','guven/deney.py')
k=mod('kanit10','kanit/deney.py')
def weight(folder):
    raw=(ROOT/folder/'agirlik.bin').read_bytes()
    return raw
def score_files():
    return weight('guven'),weight('kanit')
def speed_pair(i):
    with np.load(ROOT/'veri'/f'tekrar{i}.npz') as z:
        a=z['independent'];b=z['shared']
    r=np.random.default_rng(100501+i)
    other=[r.choice([j for j in range(n//8*8,n//8*8+8) if j!=n]) for n in range(160)]
    return dict(independent=a,shared=b,copy=src.speed(i),other=a[other])
def first(i,rev,blobs):
    raw,w=src.base(i)
    v=src.speed(i)
    x=np.concatenate((w[:,1:],v,w[:,:1]),axis=1)
    z=g.build(raw,x,i,rev)
    nets,t=g.restore(blobs[0])
    stats=g.full_report(z,nets,t)
    idx,p,yes=z['results']['learned'];prior=z['results']['previous']
    threshold=float(g.adjust(t[7],t[5:7]))
    assert np.array_equal(p>threshold,yes)
    gal,order,lab=g.h.m.split(i,rev)
    mem=raw[gal].tobytes()
    rows={}
    for j,key in enumerate(['ordinary','speed','clean']):
        sl=slice(j*480,j*480+480)
        u=x[order,3*j:3*j+3].transpose(1,0,2,3).reshape(-1,4096)
        # Verify that a mixed batch and separate queries agree at the decision boundary.
        sample=np.array([0,11,27,42,71,95,132,len(u)-1])
        a,b,t0=g.deploy(mem,u[sample],blobs[0])
        assert np.array_equal(a,idx[sl][sample]) and abs(t0-threshold)<1.e-10
        assert np.allclose(b,p[sl][sample],rtol=1.e-6,atol=1.e-7)
        y=z['y'][sl]
        assert np.array_equal(y,np.tile(lab,len(y)//160))
        rows[key]=(mem,order,u,idx[sl],p[sl],yes[sl],y)
        # İlk okuyucunun reddettiği doğru adayların son durumunu birebir izle.
        j0,_,ok0=(arr[sl] for arr in prior)
        reject=(j0==y)&~ok0
        new_ok=yes[sl]&(idx[sl]==y)
        new_good=np.where(yes[sl],idx[sl],-1)==y
        old_good=np.where(ok0,j0,-1)==y
        delta=(new_good.astype(int)-old_good.astype(int)).reshape(-1,160).sum(0)
        ci=np.quantile(delta[np.random.default_rng(10099).integers(0,160,(3000,160))].sum(1),[.025,.975])
        stats[key]['matched']={'correct_candidate_rejected':int(reject.sum()),
                 'now_correct':int((new_ok&reject).sum()),'new_correct_lost':int(((j0==y)&ok0&~new_ok).sum()),
                 'net_95_clip':ci.round(2).tolist()}
    return stats,rows
def second(row,extra,blobs,lower):
    raw,order,u,idx,p,yes,y=row
    hits=(p>lower)&~yes
    ix=np.flatnonzero(hits)
    verified=np.zeros_like(hits);matches=np.zeros_like(hits);pair=np.full(len(y),-100.)
    if len(ix)>0:
        v=extra[order[ix%160],ix//160].reshape(-1,4096)
        verified[ix]=k.valid(u[ix],v,blobs[1])
        # Korumasız kıyası da hesaplamak için reddedilen ikinci kanıtlar burada puanlanır.
        j,c,_=g.deploy(raw,v,blobs[0])
        matches[ix]=idx[ix]==j
        pair[ix]=g.softlogit(p[ix])+g.softlogit(c)
    return hits,verified,matches,pair
def tuning(blobs):
    proposals=np.array([0,.001,.003,.005,.01,.02,.03,.04,.05,.075,.10,.125,.15,.175,.2,.25,.3,.35,.4,.45,.50,.55,.6,.65,.7,.75,.8,.85,.9,.95,1.])
    levels=np.arange(-10,12.1,.25)
    dims=(len(proposals),len(levels))
    value=np.zeros(dims,int);feasible=np.ones(dims,bool);budget=np.zeros(dims,int);damage=np.zeros(dims,int)
    cal=[]
    for rev in [False,True]:
        _,rows=first(2,rev,blobs)
        for key,ex in [('ordinary',src.oku(2)[2]),('speed',speed_pair(2))]:
            row=rows[key]
            idx,p,yes,y=row[3:]
            ask,ver,same,pair=second(row,ex['independent'],blobs,-1)
            req=(~yes[:,None])&(p[:,None]>proposals)
            valid=(ver&same)[:,None]&(pair[:,None]>levels)
            cost=req.sum(0)[:,None]
            gains=req.T.astype(int)@(valid&(idx==y)[:,None]).astype(int)
            bad=req.T.astype(int)@(valid&(y<0)[:,None]).astype(int)
            wrong=req.T.astype(int)@(valid&((y>=0)&(idx!=y))[:,None]).astype(int)
            baseline=int((yes&(y<0)).sum())
            feasible &= (cost<=96)&(bad<=max(0,12-baseline))
            budget+=cost;damage+=bad+wrong
            value+=20*(gains-bad)-cost
            cal.append((rev,key,baseline,cost,gains,bad,wrong))
    a,b=max(zip(*np.where(feasible)),key=lambda z:(value[z],-damage[z],-budget[z],levels[z[1]],proposals[z[0]]))
    result={'ask':float(proposals[a]),'accept':float(levels[b]),'utility':float(value[a,b])/20,'calibration':[]}
    for rev,key,before,cost,gain,bad,w in cal:
        result['calibration'].append(dict(reverse=rev,case=key,asked=int(cost[a,0]),first_false=before,
                                           fixed=int(gain[a,b]),extra_false=int(bad[a,b]),extra_wrong=int(w[a,b])))
    return result
def evaluate(row,extras,blobs,limits):
    idx,p,yes,y=row[3:]
    old=np.where(yes,idx,-1)
    def score(select):
        actual=np.where(select,idx,-1)
        counts=g.base.counts(y,idx,select,.5)
        counts.update(g.h.m.compare(actual==y,old==y))
        counts['changed']=int((actual!=old).sum())
        return counts
    out={'first':score(yes)}
    for key,ex in extras.items():
        req,v,same,pooled=second(row,ex,blobs,limits['ask'])
        add=req&same&(pooled>limits['accept'])
        guard=score(yes|(add&v))
        assert not np.any(yes&add)
        out[key]=dict(asked=int(req.sum()),passed=int(v.sum()),same=int(same.sum()),guard=guard,
                     raw=score(yes|add),net=round(float(guard['delta']-.05*req.sum()),3))
    return out
def measure(i,rev,blobs,limits):
    stats,rows=first(i,rev,blobs)
    out={'confidence':stats}
    gallery,q,ex=src.oku(i)
    out['check']=k.test(gallery,q,ex,i,rev,blobs[1])
    out['combined']={}
    for kind,extras in [('ordinary',ex),('speed',speed_pair(i)),('clean',dict(copy=src.base(i)[1][:,:1]))]:
        out['combined'][kind]=evaluate(rows[kind],extras,blobs,limits)
        assert out['combined'][kind]['first']['total']==stats[kind]['learned']['total']
    return out
def direct(i,rev,kind,blobs,limits):
    # Gerçek karar yolu. Yalnız istenen ve geçerliliği onaylanan gözlemi ikinci kez eşleştir.
    gal,order,y=g.h.m.split(i,rev)
    codes,normal,extras=src.oku(i)
    raw=codes[gal].tobytes()
    first,again=(normal,extras) if kind=='ordinary' else (src.speed(i),speed_pair(i))
    u=first[order].transpose(1,0,2,3).reshape(-1,4096)
    j,c,t=g.deploy(raw,u,blobs[0])
    keep=c>t;before=int((np.where(keep,j,-1)==np.tile(y,3)).sum())
    ask=np.flatnonzero((~keep)&(c>limits['ask']))
    v=again['independent'][order[ask%160],ask//160].reshape(-1,4096)
    eligible=k.valid(u[ask],v,blobs[1])
    use=ask[eligible]
    if len(use):
        jj,cc,_=g.deploy(raw,v[eligible],blobs[0])
        keep[use]=(jj==j[use])&(g.softlogit(c[use])+g.softlogit(cc)>limits['accept'])
    r=g.base.counts(np.tile(y,3),j,keep,.5)
    return dict(first=before,asked=len(ask),passed=len(use),final=r)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('job',choices=['tune','past','6_main','6_reverse','7_main','7_reverse'])
    a.add_argument('--output',type=Path,required=True)
    args=a.parse_args();blobs=score_files()
    if args.job=='tune':z=tuning(blobs);print(z,flush=True)
    else:
        limits=json.loads((ROOT/'ayar.json').read_text())
        i,rev=(5,False) if args.job=='past' else (int(args.job[0]),args.job.endswith('reverse'))
        z=measure(i,rev,blobs,limits)
        for name in ['ordinary','speed']:
            print(i,rev,name,z['confidence'][name]['learned'],z['combined'][name]['independent'],flush=True)
    args.output.write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n')
