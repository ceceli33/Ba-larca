"""BAG-0010 T07–08 · Gecikmeli sonuç, geçici kullanım ve geri alma."""
import os, argparse, json, importlib.util
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('bag9',HERE.parent/'onceki/bellek/deney.py')
v9=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v9)
v8,v6=v9.v8,v9.v6
N,T=v9.N,v9.T
I=np.arange(N)
KINDS=('yarar','ortak_ariza','dalga')


def simulate(bundle,kind,live,err,uniform,share):
    """Aynı eylemlerin geç ölçülen gerçek etkisi. Yalnız ortam durumu kullanılır."""
    x=v9.exchange(bundle,kind,live)
    need,act,wind,common,_=bundle
    response=wind+common
    effect=(need*act-wind)*live
    if kind=='yarar':
        response=response+effect
    elif kind=='ortak_ariza':
        response=response+effect*(uniform<share)
    return x,response+err


def sample(seed,n):
    rng=np.random.default_rng(seed+8)
    pair=[simulate(v9.trials(seed+i,n),kind,1.,
                   rng.normal(0,.55,(n,8)),rng.random((n,8)),0.) for i,kind in enumerate(KINDS)]
    # Gerçekleşmiş ayrı takip denemeleri yalnız geçmiş ağ eğitiminde.
    future=rng.choice([-1.,1.],(3*n,32))
    future[:n]=1.
    future+=rng.normal(0,.42,future.shape)
    return (np.concatenate([v[0] for v in pair]),np.concatenate([v[1] for v in pair]),
            (future.mean(1)>.5).astype(float))


def measures(x,late):
    a,b=v9.evidence(x)
    z=x[:,:,0]*x[:,:,1]*late
    return (a+b)/2,z


def inputs(x,late):
    avg,z=measures(x,late)
    rep=8//z.shape[1]
    return np.c_[np.tile(avg,(1,rep)),np.tile(z,(1,rep)),avg.mean(1),z.mean(1),
                 z.std(1),(avg-z).std(1)]


def likelihood(x,late):
    # İlk iki ölçerde +1 beklenirken, ortak fiziksel dalgalanmayı koşulla.
    # Geç ölçümün kendi gürültüsü bağımsız. Yanılma, eş olasılıklı ±1.
    avg,z=measures(x,late)
    g=.42**2/(.80**2+2*.42**2)
    residual=z-2*g*(avg-1)
    variance=.55**2+g*.80**2
    return np.sum(np.log(2.)-np.logaddexp(0.,-2*residual/variance),axis=1)


def train(first,threshold):
    x,z,y=sample(100601,4096)
    c,h,_=sample(100611,2048)
    f={}
    for width in (4,8):
        f[width]=v6.fit(inputs(x[:,:width],z[:,:width]),y)
    rng=np.random.default_rng(100604)
    mixed=v6.fit(inputs(x,z),rng.permutation(y))
    model={'ag':lambda o,r:f[o.shape[1]](inputs(o,r)),
           'ortalama':lambda o,r:measures(o,r)[1].mean(1),
           'olabilirlik':likelihood,
           'karisik':lambda o,r:mixed(inputs(o,r))}
    def eligible(mode):
        s8=first['ag8'](c)
        if mode=='ag8':return 8*(s8>threshold['ag8']).astype(int)
        s4=first['ag4'](c[:,:4])
        return np.where(s4>threshold['hi'],4,
                        8*((s4>threshold['lo'])&(s8>threshold['last'])).astype(int))
    levels,stats={},{}
    for branch in ('ag8','secici'):
        w=eligible(branch)
        levels[branch],stats[branch]={},{}
        for name,fn in model.items():
            if branch=='secici' and name=='karisik':continue
            scores=np.full(len(w),-np.inf)
            for size in (4,8):
                ix=np.flatnonzero(w==size)
                if len(ix):scores[ix]=fn(c[ix,:size],h[ix,:size])
            t=v9.cuts(scores,2048,.05)
            tally=(scores>t).reshape(3,-1).sum(1)
            assert np.all(tally[1:]<=102) and np.isfinite(t)
            levels[branch][name]=t
            stats[branch][name]={'esik':round(t,9),'sayim':tally.tolist()}
    # Sonuç paketinin ilk yarısı için ek karar. İlk kapıda hep sekiz eylem.
    requested=eligible('ag8')>0
    test4=np.where(requested,model['ag'](c[:,:4],h[:,:4]),-np.inf)
    test8=np.where(requested,model['ag'](c,h),-np.inf)
    hi=v9.cuts(test4,2048,.01)
    lo=min(hi,np.quantile(test4[:2048][requested[:2048]],.01))
    last=v9.cuts(test8,2048,.04)
    four=v9.cuts(test4,2048,.05)
    out=(test4>hi)|((test4<=hi)&(test4>lo)&(test8>last))
    assert max(out.reshape(3,-1).sum(1)[1:])<=102
    stats['ek']={'ilk':float(hi),'alt':float(lo),'son':float(last),'tek':float(four),
                 'sayim':out.reshape(3,-1).sum(1).tolist()}
    stats['gecmis_olumlu']=int(y.sum())
    return model,levels,stats


