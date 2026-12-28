"""T10 sonrasında belirlenen ikinci aday. Aynı kod, oranla geri çağırma."""
from akis import *
from bellek import RelativeRing
MODES=['image','audio']
def nearest(x,y,m,b):
    dif=quant(select(y,m),b).astype(np.int32)[:,None,:]-quant(select(x,m),b).astype(np.int32)[None,:,:]
    d=(dif*dif).sum(-1,dtype=np.int32)
    k=d.argmin(axis=1)
    pair=np.partition(d,1,axis=1)[:,:2]
    score=np.divide(pair[:,0].astype('f'),pair[:,1].astype('f'),out=np.ones(len(pair),np.float32),where=pair[:,1]>0)
    return k,score
def train():
    cases=[build(s,True) for s in range(701,705)]
    return {str(b):[float(np.quantile(np.concatenate([nearest(conv(x,b),conv(n,b),m,b)[1] for x,n in cases]),.025,method='lower')) for m in MODES] for b in (3,4)}
def trial(z,seed,b,thresholds,f):
    bank=RelativeRing(b,126 if b==4 else 125,thresholds)
    for k,x in enumerate(z['x']):bank.put(x,k)
    buf=bank.dump()
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'kayit.avb';path.write_bytes(buf)
        obj=RelativeRing.load(path.read_bytes())
        assert path.stat().st_size==len(buf)
    if seed==1001:(f/('oran_%s.avb'%len(buf))).write_bytes(buf)
    nums,_,memory=obj.rows(); assert (nums==np.arange(N)).all()
    assert np.array_equal(memory,conv(z['x'],b))
    t=z['order'];out={}; by={}
    for i,m in enumerate(MODES):
        result={}
        for mode in ('q','stress','new'):
            k,s=nearest(memory,conv(z[mode],b),m,b)
            r=np.where(s<obj.thresholds[i],k,-1)
            by[m,mode]=r
            if mode=='new':result['new_false']=int((r>=0).sum())
            else:
                result[mode+'_hit']=int((r==t).sum())
                result[mode+'_wrong']=int(((r>=0)&(r!=t)).sum())
                result[mode+'_reject']=int((r<0).sum())
                result[mode+'_shuffled_hit']=int(((r>=0)&((r+1)%N==t)).sum())
            if b==4 and (mode=='q' or seed in [1001,1101]):
                # Tam satır, ikili dosyadan tekrar açıldıktan sonra sorgu + diğer duyunun kodunu kontrol et
                returned=[obj.recall(q,m) for q in select(z[mode],m)]
                assert all((v is None and rid==-1) or (v is not None and v[0]==rid and np.array_equal(select(memory,MODES[1-i])[rid],v[1])) for rid,v in zip(r,returned))
        out[m]=result
    pair={}
    for mode in ('q','stress','new'):
        v=by['image',mode];a=by['audio',mode]
        if mode=='new':pair['new_false']=int(((v>=0)&(v==a)).sum())
        else:
            pair[mode+'_hit']=int(((v==a)&(v==t)).sum())
            pair[mode+'_wrong']=int(((v==a)&(v>=0)&(v!=t)).sum())
            pair[mode+'_crossed']=int(((v>=0)&(v==np.roll(a,1))).sum())
    out['both']=pair
    return out
def evaluate(f):
    f.mkdir(exist_ok=True,parents=True)
    cuts=train()
    (f/'oran_esik.json').write_text(json.dumps(cuts,indent=2))
    for group in (1000,1100,1200):
        data=[];extras=[]
        for seed in range(group+1,group+9):
            z=build(seed)
            row={str(b):trial(z,seed,b,cuts[str(b)],f) for b in (3,4)}
            row['seed']=seed;data.append(row)
            if group==1200:
                extras.append(extras_check(seed,z,cuts,f))

            print(seed,row['4']['image'],flush=True)
        total={}
        for b in ('3','4'):
            total[b]={m:{k:sum(d[b][m][k] for d in data) for k in data[0][b][m]} for m in MODES+['both']}
            for mode in ['q','stress']:
                total[b][mode+'_pass']=all(total[b][m][mode+'_hit']>=800 and total[b][m]['new_false']<=50 for m in MODES) and file_size(126 if b=='4' else 125,int(b))<=5000
        print(total,flush=True)
        (f/('oran_%s.json'%group)).write_text(json.dumps(dict(n=1000,summary=total,rows=data,additional=extras),indent=2))
def extras_check(seed,z,cuts,f):
    # Yeni ses profilinde son 125 ms farklı; görüntünün merkezi 8 ham ızgara gözü ötede.
    r=np.random.default_rng(np.random.SeedSequence(seed).spawn(5)[0])
    source=[draw(r) for _ in range(N)]
    new=np.random.default_rng([seed,83])
    noisy=np.array([extract(*sensor(draw(new),new,True)) for _ in range(N)])
    near=[]
    for p in source:
        x,y,t,w,c,rgb,env=p
        shifted=env.copy();shifted[-1]=draw(new)[-1][-1]
        near.append(extract(*sensor((x+8,y,t,w,c,rgb,shifted),new)))
    near=np.array(near)
    old=json.loads((f/'esik.json').read_text())['4'];out={}
    bank=conv(z['x'],4)
    for i,m in enumerate(MODES):
        out[m]={}
        out[m]['absolute']=count(bank,z,4,m,old[m])
        for name,data in [('noisy_new',noisy),('near_new',near),('flat',np.zeros((1,56),'f'))]:
            idx,rat=nearest(bank,conv(data,4),m,4)
            accept=rat<cuts['4'][i]
            out[m][name]=int(accept.sum())
            if name=='near_new':out[m]['near_same_parent']=int(((idx==np.arange(N))&accept).sum())
    return out
if __name__=='__main__':evaluate(Path(sys.argv[1]))
