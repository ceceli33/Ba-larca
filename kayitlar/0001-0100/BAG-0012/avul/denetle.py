"""BAG-0012. Önce M28-C'yi eğit, sonra geçmişi ve ölçeği ayrı ayrı değiştir."""
import os
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
import io
import json
import runpy
from hashlib import sha256
from pathlib import Path
import numpy as np
import EGIT
from motor import ag
from motor.bag import Net, SIZE
from bellek import tur

ROOT = Path(__file__).resolve().parent


def egit():
    # EGIT.run ile aynı örnek sırası ve güncellemeler. Dosyaya ağırlık yazılmaz.
    states = {s: EGIT.init(s) for s in EGIT.SEEDS}
    for t in range(1, 101):
        for i in range(EGIT.AD):
            veri = EGIT.uret(t, i)
            for state in states.values():
                EGIT.update(state, veri, (t - 1) * EGIT.AD + i + 1)
    return {'C'+str(s): state[0] for s, state in states.items()}


def say(a, y, hedef, konum):
    tam = np.all(a == hedef, axis=1)
    yakin = (np.linalg.norm(y-konum, axis=2) <= 1).all(1)
    return dict(eylem=int(tam.sum()), cizim=int((tam & yakin).sum()))


def iz(p, x, h):
    t, d, e = ag.ilk_ozellik(h, x)
    c = ag.baglam(p, t)[1]
    k = e @ c
    g, l, v, prob, att, havuz, katsayi, y = ag.oku(p, d, k[:, None], iz=True)
    a, dy, _ = ag.basla(p, h, x)
    np.testing.assert_allclose(y[:, 0]*10, dy, atol=1e-10)
    def tablo(x):
        return np.round(x, 6).tolist()
    return dict(ozet=tablo(t[0]), nokta_1_ic_carpim=tablo(e[0, 0]),
                nokta_1_gizil=tablo(k[0, 0]), nokta_1_puan=tablo(a[0, 0]),
                katki_bos_sonda=tablo(att[0, 0]), havuz=tablo(10*havuz[0, 0]),
                eylem=a[0].argmax(-1).tolist(), hareket=tablo(dy[0]))


def ornek(p, v, h, ht):
    x = v['x'][:1, 0]
    q = Net()
    u = q.learn(h[0, 0])
    c = np.flatnonzero(q.b[u])
    return dict(kume='B', kok=280102, dunya=1, tohum=111,
                olay_1=h[0, 0].tolist(), bolge=u, hucre=c.tolist(), isaret=q.b[u, c].tolist(),
                taslak=x[0, 0].reshape(14, 2).tolist(), guncel=x[0, 1].reshape(14, 2).tolist(),
                ilk=iz(p, x, h[:1]), karsit=iz(p, x, ht[:1]))


def kural(h, x, tercih):
    # Yalnız karşılaştırma. Motor bu işlevi çağırmaz ve sonuçlarını görmez.
    s = tercih(h)
    a = x.astype(int).reshape(len(h), 5, 14, 2)
    d = a[:, 1] - a[:, 0]
    bag = np.sign((a[:, 2:] * d[:, None]).sum(-1))
    oy = (s[:, :, None] * bag).sum(1)
    eylem = np.where(oy == 0, 0, np.where(oy > 0, 1, 2))
    koru = (eylem == 1)[..., None]
    ortak = (koru*d).sum(1, keepdims=True) / np.maximum(1, koru.sum(1, keepdims=True))
    return eylem, np.where(koru, d, np.where((eylem == 2)[..., None], ortak, 0.))


def dene(P):
    from sinav_veri import dunya, i8
    sonuc = {'parametre': sum(a.size for a in P['C111'].values()), 'bellek_bayt': SIZE,
             'agirlik_sha256': {}, 'kume': {}, 'olcek': {}}
    for ad, p in P.items():
        f = io.BytesIO()
        np.savez(f, **p)
        sonuc['agirlik_sha256'][ad] = sha256(f.getvalue()).hexdigest()
    for ad in 'AB':
        v = dunya(ad)
        h, ht = tur(v['h']), tur(v['ht'])
        x = v['x'][:, 0]
        np.testing.assert_array_equal(x, v['x'][:, 6])
        if ad == 'B':
            sonuc['ornek'] = ornek(P['C111'], v, h, ht)
        r = sonuc['kume'][ad] = {}
        for isim, p in P.items():
            a, y, _ = ag.basla(p, h, x)
            b, z, _ = ag.basla(p, ht, x)
            ah, yh, _ = ag.basla(p, v['h'], x)
            at, yt, _ = ag.basla(p, h[:, ::-1], x)
            e, f = a.argmax(-1), b.argmax(-1)
            r[isim] = dict(
                ilk=say(e, y, v['a'][:, 0], v['y'][:, 0]),
                karsit=say(f, z, v['a'][:, 6], v['y'][:, 6]),
                alti_karar_degisti=int(((e != f).sum(1) == 6).sum()),
                ham_ve_acilmis_tam_esit=bool(np.array_equal(a, ah) and np.array_equal(y, yh)),
                ters_sira_ayni_eylem=int((e == at.argmax(-1)).all(1).sum()),
                ters_sira_konum_farki_1e_9_altinda=bool(np.abs(y-yt).max() < 1e-9))
    v = dunya('B', n=128, kok=280125)
    h = tur(v['h'])
    x = v['x'][:, 0].astype(int)
    for oran in (0.5, 1, 1.5, 2):
        u = x.copy()
        u[:, 1] = x[:, 0] + np.rint((x[:, 1]-x[:, 0])*oran).astype(int)
        u[:, 2:] = np.rint(x[:, 2:]*oran).astype(int)
        u = i8(u)
        hedef, yer = v['a'][:, 0], v['y'][:, 0]*oran
        grupa = sonuc['olcek'][str(oran)] = {}
        for ad, p in P.items():
            a, y, _ = ag.basla(p, h, u)
            grupa[ad] = say(a.argmax(-1), y, hedef, yer)
        # Ayrı hakem yalnızca girdi örüntüsünü çözer. Hedef en son sayımda kullanılır.
        tercih = runpy.run_path(str(ROOT/'uzman/22.py'))['tercih']
        e, y = kural(h, u, tercih)
        grupa['kural'] = say(e, y, hedef, yer)
    return sonuc


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Python -O kullanmayın.')
    print(json.dumps(dene(egit()), indent=2, allow_nan=False))
