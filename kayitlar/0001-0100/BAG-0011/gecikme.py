"""T05–T06 | Aynı deneylerin yanıtlarını karışık sırada, kayıp ve kopyayla teslim et.

Benzetici, her isteğe tek kullanımlık ve anlam taşımayan bir sayı verir.
'kimlik' bu sayının çevreden geri döndüğünü varsayar. Bu, ağın kendi
kendine nedensellik öğrendiği iddiası değildir. Kaynak sıra numaraları ve
doğruluk bilgisi yalnızca akış bittikten sonra değerlendirmede kullanılır.
"""
from collections import OrderedDict
from pathlib import Path
import json
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SEED = 110506


def hazirla(n, seed):
    """Belleklerin sıradaki yerleri, etiketleri ve teslim koşulları bağımsız."""
    r = np.random.default_rng(seed)
    return dict(
        order=r.permutation(n),
        token=r.permutation(n)+1,
        delay=r.integers(1,32,n),
        keep=r.random(n)>=.25,
        copy=r.random(n)<.30,
        shift=r.integers(1,13,n),
        tie=r.random(2*n),
    )


def kanal(payload, plan, *, sabit=False, eksik=False, kopya=False, karistir=False):
    """İletim ortamı. Sonuçları geciktirir. Kopyanın içeriğini değiştirmez."""
    N = len(payload)
    order, token = plan['order'], plan['token']
    delay = np.full(N, 4) if sabit else plan['delay']
    key = token.copy()
    if karistir:
        # Her on istek içinde iki komşunun geçerli kimlikleri değiş tokuş edilir.
        swap = np.arange(0,N-1,10)
        key[swap], key[swap+1] = key[swap+1], key[swap]
    events = []
    for i in range(N):
        if eksik and not plan['keep'][i]:
            continue
        at = int(i + delay[i])
        events.append((at,plan['tie'][i],i,False))
        if kopya and plan['copy'][i]:
            events.append((at+int(plan['shift'][i]),plan['tie'][N+i],i,True))
    events.sort()
    # Alıcıya görünen akış ile yalnız puanlamada kullanılacak kaynak bilgisi ayrı.
    stream = [(at,int(key[i]),payload[order[i]]) for at,_,i,_ in events]
    audit = [(int(order[i]),dup) for _,_,i,dup in events]
    return stream, audit


def esle(order, token, stream, yontem, limit):
    """Her adımda bir istek. Yeni sonuçlara yalnız geliş anında bakılır."""
    waiting = OrderedDict()
    accepted = []
    sent = 0
    peak = 0
    n = len(order)
    for arrival, (clock,key,value) in enumerate(stream):
        while sent < min(clock,n):   # Bu adımdaki yeni istek henüz açılmadı
            waiting[int(token[sent])] = (sent, int(order[sent]))
            sent += 1
            while waiting and next(iter(waiting.values()))[0] < sent-limit:
                waiting.popitem(last=False)
            peak = max(peak,len(waiting))
        while waiting and next(iter(waiting.values()))[0] < clock-limit:
            waiting.popitem(last=False)
        if not waiting:
            continue
        if yontem=='kimlik':
            if key not in waiting:
                continue
            chosen = key
        elif yontem=='sira':
            chosen = next(iter(waiting))
        elif yontem=='tek':
            if len(waiting)!=1:
                continue
            chosen = next(iter(waiting))
        elif yontem=='zaman':
            # 1–31 aralığı biliniyorsa beklenen gecikme 16 adım.
            chosen = min(waiting,key=lambda k:abs(clock-waiting[k][0]-16))
        else:
            raise ValueError(yontem)
        when, dest = waiting.pop(chosen)
        assert 0 < clock-when <= limit
        accepted.append((dest,value,arrival,clock-when))
    return accepted,peak


