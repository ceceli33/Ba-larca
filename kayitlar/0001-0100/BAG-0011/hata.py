"""BAG-0011 T02–T03. Eylem beklentisinin boşa çıktığını öğrenerek sezme.

Alarm, anının işe yaradığı iddiasına itirazdır. Bitlerin yanlışlığını
tespit etme ve içeriği düzeltme bu modülün görevi değildir. Karar sırasında
yalnız eski doğrulama puanı ile yeni yönlendirilmiş sonuçlar görülür.

Çalıştırmak için bu dizinde python -B hata.py komutunu kullanın.
out/hata_model.json içinde ağırlıklar ve ayarda dondurulan eşikler var.
out/hata.json içindeki etki_yanlis_alarm, yararlı kayıtların tamamında
verilen alarmı sayar. Bu sayı, tam_saglam_alarm ile yalniz_bit_sorunu_alarm
toplamıdır. AUC, rastgele bir etki hatasının rastgele bir yararlı kayıttan
daha kuşkulu sıralanma oranıdır. Eşitlikler yarım sayılır. Alarm düzeltme
veya kalıcı kayıt değişikliği anlamı taşımaz.

Her kayıt için sekiz farklı gözlem dizisi aynı 64 takip eyleminin hedefini
paylaşır. 4, 8 ve 16 eylemli kollar aynı dizinin ilk k değerini kullanır.
Karşılaştırılan yöntemlerde aynı yanlış alarm bütçesi ayrı ayrı uygulanır.
Sınamada bu bütçenin aşılması mümkündür. Her k için sinir ağı yeniden
eğitilir. Ağırlıklar 32 bit duyarlığa yuvarlanır. Sonuçların devamlı aynı
biçimde ölçülebildiği, olayın aynı kaldığı bir benzetim kullanılmıştır.
"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import json
from pathlib import Path
import numpy as np
from veri import load, feedback

OUT=Path(__file__).resolve().parent/'out'
WIDTHS=(4,8,16)
LIMIT=.05
FOLLOW=64
REPEATS=8
TESTS={'ana':110121,'yeni':110221,'kor':110321}
FEATURES=('onay_puani','ortalama','std','minimum','sifir_alti_payi')


def features(score,z):
    z=np.asarray(z,dtype=float)
    score=np.asarray(score,dtype=float)
    if z.ndim!=2 or z.shape[1] not in WIDTHS or score.shape!=(len(z),):
        raise ValueError('Beklenen şekil (N,), (N,4 / 8 / 16).')
    if not np.isfinite(z).all() or not np.isfinite(score).all():
        raise ValueError('Eksik geri bildirim ayrı ele alınmalı.')
    return np.c_[score,z.mean(1),z.std(1),z.min(1),(z<0).mean(1)]


def sigmoid(y):
    return 1/(1+np.exp(-np.clip(y,-40,40)))


def fit(x,y,seed):
    # 5 giriş, 8 tanh, lojistik çıkış. 57 öğrenilen sayı ve 10 ölçek.
    r=np.random.default_rng(seed)
    mu=x.mean(0)
    sd=np.maximum(x.std(0),1e-6)
    z=(x-mu)/sd
    w,b,u,c=pars=[r.normal(size=(5,8))/np.sqrt(5),np.zeros(8),
                  r.normal(size=8)/np.sqrt(8),np.zeros(1)]
    m,v=[[np.zeros_like(a) for a in pars] for _ in range(2)]
    step=0
    for _ in range(32):
        ids=r.permutation(len(y))
        for start in range(0,len(y),256):
            i=ids[start:start+256]
            h=np.tanh(z[i] @ w+b)
            err=(sigmoid(h @ u+c)-y[i])/len(i)
            g=err[:,None]*u*(1-h*h)
            step+=1
            for j,d in enumerate((z[i].T @ g,g.sum(0),h.T @ err,err.sum())):
                m[j]=.9*m[j]+.1*d
                v[j]=.999*v[j]+.001*d*d
                pars[j]-=.005*m[j]/(1-.9**step)/(np.sqrt(v[j]/(1-.999**step))+1e-8)
    return [a.astype('<f4').astype(float) for a in (mu,sd,*pars)]


def risk(net,x):
    mu,sd,w,b,u,c=net
    return sigmoid(np.tanh((x-mu)/sd @ w+b) @ u+c)


def threshold(s,y):
    # '>' ile ayar kümesinde %5 tavanı. Eşitlik tümüyle ihtiyatlı yönde.
    sound=np.sort(s[~y])
    cut=float(sound[-1-int(LIMIT*len(sound))])
    assert ((sound>cut).mean()<=LIMIT)
    return cut


def samples(name,base,repeats):
    # Eğitim hedefi gerçek sınıftan değil daha sonra yapılan ayrı
    # eylemlerden gelir. Aynı bellek için tek takip hedefi, yeni denemeler.
    d=load(name)
    z=np.vstack([feedback(d,base+j,n=16) for j in range(repeats)])
    future=feedback(d,base+50,n=FOLLOW)
    assert future.shape==(len(d['score']),FOLLOW)
    bad=future.mean(1)<=.5
    return np.tile(d['score'],repeats),z,np.tile(bad,repeats)


def train():
    score,z,y=samples('egitim',1110000,REPEATS)
    cal,q,t=samples('ayar',1110100,1)
    # Etiket kontrolünde tekrarların kendi aralarındaki bağı koru.
    shuffled=np.tile(np.random.default_rng(1110200).permutation(
        y[:len(y)//REPEATS]),REPEATS)
    model={'egitim_anisi':len(y)//REPEATS,'egitim_etki_hatasi':int(y.sum()//REPEATS),
           'egitim_satiri':len(y),'ayar_anisi':len(t),'ayar_etki_hatasi':int(t.sum()),
           'ayar_olcutu':LIMIT,'takip_eylemi':FOLLOW,'girdiler':FEATURES,
           'eski_esik':threshold(1-cal,t),'kollar':{}}
    for k in WIDTHS:
        x=features(score,z[:,:k]); a=features(cal,q[:,:k])
        branch=model['kollar'][str(k)]={'ortalama_esik':threshold(-a[:,1],t)}
        for name,target in [('ag',y),('karisik',shuffled)]:
            net=fit(x,target,1110300+k)
            branch[name]={'net':net,'esik':threshold(risk(net,a),t)}
    return model


def predict(model,score,z):
    """Yalnız gözlemler. Her satır için True, yarar iddiası şüpheli demek."""
    x=features(score,z)
    branch=model['kollar'][str(np.shape(z)[1])]['ag']
    return risk(branch['net'],x)>branch['esik']


def audit(s,cut,bad,broken):
    alarm=s>cut
    p=s[bad]
    n=np.sort(s[~bad])
    # Eşit puanlar yarım sayılır. Etki ile ilgili AUC.
    auc=np.mean((np.searchsorted(n,p,'left')+np.searchsorted(n,p,'right'))/(2*len(n)))
    return dict(esik=cut,etki_yakalandi=int((bad & alarm).sum()),
                etki_yanlis_alarm=int((~bad & alarm).sum()),
                yalniz_bit_sorunu_alarm=int((broken & ~bad & alarm).sum()),
                tam_saglam_alarm=int((~bad & ~broken & alarm).sum()),
                auc=round(float(auc),6))


def evaluate(model,name,seed):
    d=load(name)
    score=d['score']
    z=feedback(d,seed,n=16)
    bad=~d['useful']
    broken=(d['truth']!=d['b']).any(1)
    out={'kayit':len(score),'etki_hatasi':int(bad.sum()),
         'yalniz_bit_sorunu':int((broken & ~bad).sum()),
         'tam_saglam':int((~bad & ~broken).sum()),'tohum':seed,
         'eski_puan':audit(1-score,model['eski_esik'],bad,broken)}
    # Eşit eylem bütçesi ve eşit kalibrasyon kuralıyla karşılaştır.
    for k in WIDTHS:
        b=model['kollar'][str(k)]
        x=features(score,z[:,:k])
        out[str(k)]=rows={'ortalama':audit(-x[:,1],b['ortalama_esik'],bad,broken)}
        for key in ('ag','karisik'):
            s=risk(b[key]['net'],x)
            rows[key]=audit(s,b[key]['esik'],bad,broken)
            if key=='ag':
                alarm=predict(model,score,z[:,:k])
                assert np.array_equal(alarm,s>b[key]['esik'])
                # Aynı gözlemin kararı, satır sırası ve diğer örneklerden bağımsız.
                perm=np.random.default_rng(1110400+k).permutation(len(z))
                assert np.array_equal(predict(model,score[perm],z[perm,:k]),alarm[perm])
                assert np.array_equal(predict(model,score[:1],z[:1,:k]),alarm[:1])
    return out


def main():
    OUT.mkdir(exist_ok=True)
    model=train()
    dump=lambda x:json.dumps(x,default=lambda a:a.tolist(),ensure_ascii=False,sort_keys=True,indent=2)+'\n'
    data=dump(model)
    (OUT/'hata_model.json').write_text(data,encoding='utf-8')
    frozen=json.loads(data)
    result={}
    for name,seed in TESTS.items():
        result[name]=evaluate(model,name,seed)
        assert evaluate(frozen,name,seed)==result[name]
    (OUT/'hata.json').write_text(dump(result),encoding='utf-8')
    print('Etki hatası yakalama / etki yanlış alarmı')
    for name,d in result.items():
        show=lambda q:f"{q['etki_yakalandi']}/{q['etki_yanlis_alarm']}"
        print(name,'yanlış, doğru',d['etki_hatasi'],d['kayit']-d['etki_hatasi'],'eski',show(d['eski_puan']))
        for k in WIDTHS:
            print(k,' '.join(j+' '+show(q) for j,q in d[str(k)].items()))


if __name__=='__main__':
    main()
