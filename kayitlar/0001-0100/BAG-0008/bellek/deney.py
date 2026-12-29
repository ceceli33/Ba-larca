"""BAG-0008 · Geçici etkinlik, olay bitişi ve ikinci karşılaşma."""
import argparse, importlib.util, json, os
from pathlib import Path
for k in ('MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('bag7',(HERE.parent/'onceki/degisim/deney.py'))
v7=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v7)
v6=v7.v6
N,T,SEEDS=1024,160,tuple(range(80621,80629))
# Yalnız bu içe aktarma örneğinde işlenen akışın sonu T. Dosya içeriği sabit.
v7.T=T
clock=np.arange(T)[None,:]
ids=np.arange(N)


def lag(z,w):
    return np.lib.stride_tricks.sliding_window_view(np.pad(z,((0,0),(w-1,0))),w,axis=1)[:,:,::-1]


def fields(e,noise,k):
    # e = aday lehine toplam oy eksi A lehine toplam oy.
    x=lag(e,8)
    n=lag(noise,8)
    return np.concatenate((x,n,np.broadcast_to(k[:,None,None],x.shape[:2]+(1,)),
                           x[:,:,:4].mean(2,keepdims=True),x.mean(2,keepdims=True),
                           e[:,:,None]*n.mean(2,keepdims=True)),2).astype(float)


def teaching(seed,n,train=True):
    r=np.random.default_rng(seed)
    count=r.choice([1,2,2,2,4] if train else [2],n)
    noise=r.uniform(.02,.16,n)
    end=r.integers(14,47,n)
    active=np.arange(64)[None,:]<end[:,None]
    flip=r.binomial(count[:,None],noise[:,None],size=(n,64))
    nuisance=r.binomial(64-count[:,None],noise[:,None],size=(n,64))
    vote=(count[:,None]-2*flip)*(2*active.astype(int)-1)
    cue=fields(vote,nuisance,count)
    if not train:
        return cue,vote,end
    # Geçmişteki olayın bitiş çevresi ve ayrıca rastgele anlar.
    position=np.c_[end[:,None]+np.arange(-4,4),r.integers(8,64,(n,8))]
    rows=np.arange(n)[:,None]
    return cue[rows,position].reshape(-1,20),active[rows,position].astype(float).ravel()


def simple(vote,w):
    return lag(vote,w).sum(2)>0


def tie_rule(vote):
    # Son örnek kararsızsa önceki üç ölçümle tamamla.
    return np.where(vote==0,simple(vote,4),vote>0)


def train():
    x,y=teaching(80601,3072)
    model=v6.fit(x,y)
    mixed=v6.fit(x,np.random.default_rng(80602).permutation(y))
    cue,vote,end=teaching(80603,1024,False)
    def validation(pred):
        return int((pred[ids,end-1] & ~pred[ids,end]).sum())
    score={w:validation(simple(vote,w)) for w in range(1,6)}
    width=max(score,key=score.get)
    out={'pencere':width,'kural':score,'ag':validation(model(cue)>.5),
         'esitlik':validation(tie_rule(vote)),'karisik':validation(mixed(cue)>.5),'egitim_satiri':len(y)}
    return model,mixed,width,out


def world(rate):
    streams=tuple(np.concatenate(z) for z in zip(*(v6.sample(128,s) for s in SEEDS)))
    a,start,ranks,u=streams
    r=np.random.default_rng(80641)
    extra=r.random((N,T-u.shape[1],64),dtype=np.float32)
    fail=np.concatenate((u,extra),axis=1)<rate
    other=r.random(fail.shape,dtype=np.float32)<rate
    gap=r.integers(12,29,N)
    return a,start,ranks,fail,other,gap


def make(env,duration,repeat):
    a,start,ranks,fail,other,gap=env
    delta=ranks<2
    peer=delta if repeat in ('B','ortak') else (ranks==0)|(ranks==2)
    end=start+duration
    back=end+gap
    one=(clock>=start[:,None]) & (clock<end[:,None])
    two=(clock>=back[:,None]) & (clock<back[:,None]+32) & (repeat!='yok')
    if repeat=='ortak':
        # Dünyada yalnız A var, iki duyargaya da aynı yönlü sapma ekleniyor.
        defect=(one|two)[:,:,None] & delta[:,None]
        template=a[:,None] ^ defect
    else:
        template=a[:,None] ^ (one[:,:,None]&delta[:,None]) ^ (two[:,:,None]&peer[:,None])
    x=template^fail
    # Simülatörün temiz durumu yalnızca bu tarafta kalır.
    def sensor(name,rows,ts):
        assert np.all((ts>=0)&(ts<T))
        if name=='kopya':return x[rows,ts]
        return template[rows,ts]^other[rows,ts]
    return x,sensor,(a,a^delta,start,end,back)


def earliest(mask):
    return np.where(mask.any(1),mask.argmax(1),T)


