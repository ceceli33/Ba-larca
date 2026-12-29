"""T04 ve T05. BAG-0006 okuyucusunun kodlayıcısı ve öğrenme adımları korunur."""
import os, importlib.util, argparse, json
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np

HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'kaynak'/'karar'
spec=importlib.util.spec_from_file_location('bag6_t09',SRC/'deney.py')
B=importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
KINDS=('clean',*B.KINDS)
SEEDS=range(61001,61006)

def mixed_fit(part,seed):
    # Her kayıtta ikinci turdaki üç karışımdan birisini temiz sorguyla değiştir.
    c,q,label=part
    q=q.copy()
    r=np.random.default_rng(704041).permutation(160)%3
    q[np.arange(len(q)),2+2*r]=q[:,0]
    return B.train_scorer((c,q,label),seed=seed)

def features(part):
    c,q,labels=part
    raw=B.pack(c)
    assert len(raw)==16*80 and len(set(np.frombuffer(raw,'V16').tolist()))==80
    ref=B.decode(raw)
    z=np.concatenate([q[:,0], B.all_q(q,0)])
    p=B.pairs(z,ref)
    # Kodun dijital kopyasından her iki bitin sınırlarını türet.
    b=np.frombuffer(raw,'u1')
    code=((b[:,None]>>np.array([6,4,2,0]))&3).reshape(-1,8,8)
    u=B.unit(z-z.mean(-1,keepdims=True))*np.sqrt(8)
    edges=np.array([-np.inf,-.8,0,.8,np.inf])
    actual=np.digitize(u,edges[1:-1])
    assert (actual.min()>=0 and actual.max()<=3)
    match=(actual[:,None]==code[None]).mean(-1)
    # Üyelik aralığına uzaklık. Eşitlikte iki komşu da sıfır uzaklıkta.
    d=np.maximum(0.,edges[code][None]-u[:,None])
    d+=np.maximum(0.,u[:,None]-edges[code+1][None])
    mse=np.square(d).mean(-1)
    support=np.exp(-mse/.01)
    # İlk 160 temiz sorgu kontrolü. Sıralamayı veya kararı değiştirmez.
    old=np.flatnonzero(labels>=0)
    assert (match[old,labels[old]]==1.).all()
    return dict(p=p,match=match,support=support,y=np.tile(labels,4))

def predict(d,model):
    p=d['p']
    s=B.weights(p) if model is None else model(p.reshape(-1,p.shape[-1])).reshape(p.shape[:2])
    idx=s.argmax(1)
    ties=(s==s.max(1,keepdims=True)).sum(1)>1
    assert np.array_equal(s[:,::-1].argmax(1)!=79-idx,ties)
    values=np.sort(s,axis=1)[:,[-1,-2]]
    logit=np.log(values.clip(1e-15,1))-np.log((1-values).clip(1e-15,1))
    if model is None:logit=values
    gap=logit[:,0]-logit[:,1]
    row=np.arange(len(s))
    base=np.column_stack([logit,gap,p[row,idx,:16]])
    match,support=d['match'][row,idx],d['support'][row,idx]
    return dict(ties=int(ties.sum()),addr=idx,score=values[:,0],gap=gap,base=base,
                coded=np.column_stack([base,match,support]),
                duplicate=np.column_stack([base,base[:,3:]]),
                exact=np.column_stack([base,match,match]),
                soft=np.column_stack([base,support,support]))

def cuts(conf,y):
    # Her aile için tek ortak eşik kullanılır. Sınama etiketlerine bakılmaz.
    w=conf.reshape(4,160)
    n=w[:,y[:160]<0]
    th=np.sort(n[1:].ravel())[-13]
    clean=np.sort(n[0])[-5]
    return dict(noisy=th, joint=max(clean,th),every=np.sort(n,axis=1)[:,-5].max())

def metrics(addr,conf,y,t):
    yes=conf>t
    old=y>=0
    hit=addr==y
    ok=np.where(old,hit&yes,~yes)
    def part(a):
        def cnt(mask):return int(mask[a].sum())
        z=dict(first=cnt(hit),right=cnt(hit&yes),wrong=cnt(old&~hit&yes),
               reject=cnt(old&~yes),lost_first=cnt(hit&~yes),false=cnt(~old&yes),
               total=cnt(ok))
        assert z['first']==z['right']+z['lost_first']
        assert z['right']+z['wrong']+z['reject']==cnt(old)
        assert z['total']==z['right']+cnt(~old)-z['false']
        return z
    r={k:part(slice(i*160,i*160+160)) for i,k in enumerate(KINDS)}
    allnoisy=r['total']=part(slice(160,None))
    r['goal']=allnoisy['right']>=192 and allnoisy['false']<=12 and r['clean']['false']<=4
    return r,ok

