"""BAG-0005. Puanlar ve yönlendirme gerçek cevaptan önce hesaplanır."""
from temel import (np, argparse, hashlib, json, Path, K, source, fresh, train, freeze, thaw,
                   compact, weighted, unpack, signals, write, read, chart, soft)
from sklearn.linear_model import LogisticRegression
HERE=Path(__file__).resolve().parent
LEVELS=('normal','hard')
KINDS=('old','new','swap','a_new','v_new')
I=np.arange(K)
def sha(b):return hashlib.sha256(b).hexdigest()
def rounded(x):return round(float(x),8)
def flat(data):
    return {(tag,*((k,) if isinstance(k,str) else k)):v for tag,s in data.items() for k,v in s.items()}
def sigmoid(z):return 1/(1+np.exp(-np.clip(z,-40,40)))
def fit(x,y,seed,linear=False):
    """Standartlaştırma ve öğrenme sadece geçmiş gruplarla."""
    mu=x.mean(0);sd=x.std(0).clip(1e-6)
    z=(x-mu)/sd
    if linear:
        reg=LogisticRegression(C=1,max_iter=1000).fit(z,y)
        return lambda xx:reg.predict_proba((xx-mu)/sd)[:,1]
    rng=np.random.default_rng(seed)
    w=[rng.normal(size=(z.shape[1],8))/z.shape[1]**.5,np.zeros(8),
       rng.normal(size=(8,1))/8**.5,np.zeros(1)]
    m=[np.zeros_like(a) for a in w];v=[np.zeros_like(a) for a in w]
    step=0
    for epoch in range(45):
        for ix in np.array_split(rng.permutation(len(z)),(len(z)+127)//128):
            h=np.tanh(z[ix]@w[0]+w[1])
            e=(sigmoid(h@w[2]+w[3])-y[ix,None])/len(ix)
            dh=(e@w[2].T)*(1-h*h)
            step+=1
            for j,d in enumerate([z[ix].T@dh,dh.sum(0),h.T@e,e.sum(0)]):
                m[j]=.9*m[j]+.1*d
                v[j]=.999*v[j]+.001*d*d
                w[j]-=.006*m[j]/(1-.9**step)/(np.sqrt(v[j]/(1-.999**step))+1e-8)
    return lambda xx:sigmoid(np.tanh((xx-mu)/sd@w[0]+w[1])@w[2]+w[3]).ravel()
def stats(mat):
    q=np.sort(mat,axis=1)
    return q[:,-1],q[:,-1]-q[:,-2]
def confidence(p):
    return np.column_stack([*stats(p),-(p*np.log(p.clip(1e-16))).sum(1)])
def evidence(v,a,p,q):
    """Birinci aday ve adrese göre ortak kanıt. Kimlik ve hedef bilgisi girmez."""
    iv,ia,j=v.argmax(1),a.argmax(1),(v+a).argmax(1)
    concept=np.c_[confidence(p),confidence(q),(p*q).sum(1),p.argmax(1)==q.argmax(1)]
    local=np.c_[concept,*stats(v),*stats(a)]
    joint=np.c_[local,iv==ia,a[I,iv],v[I,ia],*stats(v+a),v[I,j],a[I,j]]
    return j,joint
def outside(v,a,p,q):
    """Aynı ölçüleri adres sırası ters çevrilmiş bir tabloda sütun okuyarak hesapla."""
    v=v[:,::-1];a=a[:,::-1]
    i=v.argmax(1);k=a.argmax(1);t=(v+a).argmax(1)
    take=lambda mat,w:np.take_along_axis(mat,w[:,None],1).ravel()
    return np.column_stack((confidence(p),confidence(q),(p*q).sum(1),
           p.argmax(1)==q.argmax(1),*stats(v),*stats(a),i==k,take(a,i),take(v,k),
           *stats(a+v),take(v,t),take(a,t)))
def index_maps(y,y2):
    rot=np.empty(K,int);nt=np.empty(K,int)
    for d in range(10):
        ix=np.flatnonzero(y==d);rot[ix]=np.roll(ix,1);nt[ix]=np.flatnonzero(y2==d)
    assert (y2[nt]==y).all() and (y[rot]==y).all() and (I!=rot).all()
    return rot,nt
def gallery(net,data):
    buf=write(signals(net,data['old','clean']),16)
    c,g=read(buf,16)
    return buf,c,g
def groups(net,data,reps):
    buf,c,g=gallery(net,data)
    y=data['old','y'];rot,nt=index_maps(y,data['new','y'])
    rows=[]
    for level in LEVELS:
        for r in range(reps):
            old=signals(net,data['old',level,r]);new=signals(net,data['new',level,r])
            p,q=old[0][0],old[1][0];pn,qn=new[0][0],new[1][0]
            v,a=chart(old,g,'soft',56);nv,na=chart(new,g,'soft',56)
            tests=[(v,a,p,q),(nv,na,pn,qn),(v,a[rot],p,q[rot]),
                   (v,na[nt],p,qn[nt]),(nv[nt],a,pn[nt],q)]
            for tag,(u,b,pv,pa) in zip(KINDS,tests):
                j,x=evidence(u,b,pv,pa)
                assert np.array_equal(x,outside(u,b,pv,pa))
                assert min(stats(t)[1].min() for t in (u,b,u+b))>0
                rows.append(dict(level=level,rep=r,tag=tag,x=x,ok=(tag=='old')&(j==I),
                    concept=c[j]==y,agree=u.argmax(1)==b.argmax(1),
                    single=np.c_[confidence(pa),*stats(b)],audio=b.argmax(1),v=u))
    return rows
def stack(rows,k):return np.concatenate([r[k] for r in rows])
def select(rows,level,kinds=KINDS):
    return [r for r in rows if r['level']==level and r['tag'] in kinds]
def cutoff(bad):
    # Eşitlikte kabul yok. En sorunlu grupta 17. en yüksek puan.
    assert all(len(x)==320 for x in bad)
    return max(np.sort(x)[-17] for x in bad)
def metrics(rows,score=None,t=None):
    y=stack(rows,'ok')
    mask=stack(rows,'agree') if score is None else score>t
    tag=np.repeat([r['tag'] for r in rows],K)
    old=tag=='old';good=mask&y
    z=dict(right=int(good.sum()),wrong=int((mask&old&~y).sum()),
        reject=int((old&~mask).sum()),joint=int((good&stack(rows,'concept')).sum()),
        false={k:int((mask&(tag==k)).sum()) for k in KINDS[1:]})
    z['total_correct']=int(good.sum()+(~old&~mask).sum())
    if score is not None:z['brier']=rounded(np.mean((score-y)**2))
    z['passed']=z['right']>=288 and max(z['false'].values())<=16
    return z
def learn(rows,cal):
    X=stack(rows,'x');y=stack(rows,'ok')
    shuffle=np.random.default_rng(51809).permutation(y)
    models={};cuts={}
    for name,n in [('concept',8),('local',12),('process',19),('linear',19),('shuffled',19)]:
        pred=fit(X[:,:n],shuffle if name=='shuffled' else y,51800,name=='linear')
        def f(s,pred=pred,n=n):return pred(stack(s,'x')[:,:n])
        models[name]=f
        cuts[name]=cutoff([f(select(cal,'normal',[k])) for k in KINDS[1:]])
    return models,cuts
def compare(rows,models,cuts):
    out={}
    for level in LEVELS:
        data=select(rows,level)
        summary={'BAG4':metrics(data)}
        for name,f in models.items():
            summary[name]=metrics(data,f(data),cuts[name])
        out[level]=summary
    return out
def bridge(net,last,rows):
    """T09. Birinci tabloda yer, ikincide yazı yok. İçerik benzerliğiyle birleştir."""
    g=gallery(net,last)[2]
    y=last['old','y']
    rng=np.random.default_rng(51900)
    place=np.empty(K,int)
    for d in range(10):place[y==d]=rng.permutation(8)
    perm=rng.permutation(K);perm2=rng.permutation(K)
    second=signals(net,last['old','normal',0])[1][2]
    content=np.c_[np.packbits(second>=0,axis=1),place].astype('u1')[perm]
    assert content.nbytes==640
    secondary=np.unpackbits(content[:,:7],axis=1).astype(float)*2-1
    loc=content[:,7];broken=(loc+1)%8
    link=g[perm2,56:]@secondary.T/56
    prob=soft(15*link)
    output={'secondary_bytes':content.nbytes,'bridge_first_max_ties':int((stats(link)[1]==0).sum())}
    # Her sabit rakam-yer eşlemesi tam 1/8 doğru. Burada rakamı bilmesine izin ver.
    for level in LEVELS:
        visual=stack(select(rows,level,['old']),'v')[:,perm2]
        truth=np.tile(place,4)
        weights=soft(15*visual)
        dist=weights@prob@np.eye(8)[loc]
        out=np.array([w@(prob@np.eye(8)[loc]) for w in weights])
        assert np.allclose(dist,out,rtol=0,atol=1e-12)
        assert np.array_equal(dist.argmax(1),out.argmax(1))
        hard=loc[link.argmax(1)[visual.argmax(1)]]
        pred=dist.argmax(1)
        fake=(weights@prob@np.eye(8)[broken]).argmax(1)
        # Bağımsız yer eşleme kontrolü, rakam içindeki yer sıklıklarını korur.
        null=[]
        for t in range(128):
            fake2=loc.copy()
            for d in range(10):
                idx=np.flatnonzero(y[perm]==d)
                fake2[idx]=rng.permutation(loc[idx])
            null.append(int(((weights@prob@np.eye(8)[fake2]).argmax(1)==truth).sum()))
        output[level]=dict(n=len(truth),concept=int((np.tile(y%8,4)==truth).sum()),
            nearest=int((hard==truth).sum()),marginal=int((pred==truth).sum()),
            external=int((out.argmax(1)==truth).sum()),shift=int((fake==truth).sum()),
            perm_mean=rounded(np.mean(null)),perm_range=[min(null),max(null)])
    return output
def single_ok(rows):
    return np.concatenate([(r['tag']=='old')&(r['audio']==I) for r in rows])
def decisions(rows,one_p,one_cut,both_p,both_cut):
    old=np.repeat([r['tag']=='old' for r in rows],K)
    mono=one_p(stack(rows,'single'))>one_cut
    duo=both_p(rows)>both_cut
    return (np.where(old,single_ok(rows),~mono)&(mono|~old),
            np.where(old,stack(rows,'ok'),~duo)&(duo|~old),mono,duo)
def active(net,last,train_rows,cal,rows,both,both_cut):
    """T10. Beklenen getiriyi ses dışındaki verilere erişmeden sırala."""
    past=[r for r in train_rows if r['tag'] in ('old','new')]
    one=fit(stack(past,'single'),single_ok(past),51021)
    one_cut=cutoff([one(stack(select(cal,'normal',['new']),'single'))])
    first,plus,_,_=decisions(past,one,one_cut,both,both_cut)
    gain=fit(stack(past,'single'),(plus.astype(float)-first+1)/2,51022)
    result={'audio_cut':rounded(one_cut)}
    g=gallery(net,last)[2][:,:56];y=last['old','y']
    rot=index_maps(y,last['new','y'])[0]
    for level in LEVELS:
        rng=np.random.default_rng(51023)
        q=select(rows,level,['old','new'])
        old=select(rows,level,['old']);new=select(rows,level,['new'])
        addr=stack(old,'audio')
        guess=g[addr];truth=np.tile(g,(4,1))
        # Negatif kontrol. İşitilen bir sesle getirilen iz yine kendi adresini işaret eder.
        a_new=stack(new,'audio')
        agreement=((g[a_new]@g.T).argmax(1)==a_new)
        part={'old_accepted':int((one(stack(old,'single'))>one_cut).sum()),
              'old_address':int((addr==np.tile(I,4)).sum()),
              'old_exact_trace':int((guess==truth).all(1).sum()),
              'correct_bits':int((guess==truth).sum()),'bits':int(truth.size),
              'shuffled_bits':int((g[rot[addr]]==truth).sum()),
              'new_accept':int((one(stack(new,'single'))>one_cut).sum()),
              'new_self_confirmation_ungated':int(agreement.sum())}
        masks={'none':[],'all':[],'small_gap':[],'learned':[]}
        # Önce yalnız sesten seç. İki duyulu karar bu seçimi değiştiremez.
        for r in range(4):
            cues=stack([item for item in q if item['rep']==r],'single')
            ids=rng.permutation(160)
            for name,rank in [('small_gap',-cues[:,4]),('learned',gain(cues))]:
                take=ids[np.argsort(-rank[ids],kind='stable')[:40]]
                masks[name].append(np.isin(np.arange(160),take))
            masks['none'].append(np.zeros(160,bool));masks['all'].append(np.ones(160,bool))
        first,plus,ma,mb=decisions(q,one,one_cut,both,both_cut)
        oldmask=np.tile(np.arange(160)<80,4)
        def grade(take):
            correct=np.where(take,plus,first);accept=np.where(take,mb,ma)
            return dict(requests=int(take.sum()),total=int(correct.sum()),
                old_correct=int((correct&oldmask).sum()),old_wrong=int((~correct&accept&oldmask).sum()),
                new_accepted=int((accept&~oldmask).sum()),fixed=int((take&plus&~first).sum()),
                spoiled=int((take&~plus&first).sum()))
        part['policies']={k:grade(np.concatenate(v)) for k,v in masks.items()}
        blind=[grade(np.concatenate([rng.permutation(160)<40 for _ in range(4)])) for _ in range(256)]
        part['random_mean']={k:rounded(np.mean([u[k] for u in blind])) for k in blind[0]}
        part['random_sd']=rounded(np.std([u['total'] for u in blind]))
        part['random_expected']=rounded(.75*first.sum()+.25*plus.sum())
        result[level]=part
    return result
def run():
    tr,parts=source()
    cal=fresh(parts)
    last=fresh(parts,cal)
    nets=thaw(freeze([train(x,y,4110+i) for i,(x,y) in enumerate(tr)]))
    raw=compact(nets,weighted(nets,tr,56))
    net=unpack(raw)
    assert compact(net,[p[-1] for p in net])==raw
    prev=gallery(net,cal)[0];buf,c,g=gallery(net,last)
    assert sha(raw)=='03d566cf29f2f1e8dc4c846d3f4ab88d1eeee738b65d0d6011cebe2fa11ff5d7'
    assert sha(prev)=='5b3cd1f39bbbfd9cef4a323bafc0f87b0bc3632a086c0dbc7a0a3c2c9c7974b6'
    past=groups(net,flat(parts['dev']),1)+groups(net,flat(parts['test']),4)
    tuning=groups(net,cal,4)
    models,cuts=learn(past,tuning)
    exam=groups(net,last,4)
    prior=compare(tuning,models,cuts)
    assert prior['normal']['BAG4']['right']==306 and prior['hard']['BAG4']['joint']==76
    return dict(T01=dict(model_sha=sha(raw),model_bytes=len(raw),prev_gallery_sha=sha(prev),
            gallery_bytes=len(buf),gallery_sha=sha(buf),concept_write=int((c==last['old','y']).sum()),
            calibration=prior),T08=dict(cut={k:rounded(v) for k,v in cuts.items()},
            scores=compare(exam,models,cuts),external_check='identical columns, reverse order'),
            T09=bridge(net,last,exam),T10=active(net,last,past,tuning,exam,models['process'],cuts['process']))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    args=p.parse_args()
    args.output.write_text(json.dumps(run(),ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf8')