def prepare(x,a,sensor,alarm,cut):
    f,_=v6.features(x,a)
    fire=earliest(np.round(alarm(f),10)>cut)
    # Önceki deneydeki tüm onay kolları için aynı üç zaman hesaplanır.
    # Yalnız bir ikincil okuma dizisi kullanılır.
    cache=[]
    def get(name,row,ts):
        assert np.all((ts>=fire[row]+6)&(ts<=fire[row]+8))
        if name=='kopya':return x[row,ts]
        if not cache:cache.append(sensor(name,row,ts))
        return cache[0]
    entry,old,b,cost=v7.decide(x,a,fire,get)['bagimsiz']
    diff=x ^ a[:,None]
    bits=a^b
    k=bits.sum(1)
    matches=(diff & bits[:,None]).sum(2)
    vote=2*matches-k[:,None]
    nuisance=diff.sum(2)-matches
    cnt=v6.counts(diff.cumsum(1,dtype=np.uint8),8)
    equal=((cnt>4)==bits[:,None]).all(2) & (k[:,None]>0)
    return entry,old,b,cost,vote,fields(vote,nuisance,k),equal


def route(pred,entry,old,equal,legacy=False,withdraw=None):
    available=clock>=entry[:,None]
    if legacy:
        commit=old
        close=np.where(old<T,T,np.minimum(entry+16,T))
        available &= (clock<close[:,None]) | (clock>=commit[:,None])
    else:
        # Geçici etkinliği ardışık üç A çıkışında geri al.
        if withdraw is None: withdraw=pred
        close=earliest(lag(((withdraw==0)&available).astype(int),3).sum(2)==3)
        # Adayın tüm sekiz gözlemi geri alıştan sonra gelmeli.
        commit=earliest(equal & (clock>=close[:,None]+8))
        available &= (clock<close[:,None]) | (clock>=commit[:,None])
        assert ((commit>=close+8)|(commit==T)).all()
    return np.where(available,pred,0),close,commit


def n(mask):
    return int(mask.sum())


def grade(traj,entry,b,truth,repeat,duration):
    a,actual,start,end,back=truth
    output,close,commit=traj
    exact=(b==actual).all(1)
    wrote=commit<T
    row=dict(yazma=n(wrote),yazma_tohum=v7.blocks(wrote),geri_alis=n(close<T))
    if repeat=='ortak':
        # Gerçekte A tüm akışta sabit. B'yi doğru saymak anlamsız olur.
        row.update(yanlis_kalici=n(wrote),yanlis_B_akisi=n((output==1).any(1)),
                   yanlis_B_adimi=n(output==1),ret=n(output==-1))
        return row
    if not duration:return row
    def hit_b(t):
        return (output[ids,t]==1)&exact
    def hit_a(t):
        return output[ids,t]==0
    last=hit_b(end-1)
    ok_a=hit_a(end)
    both=last&ok_a
    after=output[ids[:,None],end[:,None]+np.arange(8)]==0
    lat=np.where(after.any(1),after.argmax(1)+1,9)
    stable=(clock>=np.maximum(start+15,entry)[:,None]) & (clock<end[:,None])
    right_window=(commit>=start)&(commit<end)&exact
    row.update(B16=n(hit_b(start+15)),Bson=n(last),A1=n(ok_a),A2=n(hit_a(end+1)),
               A4=n(hit_a(end+3)),A8=n(hit_a(end+7)),Bson_A1=n(both),Bson_A1_tohum=v7.blocks(both),
               Bson_A8=n(last&hit_a(end+7)),kalici_cift=n(last&hit_a(end+7)&right_window),
               ilk_olayda_tam=n(right_window),A_gecikme_9=round(float(lat.mean()),5),
               erken_A=n((stable&(output==0)).any(1)),erken_geri_alis=n(close<end),
               ayri_an=n(stable),A_sayisi_B_icinde=n(stable&(output==0)),
               ret_B_icinde=n(stable&(output==-1)))
    if repeat!='yok':
        right=exact&(commit>=back)&(commit<back+32)
        row.update(ikinci_oncesi=n(commit<back),ikinci_sirasinda=n((commit>=back)&(commit<back+32)),
                   ikinci_sonrasi=n(wrote&(commit>=back+32)),
                   eski_aday_ikinci_16=n(hit_b(back+15)),eski_aday_ikinci_son=n(hit_b(back+31)),
                   ikinci_A8=n(hit_a(back+39)))
        if repeat=='B':
            row.update(ikinci_tam_yazma=n(right),ikinci_tam_gecikme=round(float((commit-back+1)[right].mean()),5) if right.any() else None,
                       ikinci_kalici_cift=n(right&hit_b(back+31)&hit_a(back+39)),
                       ikinci_cift=n(hit_b(back+31)&hit_a(back+39)),
                       ikinci_sona_kadar_tam=n((commit<back+32)&exact))
    return row


