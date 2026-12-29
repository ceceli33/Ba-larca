"""BAG-0009, T08–09. Geçici erişim sırasında eylemin sonucunu ölç."""
import argparse,importlib.util,json,os
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('bag8',HERE.parent/'onceki/bellek/deney.py')
v8=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v8)
v6=v8.v6
N,T=v8.N,v8.T
SEEDS=tuple(range(90621,90629))
idx=np.arange(N)
KINDS=('yarar','dalga','tek_ariza','kopya','ortak_ariza','zayif','yakin_kopya','hassas')


def trials(seed,n):
    r=np.random.default_rng(seed)
    shape=(n,8)
    need,act,wind=[r.choice([-1.,1.],shape) for j in range(3)]
    shared=r.normal(0,.42,shape)
    errors=r.normal(0,.80,(2,n,8))
    return need,act,wind,shared,errors


def exchange(bundle,kind,live=1.):
    """Simülatör tarafı. Ortak kusurda temel etki yok, göstergeler sapıyor."""
    need,act,wind,shared,errors=bundle
    align=need*act
    fault=(align-wind)*live
    true=wind+shared
    if kind=='hassas':errors=errors*.125
    if kind in ('yarar','hassas'):true=true+fault
    elif kind=='zayif':true=true+(.55*align-wind)*live
    meter1=true+errors[0]
    meter2=true+errors[1]
    if kind in ('tek_ariza','ortak_ariza','kopya','yakin_kopya'):meter1=wind+shared+fault+errors[0]
    if kind=='ortak_ariza':meter2=wind+shared+fault+errors[1]
    if kind=='kopya':meter2=meter1.copy()
    if kind=='yakin_kopya':meter2=meter1+.02*errors[1]
    return np.stack((need,act,meter1,meter2),axis=-1)


def design(seed,n):
    # Geçmiş örnekler. Sonraki eylemler ihtiyaca uygun seçilir.
    observed=np.concatenate([exchange(trials(seed+j,n),c) for j,c in enumerate(KINDS[:3])])
    r=np.random.default_rng(seed+3)
    response=r.choice([-1.,1.],(3*n,32))
    response[:n]=1.
    response+=r.normal(0,.42,response.shape)
    y=(response.mean(1)>.5).astype(float)
    return observed,y


def evidence(x,blind=False):
    need,action,p,q=x.transpose(2,0,1)
    link=np.ones_like(need) if blind else need*action
    return p*link,q*link


def vector(x,blind=False):
    a,b=evidence(x,blind)
    # Dört ölçümde giriş boyutunu iki zaman kopyasıyla sabit tut.
    # İki kopya ikinci bir duyarga gibi değerlendirilmez.
    times=8//a.shape[1]
    return np.c_[np.tile(a,(1,times)),np.tile(b,(1,times)),a.mean(1),b.mean(1),
                 a.std(1),b.std(1)]


def cuts(s,n,alpha):
    # Sonraki seçim sıkı '>' ile. İki ayrı olumsuz koşulu ayrı kısıtla.
    return max(float(np.sort(s[j*n:(j+1)*n])[-1-int(n*alpha)]) for j in (1,2))


def likelihood(z):
    # Deneyciye açık gürültü parametreleri. Gerçek olay türü yok.
    a,b=evidence(z)
    variance=.42**2+.80**2
    covariance=.42**2
    def log_density(x,y):
        return -.5*(variance*(x*x+y*y)-2*covariance*x*y)/(variance**2-covariance**2)
    pos=log_density(a-1,b-1)
    chance=np.logaddexp(pos,log_density(a+1,b+1))-np.log(2.)
    glitch=np.logaddexp(pos,log_density(a-1,b+1))-np.log(2.)
    return pos.sum(1)-np.logaddexp(chance.sum(1),glitch.sum(1))+np.log(2.)


