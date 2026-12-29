"""İlk sonuçlardan sonra eklenen duyarlılık denetimleri. Hiçbiri ana koşulun yerine geçmez."""
from deney import (np,HERE,Path,argparse,json,K,source,fresh,compact,weighted,freeze,thaw,train,
    unpack,flat,groups,fit,stack,select,KINDS,LEVELS,metrics,cutoff,bridge,active,rounded,gallery,signals)
def tie_test(net,d,rows):
    # Galerideki ses bağları bazen eşit. Permütasyon ikincil tablonun aynı anda tüm satırlarını taşır.
    y=d['old','y'];g=gallery(net,d)[2];rng=np.random.default_rng(51900)
    place=np.empty(K,int)
    for digit in range(10):place[y==digit]=rng.permutation(8)
    second=signals(net,d['old','normal',0])[1][2]
    links=g[:,56:]@np.where(second>=0,1,-1).T
    z={}
    for lev in LEVELS:
        idx=stack(select(rows,lev,['old']),'v').argmax(1)
        link=links[idx]
        eq=link==link.max(1,keepdims=True)
        correct=place[None,:]==np.tile(place,4)[:,None]
        counts=[]
        for _ in range(256):
            order=rng.permutation(K)
            counts.append(int((place[order[link[:,order].argmax(1)]]==np.tile(place,4)).sum()))
        z[lev]=dict(ambiguous=int((eq.sum(1)>1).sum()),
             reject_tie=int(((eq.sum(1)==1)&(correct&eq).any(1)).sum()),
             expected=rounded(((eq&correct).sum(1)/eq.sum(1)).sum()),ranges=[min(counts),max(counts)])
    return z
def uncertainty(past,tuning,test):
    """T10. En düşük güvenden farklı olarak, karar sınırına en yakın olanı incele."""
    from deney import single_ok,decisions
    hist=[r for r in past if r['tag'] in ('old','new')]
    one=fit(stack(hist,'single'),single_ok(hist),51021)
    threshold=cutoff([one(stack(select(tuning,'normal',['new']),'single'))])
    model=fit(stack(past,'x'),stack(past,'ok'),51800)
    def f(rows):return model(stack(rows,'x'))
    t=cutoff([f(select(tuning,'normal',[k])) for k in KINDS[1:]])
    out={}
    for lev in LEVELS:
        q=select(test,lev,['old','new'])
        first,plus,_,_=decisions(q,one,threshold,f,t)
        rng=np.random.default_rng(51023)
        pred=one(stack(q,'single'))
        masks=[]
        for _ in range(4):masks.append(rng.permutation(160))
        out[lev]={}
        for n,x in [('distance_05',abs(pred-.5)),('distance_cut',abs(pred-threshold))]:
            take=np.zeros(640,bool)
            for r,order in enumerate(masks):
                idx=r*160+order
                take[idx[np.argsort(x[idx],kind='stable')[:40]]]=True
            assert take.sum()==160
            out[lev][n]=int(np.where(take,plus,first).sum())
    return out

def run():
    tr,parts=source();cal=fresh(parts);last=fresh(parts,cal)
    nets=thaw(freeze([train(x,y,4110+i) for i,(x,y) in enumerate(tr)]))
    net=unpack(compact(nets,weighted(nets,tr,56)))
    past=groups(net,flat(parts['dev']),1)+groups(net,flat(parts['test']),4)
    tuning=groups(net,cal,4);test=groups(net,last,4)
    reverse={('old' if key[0]=='new' else 'new',*key[1:]):val for key,val in last.items()}
    alt=groups(net,reverse,4)
    out={'ties':tie_test(net,last,test),'roles_exchanged_T09':bridge(net,reverse,alt)}
    # İki benzerlik de yüksek ve aynı adresi işaret ediyor mu?
    def sim(rows):
        x=stack(rows,'x')
        return np.where(x[:,12]>0,np.minimum(x[:,8],x[:,10]),-1.)
    def gap(rows):
        x=stack(rows,'x')
        return np.where(x[:,12]>0,np.minimum(x[:,9],x[:,11]),-1.)
    def test_score(f):
        t=cutoff([f(select(tuning,'normal',[k])) for k in KINDS[1:]])
        result={}
        for name,set_ in [('standard',test),('exchanged',alt)]:
            z={}
            for level in LEVELS:
                data=select(set_,level)
                s=metrics(data,f(data),t)
                s.pop('brier') # Kurallar olasılık vermiyor.
                z[level]=s
            result[name]=z
        return result,t
    for name,fun in [('min_similarity',sim),('min_gap',gap)]:
        out[name]=test_score(fun)[0]
    out['uncertainty']=uncertainty(past,tuning,test)
    out['uncertainty_exchanged']=uncertainty(past,tuning,alt)
    out['seeds']={}
    for seed in range(51800,51805):
        pred=fit(stack(past,'x'),stack(past,'ok'),seed)
        def f(rows):return pred(stack(rows,'x'))
        result,t=test_score(f)
        for name,set_,d in [('standard',test,last),('exchanged',alt,reverse)]:
            act=active(net,d,past,tuning,set_,f,t)
            for level in LEVELS:
                p=act[level]
                result[name][level]['T10']=dict(total=p['policies']['learned']['total'],
                    random_expected=p['random_expected'],audio=p['policies']['none']['total'],
                    gap=p['policies']['small_gap']['total'],both=p['policies']['all']['total'])
        out['seeds'][seed]=result
    return out
if __name__=='__main__':
    par=argparse.ArgumentParser()
    par.add_argument('--output',type=Path,default=HERE/'denetim.json')
    par.parse_args().output.write_text(json.dumps(run(),ensure_ascii=False,sort_keys=True,indent=2)+'\n')