def bagla(payload, plan, mode, limit, **opts):
    stream, audit = kanal(payload,plan,**opts)
    assignments,peak = esle(plan['order'],plan['token'],stream,mode,limit)
    result = np.full_like(payload,np.nan,dtype=float)
    matched = np.zeros(len(payload),bool)
    used = np.zeros(len(payload),bool)
    copied = 0
    for dest,value,j,_ in assignments:
        assert not used[dest]
        used[dest] = True
        result[dest] = value
        sender,dup = audit[j]
        matched[dest] = sender==dest
        copied += dup
    info = dict(istek=len(payload), gelen=len(stream), baglanan=len(assignments),
                dogru_bag=int(matched.sum()),yanlis_bag=int((used & ~matched).sum()),
                bos=int((~used).sum()), kopyadan_bag=int(copied),
                alinmayan=len(stream)-len(assignments), en_cok_bekleyen=peak)
    if mode=='kimlik' and not opts.get('karistir'):
        assert info['yanlis_bag']==0 and copied==0
        assert np.array_equal(payload[used],result[used])
    return result,used,matched,info


def kontrol():
    """Küçük bir örnekte süre, yinelenen paket, kayıp, bilinmeyen kimlik ve önek testi."""
    order = np.array([1,0,2,3])
    token = np.array([11,4,2,7])
    # İlk geçerli paket tam zaman sınırında, son istek yanıtı bir adım geç geliyor.
    stream = [(1,41,1.), (2,11,-3.), (2,11,-3.), (2,4,1.), (6,7,1.)]
    a, _ = esle(order,token,stream,'kimlik',2)
    assert a == [(1,-3.,1,2),(0,1.,3,1)]
    for mode in ['sira','zaman','tek','kimlik']:
        a,_ = esle(order,token,stream,mode,2)
        for num in range(len(stream)+1):
            assert esle(order,token,stream[:num],mode,2)[0] == [x for x in a if x[2]<num]

    # 9 boyut × 15 tohum × 3 süre × 2 kayıp koşulu. Kimliğe göre alıcı,
    # tam olarak kaybolmayan ve süreyi aşmayan özgün sonuçları kullanmalı.
    for n in [1,2,3,4,8,10,16,31,128]:
        for seed in range(15):
            plan=hazirla(n,seed)
            for lim in [1,12,31]:
                for loss in [True,False]:
                    _,used,_,_=bagla(np.arange(n),plan,'kimlik',lim,eksik=loss,kopya=True)
                    viable=(plan['delay']<=lim)&(plan['keep'] if loss else True)
                    assert np.array_equal(used[plan['order']],viable)


def ayarla(deney,etkili):
    # Yalnız geçmiş, ayrı ayar grubundaki etkili anıların alt yüzde beşi.
    # Eşik iki yarıda ortak. İlk 4, 5, ... 8 değerle hesaplanır.
    z = deney[etkili].reshape(-1,8)
    return {n:float(np.quantile(z[:,:n].mean(1),.05)) for n in range(4,9)}


def karar(gozlem,esik):
    """Dönüşün yarılardaki adedine göre eşik seç. Eksik kanıtla müdahale etme."""
    seen = np.isfinite(gozlem)
    adet = seen.sum(2)
    ort = np.nansum(gozlem,2)/np.maximum(1,adet)
    deger = np.array([-np.inf]*4+[esik[k] for k in range(4,9)])
    alarm = ort<deger[adet]
    uygun = (adet>=4).all(1)
    degis = alarm.all(1)
    assert not (degis & ~uygun).any()
    return alarm[:,0], uygun, degis


def puan(alarm,uygun,degis,etkili,tam):
    """Yalnız eylemin işe yaradığı inancı incelenir. İçerik alanları değiştirilmez."""
    n = lambda arr: int(np.count_nonzero(arr))
    yeni = ~degis
    return dict(ilk_yakalanan=n(alarm & ~etkili), ilk_yanlis_alarm=n(alarm & etkili),
                yeterli=n(uygun), dogru_eylem_bagi=n(tam),
                etki_duzelen=n(degis & ~etkili), etki_bozulan=n(degis & etkili),
                kalan_yanlis_etki=n(yeni != etkili))