def train():
    x,y=design(90601,4096)
    d,_=design(90611,2048)
    out={}
    models={}
    for size in [4,8]:
        f=v6.fit(vector(x[:,:size]),y)
        models['ag'+str(size)]=lambda z,f=f:f(vector(z))
    ctrl=v6.fit(vector(x),np.random.default_rng(90608).permutation(y))
    blind=v6.fit(vector(x,True),y)
    models.update(karisik=lambda z:ctrl(vector(z)),bag_yok=lambda z:blind(vector(z,True)),
                  alt_ortalama=lambda z:np.minimum(*[u.mean(1) for u in evidence(z)]),
                  bir_olcer=lambda z:evidence(z)[0].mean(1))
    models['olabilirlik']=likelihood
    models['kopya_kontrol']=lambda z: np.where(np.any(z[:,:,2]!=z[:,:,3],1),models['ag8'](z),-1.)
    def difference(z):return np.sqrt(np.mean((z[:,:,2]-z[:,:,3])**2,1))
    floor=float(np.quantile(difference(d[:2048]),.01))
    models['fark_kontrol']=lambda z:np.where(difference(z)>=floor,models['ag8'](z),-1.)
    out['fark_alti']=round(floor,8)
    table={}
    for name,fn in models.items():
        z=fn(d[:,:4] if name=='ag4' else d)
        cut=table['ag8'] if name=='fark_kontrol' else cuts(z,2048,.05)
        table[name]=cut
        accepted=(z>cut).reshape(3,-1).sum(1)
        assert np.all(accepted[1:]<=102)
        out[name]=dict(esik=round(cut,8),sayim=accepted.tolist())
    s4=models['ag4'](d[:,:4])
    s8=models['ag8'](d)
    hi=cuts(s4,2048,.01)
    lo=min(hi,float(np.quantile(s4[:2048],.03)))
    last=cuts(s8,2048,.04)
    table.update(hi=hi,lo=lo,last=last)
    choose=(s4>hi)|((s4<=hi)&(s4>lo)&(s8>last))
    accepted=choose.reshape(3,-1).sum(1)
    assert np.all(accepted[1:]<=102)
    out['secici']=dict(ust=round(hi,8),alt=round(lo,8),son=round(last,8),
                       sayim=accepted.tolist(),ikinci_dort=int(((s4<=hi)&(s4>lo)).sum()))
    out['gecmis_etkili']=int(y.sum())
    return models,table,out


def environment(rate,offset=0):
    streams=tuple(np.concatenate(z) for z in zip(*(v6.sample(128,s+offset) for s in SEEDS)))
    a,start,ranks,u=streams
    r=np.random.default_rng(90641+offset)
    more=r.random((N,T-u.shape[1],64),dtype=np.float32)
    error=np.concatenate((u,more),axis=1)<rate
    second=r.random(error.shape,dtype=np.float32)<rate
    return a,start,ranks,error,second,r.integers(12,29,N)


def history(env,duration,alarm,cut,reader):
    x,sensor,truth=v8.make(env,duration,'yok')
    a,actual,start,end,back=truth
    entry,old,b,cost,vote,cue,equal=v8.prepare(x,a,sensor,alarm,cut)
    earlier=v8.route(reader(cue)>.5,entry,old,equal)
    previous=earlier[2]
    four=v8.lag(vote,4).sum(2)
    slow=np.where(four==0,-1,(four>0).astype(int))
    quick=reader(cue)>.5
    _,close,_=v8.route(quick,entry,old,equal,withdraw=slow)
    exact=(actual==b).all(1)
    result={'entry':entry,'old':old,'previous':previous,'close':close,'read':quick,
            'start':start,'end':end,'exact':exact,'cost':cost,'a':a,'b':b,'read8':earlier[0],
            'read7':v8.route(np.where(four==0,-1,(four>0).astype(int)),entry,old,equal,True)[0]}
    return result


def decide(entry,close,get,models,level,only_select=False):
    # Bu fonksiyon sınıfı, gerçek B'yi, bitiş anını ve sonucu önceden göremez.
    result={'hemen':(entry,np.zeros(N,int))}
    for name,fn in models.items():
        if only_select:break
        size=4 if name=='ag4' else 8
        ix=np.flatnonzero(entry+size<T)
        read=get(ix,0,size)
        keep=(fn(read)>level[name]) & (entry[ix]+size<close[ix])
        t=np.full(N,T)
        t[ix[keep]]=entry[ix[keep]]+size
        work=np.zeros(N,int)
        work[ix]=size
        result[name]=(t,work)
    t=np.full(N,T)
    work=np.zeros(N,int)
    ix=np.flatnonzero(entry+4<T)
    first=get(ix,0,4)
    s=models['ag4'](first)
    work[ix]=4
    early=(entry[ix]+4<close[ix])&(s>level['hi'])
    t[ix[early]]=entry[ix[early]]+4
    wait=(entry[ix]+4<close[ix])&(s>level['lo'])&(s<=level['hi'])&(entry[ix]+8<T)
    more=ix[wait]
    if len(more):
        combined=np.concatenate((first[wait],get(more,4,8)),axis=1)
        work[more]=8
        last=(entry[more]+8<close[more])&(models['ag8'](combined)>level['last'])
        t[more[last]]=entry[more[last]]+8
    result['secici']=(t,work)
    return result


def count(mask):
    return int(mask.sum())


