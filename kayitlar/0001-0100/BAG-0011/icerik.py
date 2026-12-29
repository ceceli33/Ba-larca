"""BAG-0011 • T04 ve T07. İkinci karşılaşmada 64 bit içeriğin onarılması.

Karar yalnız B'nin saklanan halini ve yeniden okunan gürültülü dizileri alır.
Bir olayın etkisini değiştirmek veya doğru adresi bulmak bu işlevin görevi
değildir. Yeni ölçümler, aynı olaya tekrar erişilebildiği varsayımıyla başlar.
"""
from pathlib import Path
import json
import numpy as np


def _oy(b, obs):
    # 64 bitlik aynı dizinin ikinci ve sonraki görünümlerine yeni oy yok.
    # İki farklı dizinin gerçekten bağımsız olduğu sonucuna varılamaz.
    x = np.packbits(obs, axis=2).copy(order="C").view(np.uint64)[..., 0]
    seen = np.tril(x[:, :, None] == x[:, None, :], k=-1).any(2)
    distinct = ~seen
    diff = (obs != b[:, None]) & distinct[:, :, None]
    votes = []
    for seq in (slice(None, x.shape[1]//2), slice(x.shape[1]//2, None)):
        n = distinct[:, seq].sum(1, keepdims=True)
        votes.append((n >= 2) & (4*diff[:, seq].sum(1) >= 3*n))
    return votes


def repair(b, obs):
    """İki yarının da aynı bit için en az dörtte üç desteğini ara."""
    b, obs = np.asarray(b, dtype=bool), np.asarray(obs, dtype=bool)
    if (b.ndim != 2 or b.shape[1] != 64 or obs.ndim != 3 or
            obs.shape[:1] != b.shape[:1] or obs.shape[2] != 64):
        raise ValueError("b = (N,64), obs = (N,k,64) bekleniyor")
    # Dört farklı okumadan azsa iki ayrı çift elde edilemez.
    if obs.shape[1] < 4:
        return b.copy()
    left, right = _oy(b, obs)
    return b ^ (left & right)


def majority(b, obs):
    """Tek aşamalı kontrol. Eşit oyda eski bit korunur."""
    return b ^ (2*(obs != b[:, None]).sum(1) > obs.shape[1])


def selective(b, obs):
    """İlk yarı şüpheli değilse ikinci ölçüm paketi istenmez."""
    half = obs.shape[1]//2
    # Gelecekteki okumalar yerine ilk yarının kopyasıyla ilk oyu hesapla.
    first = obs[:, :half]
    ask = _oy(b, np.concatenate((first, first), axis=1))[0].any(1)
    result = b.copy()
    if ask.any():
        result[ask] = repair(b[ask], obs[ask])
    return result, ask


def score(d, new):
    """Etkiler değişmediğinde içerik ile tüm kaydın doğruluğunu ayır."""
    a, b, truth, good = (d[k] for k in ('a','b','truth','useful'))
    raw = np.packbits(np.stack((a, b), axis=1), axis=2)
    assert raw.shape == (len(a),2,8)
    raw[:,1] = np.packbits(new, axis=1)
    kept, read = np.unpackbits(raw, axis=2).astype(bool).transpose(1,0,2)
    assert np.array_equal(a, kept) and np.array_equal(read, new)
    wrong0, wrong1 = (b != truth), (read != truth)
    before, after = wrong0.any(1), wrong1.any(1)
    assert len(good) == len(b)
    fixed = before & ~after
    lost = ~before & after
    n = lambda m: int(m.sum())
    # Yalnız içerik değişti. Yararsız dünya olumlu kayıt olarak kaldığı için
    # o dünyada içeriği düzeltmek tüm anıyı düzeltmiş sayılmaz.
    return dict(kayit=len(b), A_degisen=n((kept!=a).any(1)),
                B_yazilan=n((b!=read).any(1)), B_son_A_ile_ayni=n((read==kept).all(1)),
                B_hata_once=n(before), B_hata_son=n(after), B_onarim=n(fixed),
                B_bozulan=n(lost), bit_onarim=n(wrong0 & ~wrong1),
                bit_bozulan=n(~wrong0 & wrong1), bit_hata_once=n(wrong0),
                bit_hata_son=n(wrong1), tam_kayit_onarim=n(good & fixed),
                tam_kayit_bozulan=n(good & lost), tam_kayit_hata_once=n(before | ~good),
                tam_kayit_hata_son=n(after | ~good))


def observe(truth, seed, a):
    """Yalnız benzetici. Her grup için aynı rastgele sayılarla eşli koşullar."""
    r = np.random.default_rng(seed)
    n = len(truth)
    noise = r.random((n,16,64),dtype=np.float32)
    clean = truth[:, None]
    x = clean ^ (noise < .05)
    # Eşleştirilmiş iki dünyada aynı hedefi tekrar sınamak ek bir denemedir.
    # Yeni okumalar farklı çekilir. Bağımsız anı sayısı olarak yorumlanmaz.
    shared = np.zeros_like(truth)
    shared[np.arange(n), r.integers(0,64,n)] = r.random(n) < .10
    first_bad = x.copy()
    first_bad[:,:8] ^= shared[:,None]
    return {
        'ayri_05': x,
        'ayri_12': clean ^ (noise < .12),
        'ayri_20': clean ^ (noise < .20),
        'bir_okuma_16_kopya': np.repeat(x[:,:1], 16, axis=1),
        'ikinci_yari_kopya': np.tile(x[:,:8],(1,2,1)),
        'ilk_yari_tek_bit_sapma': first_bad,
        'iki_yari_tek_bit_sapma': x ^ shared[:,None],
        'eski_A_yanlis_adres': a[:,None] ^ (noise < .05)
    }, int(shared.sum())

def replay(d, seed, repetitions=32):
    """Ek duyarlılık analizi. Değişen yalnızca okuma gürültüsü."""
    rng = np.random.default_rng(seed)
    b, gold = d['b'], d['truth']
    bad = (b != gold).any(1)
    digest = dict(tohum=seed, tekrar=repetitions, ayni_kayit_sayisi=len(b),
                  ayni_hata_sayisi=int(bad.sum()), ayrinti={})
    for k in (4,8,16):
        digest['ayrinti'][str(k)] = dict(onarim=[], bozulma=[])
    for _ in range(repetitions):
        obs = gold[:,None] ^ (rng.random((len(b),16,64),dtype=np.float32) < .05)
        for k in (4,8,16):
            wrong = (repair(b,obs[:,:k]) != gold).any(1)
            view = digest['ayrinti'][str(k)]
            view['onarim'].append(int((bad & ~wrong).sum()))
            view['bozulma'].append(int((~bad & wrong).sum()))
    return digest


def group(d, seed):
    cases, affected = observe(d['truth'], seed, d['a'])
    b = d['b']
    baseline = score(d,b)
    result = dict(tohum=seed, sapmali_kayit=affected, dokunma=baseline,
                  T04={}, T07={}, ek_tekrar=replay(d,seed+100))
    # Tek okumalı denetim ve 4, 8, 16 kısıtları aynı akışın ön ekleridir.
    for k in (1,4,8,16):
        obs = cases['ayri_05'][:,:k]
        row = {'cogunluk': score(d,majority(b,obs))}
        if k >= 4:
            row['iki_yari'] = score(d,repair(b,obs))
        result['T04'][str(k)] = row
    for name, obs in cases.items():
        fixed = repair(b,obs)
        alt, ask = selective(b,obs)
        assert np.array_equal(fixed,alt)
        if 'kopya' in name:
            assert np.array_equal(fixed,b)
        # Karar vericinin satır sırasını ve karşı örnekleri kullanmadığı kontrolü.
        assert np.array_equal(fixed[::-1],repair(b[::-1],obs[::-1]))
        result['T07'][name] = dict(
            cogunluk=score(d,majority(b,obs)), iki_yari=score(d,fixed),
            ek_sekiz_istedi=int(ask.sum()), secici_okuma=int(8*len(b)+8*ask.sum()),
            sabit_okuma=16*len(b))
    return result


def run():
    from veri import load
    if not __debug__:
        raise RuntimeError("Denetimler kapatılamaz")
    results = {g: group(load(g), seed) for g,seed in
               [('ana',1114071),('yeni',1114072)]}
    r = results['ana']['dokunma']
    assert r['kayit']==921 and r['tam_kayit_hata_once']==58
    out = Path(__file__).resolve().parent/'out'
    out.mkdir(exist_ok=True)
    (out/'icerik.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,
                                               sort_keys=True)+'\n',encoding='utf8')
    return results


if __name__ == '__main__':
    run()