def delayed_policy(gate,work,x,response,delay,limit,fn,t):
    # Öneriden sonraki yanıtı yalnızca gerçekten istendiyse ve vaktinde geldiyse aç.
    ask=gate<T
    arrival=np.where(ask,np.minimum(gate+delay,T),T)
    deadline=np.minimum(gate+limit,T)
    resolve=np.minimum(arrival,deadline)
    seen=ask&(arrival<T)&(arrival<=deadline)
    accepted=np.zeros(N,bool)
    for size in (4,8):
        take=np.flatnonzero(seen&(work==size))
        if not len(take):continue
        trial=x[take,:size]
        receipt=response[take,:size]
        assert np.isfinite(receipt).all() and np.isfinite(trial).all()
        accepted[take]=fn(trial,receipt)>t
    assert np.all(~accepted|seen)
    return accepted,resolve,seen


def num(x):return int(np.sum(x))


def trace_count(lookup,begin,end):
    return np.maximum(0,lookup[I,end]-lookup[I,begin])


def score(hist,gate,work,decision,policy,useful):
    accept,resolution,seen=decision
    first=gate<T
    start,end=hist['start'],hist['end']
    good=hist['exact'] & useful
    if policy=='eski':
        accept=first
        resolution=gate
        seen=np.zeros(N,bool)
    instant=policy in ('eski','geri_al')
    writes=first if instant else accept
    rollback=writes&~accept
    write_at=np.where(writes,gate if instant else resolution,T)
    # Olumsuz kararda yeni kayıt kaldırılır. A hiçbir zaman üzerine yazılan yuva değildir.
    bank=np.packbits(np.stack([hist['a'],np.where(writes[:,None],hist['b'],hist['a'])],1),axis=2)
    assert bank.nbytes==16*N
    bank[rollback,1]=bank[rollback,0]
    unpacked=np.unpackbits(bank,axis=2).astype(bool)
    assert np.array_equal(unpacked[:,0],hist['a'])
    assert np.array_equal(unpacked[:,1],np.where(accept[:,None],hist['b'],hist['a']))
    correct=accept&good&(write_at>=start)&(write_at<end)
    accurate=accept&good
    wrong=accept&~good
    use_at=np.where(accept,resolution,T) if policy=='kilitli' else gate
    stop=np.where(accept,T,resolution)
    # Tekrar kullanılabilir öneri, ardından onay veya geri alma.
    until=np.minimum(end,stop)
    after=np.maximum(use_at,start)
    applications=trace_count(hist['cumulative'],after,until)
    unscreened=trace_count(hist['cumulative'],after,np.minimum(resolution,end))
    bad=~good
    early=hist['read'][I,end-1] & (use_at<end) & (stop>=end)
    # İlk kapının reddettiği aday, eski algılama işlevinde geçici okunabilir.
    # Burada kapı sonrası davranışa izin olup olmadığını sayıyoruz.
    after_return=end+7
    recall_a=~(hist['read'][I,after_return]&(use_at<=after_return)&(stop>after_return))
    saved_delay=(write_at-start+1)[correct]
    requested=first if policy!='eski' else np.zeros(N,bool)
    return dict(ilk_olumlu=num(first),eylem=num(work),istek=num(requested),
                istenen_deger=num(work[requested]),okunan_deger=num(work[seen]),
                yanit=num(seen),zaman_asimi=num(requested&~seen),
                bekleme_adimi=num((resolution-gate)[requested]),
                ilk_yazma=num(writes),geri_alma=num(rollback),
                geri_alinan_dogru_iz=num(rollback&good),geri_alinan_yanlis=num(rollback&bad),
                ilk_yanlis=num(writes&bad),yuva_islemi=num(writes)+num(rollback),
                son_yazma=num(accept),son_yanlis=num(wrong),tam_iz=num(accurate),
                zamaninda=num(correct),gec_tam=num(accurate&(write_at>=end)),
                erken_tam=num(accurate&(write_at<start)),kalici_cift=num(correct&early&recall_a),
                A8=num(recall_a),yararli_kullanim=num(applications[good]),
                bosa_kullanim=num(applications[bad]),onaysiz_yararli=num(unscreened[good]),
                onaysiz_bosa=num(unscreened[bad]),
                yazma_gecikme=round(float(saved_delay.mean()),5) if len(saved_delay) else None,
                kalici_tohum=v8.v7.blocks(accept),dogru_tohum=v8.v7.blocks(correct))