def grup(d,eylem,seed,esik):
    # Ortam ihtiyacı × eylem yönünü rastgele seçerek ham değeri üretir.
    # Alıcı yalnız kendisine bağlı sandığı eylemin yönüyle yeniden işaretler.
    n = len(eylem)
    align = np.random.default_rng(seed+2).choice([-1.,1.],(n,2,8))
    raw = eylem.reshape(n,2,8) * align
    plans = [hazirla(8*n,seed+i) for i in range(2)]
    # Her dal aynı eylem ve kanal çekilişlerini kullanır.
    rows = {}
    for name,limit,opts in [
        ('T05_sabit',31,dict(sabit=True)),
        ('T05_degisken',31,{}),
        ('T06_kopya',31,dict(kopya=True)),
        ('T06_kayip',31,dict(eksik=True)),
        ('T06_kisa',12,{}),
        ('T06_bozuk',31,dict(karistir=True)),
        ('T06_karma',31,dict(kopya=True,eksik=True)),
        ('T06_karma_kisa',12,dict(kopya=True,eksik=True)),
    ]:
        rows[name] = {}
        for mode in (['sira','zaman','tek','kimlik'] if name=='T05_degisken' else ['sira','kimlik']):
            delivered = np.empty_like(raw)
            exact = np.zeros_like(raw,bool)
            iki = []
            for j in range(2):
                y,_,matched,info = bagla(raw[:,j].ravel(), plans[j],mode,limit,**opts)
                delivered[:,j] = y.reshape(n,8)
                exact[:,j] = matched.reshape(n,8)
                iki.append(info)
            observed = delivered * align
            if name=='T05_sabit' or (mode=='kimlik' and name in ['T05_degisken','T06_kopya']):
                assert np.array_equal(observed.reshape(n,16),eylem)
            tahmin = karar(observed,esik)
            metric = puan(*tahmin,d['useful'],exact.all((1,2)))
            merged = {k:(max if k=='en_cok_bekleyen' else sum)(v[k] for v in iki) for k in iki[0]}
            assert merged['istek'] == merged['dogru_bag'] + merged['yanlis_bag'] + merged['bos']
            rows[name][mode] = dict(**merged,**metric)
    for ana,es in [('T05_degisken','T06_kopya'),('T06_kayip','T06_karma')]:
        for k in ['dogru_bag','yanlis_bag','etki_duzelen','etki_bozulan','yeterli']:
            assert rows[ana]['kimlik'][k]==rows[es]['kimlik'][k]
    return dict(kayit=n,etkili=int(d['useful'].sum()),etkisiz=int((~d['useful']).sum()),
                kanal_tohumu=seed,dallar=rows)


def run():
    from veri import load,feedback
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    kontrol()
    a = load('ayar')
    esik = ayarla(feedback(a,1105060,n=16),a['useful'])
    rapor = dict(esik=esik, ayar_tohumu=1105060,ayarda_etkili=int(a['useful'].sum()),
                 ayar_kuantil=.05, sure=[1,31], kisa_sure=12, kayip=.25, kopya=.30,
                 kopya_ek_sure=[1,12], minimum=4, bozuk_kimlik_pay=.2, grup={})
    for i,(ad,tohum) in enumerate([('ana',110121),('yeni',110221),('kor',110321)]):
        d = load(ad)
        rapor['grup'][ad] = grup(d,feedback(d,tohum,n=16),SEED+10*i,esik)
        rapor['grup'][ad]['geribildirim_tohumu'] = tohum
    assert rapor['grup']['ana']['etkisiz']==55
    return rapor


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    (OUT/'gecikme.json').write_text(json.dumps(run(),indent=2,sort_keys=True,ensure_ascii=False)+'\n',
                                     encoding='utf8')