def record(groups,addrs,confs,policies=('joint',),reference=None):
    thresholds=cuts(confs['cal'],groups['cal']['y'])
    results={}
    for policy in policies:
        t=thresholds[policy]
        obj={'cut':float(t)}
        for name in ('cal','main','reverse'):
            z,ok=metrics(addrs[name],confs[name],groups[name]['y'],t)
            if name=='cal':
                assert z['total']['false']<=12
                if policy!='noisy':assert z['clean']['false']<=4
                if policy=='every':assert all(z[k]['false']<=4 for k in KINDS)
            if reference is not None and name!='cal':
                ref=reference[name]
                obj[name+'_paired_to_mixed_joint']={
                  k:dict(fixed=int((ok[a]&~ref[a]).sum()),spoiled=int((~ok[a]&ref[a]).sum()))
                  for k,a in [('clean',slice(160)),('total',slice(160,None))]}
            obj[name]=z
        results[policy]=obj
    return results

def experiment():
    x=B.data()
    train=B.split(x,0)
    groups={k:features(B.split(x,i,reverse=(k=='reverse'))) for k,i in
            [('past',1),('cal',2),('main',3),('reverse',3)]}
    findings={'simple':{},'runs':{}}
    for k,func in [('variable',lambda d:B.weights(d['p'])),('box_vote',lambda d:d['support'].sum(-1))]:
        s={name:func(d) for name,d in groups.items()}
        addr={name:a.argmax(1) for name,a in s.items()}
        conf={name:a.max(1) for name,a in s.items()}
        findings['simple'][k]=record(groups,addr,conf,('joint','every'))
        findings['simple'][k]['ties']={name:int(((a==a.max(1,keepdims=True)).sum(1)>1).sum()) for name,a in s.items()}
    for seed in SEEDS:
        run={}
        extra={}
        for method,fit in [('noisy',B.train_scorer),('mixed',mixed_fit)]:
            network=fit(train,seed=seed)
            pred={name:predict(d,network) for name,d in groups.items()}
            addr={name:v['addr'] for name,v in pred.items()}
            score={name:v['score'] for name,v in pred.items()}
            if method=='noisy':oldpred=pred
            run[method]=record(groups,addr,score,('noisy','joint','every'))
            run[method]['ties']={name:v['ties'] for name,v in pred.items()}
        # Seçilen ilk adresler sabit. Güven eğitimi için 23–30 örnekleri kullanılır.
        t=cuts(score['cal'],groups['cal']['y'])['joint']
        reference={k:metrics(addr[k],score[k],d['y'],t)[1] for k,d in groups.items()}
        gap={name:v['gap'] for name,v in pred.items()}
        run['gap']=record(groups,addr,gap,reference=reference)['joint']
        for key in ('base','coded','shuffled'):
            keyx='coded' if key=='shuffled' else key
            truth=(addr['past']==groups['past']['y']).astype(float)
            if key=='shuffled':truth=np.random.default_rng(70505).permutation(truth)
            confidence=B.fit(pred['past'][keyx],truth,seed+10000)
            value={name:confidence(v[keyx]) for name,v in pred.items()}
            run[key]=record(groups,addr,value,reference=reference)['joint']
            if key=='coded':finalscore=value
            for name in ('cal','main','reverse'):
                assert run[key][name]['total']['first']==run['mixed']['joint'][name]['total']['first']
        # Ana çözümü önceki sürümle aynı sorgu sırası üzerinde de karşılaştır.
        for name in ('main','reverse'):
            y=groups[name]['y']
            orig=run['noisy']['noisy']
            prior=metrics(oldpred[name]['addr'],oldpred[name]['score'],y,orig['cut'])[1]
            refined=run['coded']
            new=metrics(addr[name],finalscore[name],y,refined['cut'])[1]
            refined[name+'_paired_to_previous']={}
            for k,a in [('clean',slice(160)),('total',slice(160,None))]:
                good=int((~prior[a]&new[a]).sum())
                bad=int((prior[a]&~new[a]).sum())
                assert good-bad==refined[name][k]['total']-orig[name][k]['total']
                refined[name+'_paired_to_previous'][k]=dict(fixed=good,spoiled=bad)
        # Önceki sayımlardan sonra tasarlanan ek kontroller.
        variable={name:predict(d,None) for name,d in groups.items()}
        for key,probes in [('duplicate',pred),('exact',pred),('soft',pred),
                           ('noisy_address',oldpred),('variable_address',variable)]:
            feature='coded' if key.endswith('_address') else key
            truth=(probes['past']['addr']==groups['past']['y']).astype(float)
            model=B.fit(probes['past'][feature],truth,seed+10000)
            value={name:model(v[feature]) for name,v in probes.items()}
            ad={name:v['addr'] for name,v in probes.items()}
            extra[key]=record(groups,ad,value,reference=reference)['joint']
        run['posthoc']=extra
        findings['runs'][str(seed)]=run
    before=findings['runs']['61001']['noisy']['noisy']['main']
    assert [before['total'][k] for k in ('first','right','false','total')]==[191,93,11,322]
    assert before['clean']['false']==50
    return findings

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    result=parser.parse_args().output
    result.write_text(json.dumps(experiment(),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