def timed_check(hist,gate,work,x,response,delay,limit,fn,t,reference):
    """Ek denetim. İlk sinyal ve geri bildirim adım adım gelir."""
    n=64
    wait=np.zeros(n,bool)
    write=np.zeros(n,bool)
    receipt=np.zeros(n,bool)
    settle=np.full(n,T)
    a=np.packbits(hist['a'][:n],axis=1)
    b=np.packbits(hist['b'][:n],axis=1)
    provisional=a.copy()
    deferred=a.copy()
    for step in range(T):
        trigger=gate[:n]==step
        wait[trigger]=True
        provisional[trigger]=b[trigger]
        done=wait & (gate[:n]+delay[:n]==step)
        for width in (4,8):
            ix=np.flatnonzero(done & (work[:n]==width))
            if len(ix):
                receipt[ix]=True
                write[ix]=fn(x[ix,:width],response[ix,:width])>t
        end=done|(wait&(step==gate[:n]+limit))
        settle[end]=step
        wait[end]=False
        provisional[end&~write]=a[end&~write]
        deferred[end&write]=b[end&write]
        assert np.array_equal(provisional[~wait],deferred[~wait])
    assert not wait.any()
    for actual,expected in zip((write,settle,receipt),reference):
        assert np.array_equal(actual,expected[:n])
    return n


def extra(hist,bundle,err,uniform,live,first,t0,model,t1,threshold):
    # Yeni örneklerde eski karar aşamasının eylem sayısı sabit sekiz.
    rows={}
    for label,kind,share in [('yarar','yarar',0.),('ortak','ortak_ariza',0.),
                             ('tam','ortak_ariza',1.),('yanlis_sira','yarar',0.)]:
        x,z=simulate(bundle,kind,live,err,uniform,share)
        if label=='yanlis_sira':z=np.roll(z,1,axis=1)
        if label=='yarar':
            true_x,true_z=x,z
        elif label=='tam':
            assert np.array_equal(true_x,x) and np.array_equal(true_z,z)
        gate,work=v9.decide(hist['entry'],hist['close'],lambda i,l,h:x[i,l:h],first,t0)['ag8']
        initial=np.flatnonzero(gate+4<T)
        fn=model['ag']
        s=np.full(N,-np.inf)
        s[initial]=fn(x[initial,:4],z[initial,:4])
        rows[label]={}
        for name in ('dort','sekiz','secerek','ikinci_yok'):
            arrive=np.zeros(N,int)
            arrive[initial]=4
            if name in ('dort','sekiz'):
                take=s>threshold['tek']
                if name=='sekiz':
                    arrive[initial]=8
                    take[initial]=fn(x[initial],z[initial])>t1['ag8']['ag']
                at=np.minimum(gate+4,T)
                wait=np.zeros(N,bool)
            else:
                take=s>threshold['ilk']
                wait=(s<=threshold['ilk'])&(s>threshold['alt'])&(gate+8<T)
                at=np.minimum(gate+4,T)
                at[wait]=np.minimum(gate[wait]+(8 if name=='secerek' else 12),T)
                if name=='secerek':
                    access=z.copy()
                    access[~wait,4:]=np.nan
                    if wait.any():
                        take[wait]=fn(x[wait],access[wait])>threshold['son']
                    arrive[wait]=8
            seen=(arrive>0)&~((name=='ikinci_yok')&wait)
            state=(take,at,seen)
            info=score(hist,gate,work,state,'acik',kind=='yarar')
            info.update(istenen_deger=int(arrive.sum()+(4*wait.sum() if name=='ikinci_yok' else 0)),
                        okunan_deger=int(arrive.sum()),ek_paket_istegi=int(wait.sum()),
                        yanit=int(seen.sum()), ilk_paket=len(initial))
            rows[label][name]=info
    return rows