def stream_check(x, a, entry, b, model, expected):
    """İlk sonuçlar sonrası ek kontrol. Adayı ancak açılışında gör."""
    count=32
    buf=np.zeros((count,8,64),bool)
    row=np.arange(count)
    original=a[:count]
    trace=original.copy()
    stop=np.full(count,T)
    write=np.full(count,T)
    run=np.zeros(count,int)
    for t in range(T):
        buf[:,t%8]=x[:count,t]^original
        new=entry[:count]==t
        trace[new]=b[:count][new]
        mask=trace^original
        v=buf[:,(t-np.arange(8))%8]
        total=mask.sum(1)
        support=(v&mask[:,None]).sum(2)
        d=2*support-total[:,None]
        q=v.sum(2)-support
        z=np.c_[d,q,total,d[:,:4].mean(1),d.mean(1),d[:,0]*q.mean(1)]
        # Özellikler etkinlikten önce hiçbir karar üretemez.
        reading=model(z)>.5
        run=np.where((t>=entry[:count]) & ~reading,run+1,0)
        stop[(run==3)&(stop==T)]=t
        duplicate=((v.sum(1)>4)==mask).all(1)
        write[(write==T)&(t>=stop+8)&duplicate]=t
        active=(t>=entry[:count]) & ((t<stop)|(t>=write))
        assert np.array_equal(reading&active,expected[0][:count,t])
    assert np.array_equal(stop,expected[1][:count])
    assert np.array_equal(write,expected[2][:count])
    return count


def run():
    if not __debug__:raise RuntimeError("Denetimleri etkin bırakın")
    model,mixed,width,validation=train()
    alarm=v6.train()['ag']
    cut=json.loads((v7.OLD/'sonuc.json').read_text())['gelistirme']['ag']['esik']
    results={'tohumlar':SEEDS,'n':N,'ufuk':T,'ayar':validation,'esik':cut,'kosul':{}}
    streams=0
    for pct in (5,12):
        env=world(pct/100)
        rows=results['kosul'][str(pct)]={}
        reference={}
        traces={}
        for duration,repeat in [(48,'yok'),(32,'yok'),(30,'yok'),(28,'yok'),(0,'yok'),
                                (30,'B'),(30,'C'),(30,'ortak'),(48,'B')]:
            x,sensor,truth=make(env,duration,repeat)
            a,_,start,end,back=truth
            entry,old,b,cost,vote,cue,equal=prepare(x,a,sensor,alarm,cut)
            m=model(cue)>.5
            sum4=lag(vote,4).sum(2)
            fourth=np.where(sum4==0,-1,(sum4>0).astype(int))
            policies={'eski':(fourth,True),'dort':(fourth,False),'anlik':(simple(vote,1),False),
                      'kural':(simple(vote,width),False),'ag':(m,False),'karisik':(mixed(cue)>.5,False)}
            policies.update(esitlik=(tie_rule(vote),False),ayrik=(m,False),ayrik_kural=(tie_rule(vote),False))
            report=rows[f'{duration}_{repeat}']={'aday':n(entry<T),'ek_olcum':n(cost)}
            for name,(pred,legacy) in policies.items():
                state=route(pred,entry,old,equal,legacy, fourth if name.startswith('ayrik') else None)
                if name=='ag' and (duration,repeat) in ((32,'yok'),(30,'B'),(30,'C')):
                    streams+=stream_check(x,a,entry,b,model,state)
                report[name]=grade(state,entry,b,truth,repeat,duration)
                if (duration,repeat)==(48,'yok'):
                    reference[name]={}
                else:
                    base,limit=(('48_yok',end) if repeat=='yok' else (f'{duration}_yok',back))
                    if repeat=='ortak':base,limit='30_B',np.full(N,T)
                    if name=='eski':
                        earlier,trace=traces[base]
                        assert np.array_equal(np.minimum(earlier,limit),np.minimum(entry,limit))
                        assert np.array_equal(trace[entry<limit],b[entry<limit])
                    before=clock<limit[:,None]
                    prior=reference[name][base]
                    assert np.array_equal(prior[0][before],state[0][before])
                    for j in (1,2):
                        assert np.array_equal(np.minimum(prior[j],limit),np.minimum(state[j],limit))
                reference[name][f'{duration}_{repeat}']=state
            traces[f'{duration}_{repeat}']=entry,b
            assert np.all(cost<=3)
            if repeat=='ortak':
                for name in policies:
                    assert report[name]['yazma']==rows['30_B'][name]['yazma']
    results['ek_kollar']=['esitlik','ayrik','ayrik_kural']
    results['denetim']={'ayni_on_ek':True,'ortak_kusur_ayni':True,'ek_olcum_ust':3,'adim_adim':streams}
    return results

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    p.parse_args().output.write_text(json.dumps(run(),sort_keys=True,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