def grade(hist,commit,work,useful,name):
    a,b=hist['a'],hist['b']
    start,end,exact=hist['start'],hist['end'],hist['exact']
    entry,close=hist['entry'],hist['close']
    assert np.all(commit>=entry)
    saved=commit<T
    raw=np.packbits(np.stack((a,np.where(saved[:,None],b,a)),axis=1),axis=2)
    assert raw.nbytes==16*N
    stamps=np.unpackbits(raw,axis=2).astype(bool)
    assert np.array_equal(stamps[:,0],a)
    assert np.array_equal(stamps[:,1][saved],b[saved])
    timely=saved&(commit>=start)&(commit<end)&exact
    right=timely & useful
    when=(commit-start+1)[right]
    def reading(at):
        if name=='tekrar':return hist['read8'][idx,at]
        if name=='gecikmeli':return hist['read7'][idx,at]
        active=(entry<=at)&((at<close)|(commit<=at))
        return active&hist['read'][idx,at]
    mid=(reading(start+15)==1)&exact
    late=(reading(end-1)==1)&exact
    a8=reading(end+7)==0
    return dict(yazma=count(saved),dogru_kayit=count(right),yanlis_yazma=count(saved&~right),
                kacirma=count(~right) if useful else 0,kalici_cift=count(right&late&a8),
                B16=count(mid),Bson=count(late),A8=count(a8),
                gecikme=round(float(when.mean()),5) if when.size else None,
                eylem=count(work),dortte_bitir=count(work==4),sekizde_bitir=count(work==8),
                yazma_tohum=v8.v7.blocks(saved),dogru_tohum=v8.v7.blocks(right))


def run():
    if not __debug__:raise RuntimeError('Python denetimleri kapalı')
    models,level,cal=train()
    alarm=v6.train()['ag']
    threshold=json.loads((v8.v7.OLD/'sonuc.json').read_text())['gelistirme']['ag']['esik']
    reader=v6.fit(*v8.teaching(80601,3072))
    result=dict(n=N,tohumlar=SEEDS,ek_tohum=90641,eylem_tohum=90644,egitim=90601,ayar=90611,
                esik=cal,kosul={})
    result['ek_tohumlar']=[s+100 for s in SEEDS]
    result['ek2_tohumlar']=[s+200 for s in SEEDS]
    for pct,offset in [(5,0),(12,0),(5,100),(5,200)]:
        env=environment(pct/100,offset)
        exp=trials(90644+offset,N)
        rows=result['kosul'][str(pct) if not offset else {100:'5_ek',200:'5_ek2'}[offset]]={}
        ref={}
        for duration in ((32,) if offset else (48,32,30,28)):
            hist=history(env,duration,alarm,threshold,reader)
            entry=hist['entry']
            end,start=hist['end'],hist['start']
            slots=entry[:,None]+np.arange(1,9)
            live=(slots>=start[:,None])&(slots<end[:,None])
            row=rows[str(duration)]=dict(aday=count(entry<T),ek_duyarga=count(hist['cost']))
            for kind in KINDS:
                observed=exchange(exp,kind,live)
                def get(ix,lo,hi):
                    assert np.all(entry[ix]+hi<T)
                    return observed[ix,lo:hi]
                actions=decide(entry,hist['close'],get,models,level)
                if duration==32:
                    saved,work=actions['secici']
                    stop=np.flatnonzero(work==4)
                    redraw=observed.copy()
                    redraw[stop,4:]=np.nan
                    def restricted(ix,lo,hi):
                        chunk=redraw[ix,lo:hi]
                        assert np.all(np.isfinite(chunk))
                        return chunk
                    # Yalnız seçici kolu kısıtlı gözlemlerle yinele.
                    ret=decide(entry,hist['close'],restricted,models,level,only_select=True)
                    assert np.array_equal(ret['secici'],(saved,work))
                actions.update(gecikmeli=(hist['old'],np.zeros(N,int)),
                               tekrar=(hist['previous'],np.zeros(N,int)))
                if kind=='yarar':
                    pos=observed,actions
                if kind=='ortak_ariza':
                    assert np.array_equal(observed,pos[0])
                    for k in actions:
                        assert np.array_equal(actions[k],pos[1][k])
                if kind=='kopya':
                    assert np.array_equal(observed[:,:,2],observed[:,:,3])
                    assert (actions['kopya_kontrol'][0]==T).all()
                if duration==48 or offset:ref[kind]=actions
                else:
                    for name,(commit,work) in actions.items():
                        base=ref[kind][name][0]
                        assert np.array_equal(np.minimum(commit,end),np.minimum(base,end))
                row[kind]={name:grade(hist,c,w,kind in ('yarar','zayif','hassas'),name)
                           for name,(c,w) in actions.items()}
    result['kontrol']=dict(ortak_ayni=True,kopya_ayni=True,es_on_ek=True,secili_okuma_32=True)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    p.parse_args().output.write_text(json.dumps(run(),sort_keys=True,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
