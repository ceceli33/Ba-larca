from training import call,sha
from pathlib import Path
import numpy as np,io,sys,json
import data,score,twins,groupstats
student=Path('student.py').read_text()
def run(path,q,kind='single'):
    p=np.random.default_rng(29175).permutation(len(q))
    raw=call(path,student,q[p].tobytes(),args=[kind])
    inv=p.argsort()
    assert len(raw)==len(q)*141
    return np.frombuffer(raw,'i1',count=len(q)*140).reshape(-1,5,28)[inv],np.frombuffer(raw,'?',offset=len(q)*140)[inv]
def save(dest,k,y,a):
    np.savez_compressed(dest/(k+'.npz'),prediction=y,accepted=a)
def single(path,q):
    cols=np.broadcast_to(np.arange(5,dtype='i1')[None,:,None],q.shape[:2]+(1,))
    y,a=run(path,np.concatenate([cols,q],2).reshape(-1,29))
    return y.reshape(-1,5,5,28),a.reshape(-1,5)
def standard(dest,mode,seed):
    x=data.events(seed)[:1000 if mode=='common' else 2000];ch=data.channels()[:len(x)]
    cond={'main':['clean','noise2','noise4','true1','true7','unseen'],
          'tekrar':['clean','noise2','noise4','true7'],
          'common':['clean','noise2','noise4','mask1','mask7']}[mode]
    results={}
    for name in cond:
        target=data.unseen(seed) if name=='unseen' else x
        q=target if name=='unseen' else data.damage(x,name)
        y,a=single(dest/'bag8.bin',q)
        save(dest,name,y,a)
        results[name]=r=score.stats(target,y,a,ch)
        print(dest.name,name,r['one_accepted_exact'],r['accepted_exact'],r['false_accept'],r['all5_accepted'],flush=True)
    (dest/'scores.json').write_text(json.dumps(results,indent=2))
def sleep(dest,seed):
    x=data.events(seed); ch=data.channels(); ix=np.arange(len(x))
    rows=np.column_stack([ch,x[ix,ch]]).astype('i1')
    hits={};stats={}
    for label in ['wake','only_prune','one_step','only_correct','random_prune','bag8']:
        path=dest/(label+'.bin')
        y,a=run(path,rows)
        eq=(y==x).all(2);eq[ix,ch]=True;ok=eq.all(1)
        hits[label]=ok&a
        save(dest,'single_'+label,y,a)
        stats[label]=dict(raw=int(ok.sum()),good=int((a&ok).sum()),bad=int((a&~ok).sum()),
            reject=int((~a).sum()),first=int((a&ok)[:1000].sum()),last=int((a&ok)[1000:].sum()))
        print(label,stats[label],flush=True)
    for label,h in hits.items():
        for key in ('wake','only_correct'):
            stats[label]['vs_'+key]=dict(gained=int((~hits[key]&h).sum()),lost=int((hits[key]&~h).sum()))
    (dest/'sleep.json').write_text(json.dumps(stats,indent=2))
def shared(dest,seed):
    path=dest/'bag8.bin'
    sounds=data.shared_meta(seed)[0]
    f=io.BytesIO(call(path,student,sounds.tobytes(),args=['many']))
    batches=[]
    for s in sounds:
        n=int.from_bytes(f.read(4),'little')
        batches.append(np.frombuffer(f.read(140*n),'i1').reshape(n,5,28))
    assert not f.read()
    many=groupstats.score_many(seed,batches)
    np.savez_compressed(dest/'many.npz',**{str(i):y for i,y in enumerate(batches)})
    q,bad=groupstats.pairs(seed)
    y,a=run(path,np.concatenate((q,bad)),'pair')
    save(dest,'pair',y,a)
    exact=(data.make(seed,'shared')[:,[1,2,4]]==y[:1000,[1,2,4]]).all((1,2))
    pair=dict(raw=int(exact.sum()),good=int((exact&a[:1000]).sum()),bad=int((~exact&a[:1000]).sum()),unseen=int(a[1000:].sum()))
    (dest/'shared.json').write_text(json.dumps(dict(many=many,pair=pair),indent=1))
    print(dest.name,many['correct'],many['extra'],many['exact'],pair)
def near(dest,seed):
    x=twins.twins(seed)
    stats={}
    for label,q in [('clean',x[:,0]),('noisy',twins.close_queries(x)),('midpoint',np.rint((x[:1000,0].astype(float)+x[1000:,0])/2).astype('i1'))]:
        y,a=run(dest/'bag8.bin',np.column_stack([np.zeros(len(q),'i1'),q]))
        save(dest,label,y,a)
        if label=='midpoint': stats[label]={'accepted':int(a.sum()),'rejected':int((~a).sum())}
        else:
            correct=(x[:,1:]==y[:,1:]).all((1,2))
            swap=(np.roll(x,1000,axis=0)[:,1:]==y[:,1:]).all((1,2))
            stats[label]=dict(good=int((a&correct).sum()),false_accept=int((a&~correct).sum()),sibling=int((a&swap).sum()),reject=int((~a).sum()))
    (dest/'twins.json').write_text(json.dumps(stats,indent=1));print(stats)
if __name__=='__main__':
    dest=Path(sys.argv[1]);mode,s=dest.name.split('_');seed=int(s)
    assert sha(dest/'bag8.bin')==json.loads((dest/'train.json').read_text())['bag8']['hash']
    if len(sys.argv)>2: sleep(dest,seed)
    elif mode=='shared': shared(dest,seed)
    elif mode=='twins': near(dest,seed)
    else: standard(dest,mode,seed)