def run():
    if not __debug__:raise RuntimeError('Denetimler açık olmalı')
    first,t0,_=v9.train()
    model,t1,stats=train(first,t0)
    alarm=v6.train()['ag']
    cut=json.loads((v8.v7.OLD/'sonuc.json').read_text())['gelistirme']['ag']['esik']
    reader=v6.fit(*v8.teaching(80601,3072))
    prior=json.loads((v9.HERE/'sonuc.json').read_text())['kosul']['5']['32']
    out={'ayar':stats,'n':N,'grup':{},'denetim':{}}
    replay=0
    groups=(('eski',0,5,32),('ana',10000,5,32),('yeni',10100,5,32),
            ('zor',10000,12,32),('uzun',10000,5,48),('ek',10200,5,32))
    for key,offset,pct,duration in groups:
        hist=v9.history(v9.environment(pct/100,offset),duration,alarm,cut,reader)
        hist['cumulative']=np.pad(hist['read'].cumsum(1),((0,0),(1,0)))
        bundle=v9.trials(90644+offset,N)
        action_time=hist['entry'][:,None]+np.arange(1,9)
        live=(action_time>=hist['start'][:,None])&(action_time<hist['end'][:,None])
        rng=np.random.default_rng(90645+offset)
        err=rng.normal(0,.55,(N,8))
        uniform=rng.random((N,8))
        if key=='ek':
            out['ek']=extra(hist,bundle,err,uniform,live,first,t0,model,t1,stats['ek'])
            out['ek_tohumlar']=[s+offset for s in v9.SEEDS]
            continue
        delays={'dort':np.full(N,4),'gec':np.full(N,16),'yok':np.full(N,T),
                'karisik':rng.choice([4,16,T],N,p=[.5,.25,.25])}
        group=out['grup'][key]={'tohum':[s+offset for s in v9.SEEDS],
                              'bit_hatasi':pct,'sure':duration,'ek_duyarga':num(hist['cost'])}
        worlds=[('yarar','yarar',0.),('ortak','ortak_ariza',0.),('dalga','dalga',0.),
                ('yarim','ortak_ariza',.5),('tam','ortak_ariza',1.),('kopya','ortak_ariza',0.)]
        identical={}
        for scenario,kind,share in worlds:
            x,z=simulate(bundle,kind,live,err,uniform,share)
            assert np.array_equal(x,v9.exchange(bundle,kind,live))
            if scenario=='kopya':z=x[:,:,2]
            if scenario=='yarar':true_x,true_z=x,z
            if scenario in ('ortak','yarim','tam','kopya'):assert np.array_equal(true_x,x)
            if scenario=='tam':assert np.array_equal(true_z,z)
            def get(ix,lo,hi):return x[ix,lo:hi]
            opts=v9.decide(hist['entry'],hist['close'],get,first,t0)
            obs=group[scenario]={}
            for branch in ('ag8','secici'):
                gate,work=opts[branch]
                if key=='eski' and scenario in ('yarar','ortak','dalga'):
                    result=v9.grade(hist,gate,work,kind=='yarar',branch)
                    assert result==prior[kind][branch]
                    out['denetim'][kind+'_'+branch]=[result['dogru_kayit'],result['yanlis_yazma']]
                report=obs[branch]={}
                for name,rate in t1[branch].items():
                    if name!='ag' and scenario not in ('yarar','ortak','dalga'):continue
                    for timing,limit in [('dort',12),('gec',12),('gec',20),('yok',12),('karisik',12)]:
                        if timing!='dort' and (name!='ag' or scenario not in ('yarar','ortak','tam')):continue
                        delay=delays[timing]
                        # Maskeleme yalnızca test düzeneğidir. Kapı kararı bunu görmez.
                        visible=((gate+delay<T)&(delay<=limit))[:,None]&(np.arange(8)<work[:,None])
                        receipt=np.where(visible,z,np.nan)
                        trial=np.where((np.arange(8)<work[:,None])[:,:,None],x,np.nan)
                        d=delayed_policy(gate,work,trial,receipt,delay,limit,model[name],rate)
                        if key=='ana' and name=='ag':
                            replay+=timed_check(hist,gate,work,x,z,delay,limit,model[name],rate,d)
                        handle=(name,branch,timing,limit)
                        if scenario=='yarar':identical[handle]=(gate,work,*d)
                        if scenario=='tam':
                            assert all(np.array_equal(v,w) for v,w in zip((gate,work,*d),identical[handle]))
                        if timing=='dort' and name=='ag':
                            report['eski']=score(hist,gate,work,d,'eski',kind=='yarar')
                        policies=('acik','kilitli','geri_al') if name=='ag' else ('acik',)
                        for pol in policies:
                            report[f'{name}_{timing}_{limit}_{pol}']=score(hist,gate,work,d,pol,kind=='yarar')
    assert out['denetim']['ortak_ariza_ag8']==[0,876]
    assert out['denetim']['yarar_ag8']==[873,3]
    out['denetim'].update(adim_adim=replay,ayni_gozlem=True,maske=True,kayit_bayt=16)
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    p.parse_args().output.write_text(json.dumps(run(),indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8')
