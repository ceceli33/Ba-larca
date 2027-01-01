"""Bağlarca 5'in kullandığı M05 A01 kavram eğitimi. Girdi her kök için dört metin."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import re
import numpy as np


def birim(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1.e-7)


def sayim(ornekler):
    def tok(s):
        return re.findall("[a-zçöğüşı]+", s.replace("I", "ı").replace("İ", "i").lower())

    if not ornekler or any(len(a) != 4 for a in ornekler.values()):
        raise ValueError("Her kök için tam dört eğitim metni gerekir")
    metinler = [tok(" ".join(a)) for a in ornekler.values()]
    if not all(metinler):
        raise ValueError("Her kökün en az bir sözcüğü olmalı")
    sozluk = sorted({t for satir in metinler for t in satir})
    x = np.array([[satir.count(t) for t in sozluk] for satir in metinler], "f")
    return birim(np.sqrt(x))


def egit(ornekler):
    """Sıra, sözlüğün ekleme sırasıdır. Adlar ve N × 28 işaretli satırlar döner."""
    x = sayim(ornekler)
    rng = np.random.default_rng(27200)
    w = rng.normal(0, 0.1, (x.shape[1], 28)).astype("f")
    m, v = 0, 0
    for t in range(1, 101):
        h = np.tanh(x @ w)
        e = (h @ w.T - x) / len(x)
        g = e.T @ h + x.T @ ((e @ w) * (1 - h * h))
        m = .9 * m + .1 * g
        v = .999 * v + .001 * g * g
        w -= .003 * (m / (1 - .9**t)) / (np.sqrt(v / (1 - .999**t)) + 1.e-8)
    h = np.tanh(x @ w)
    return list(ornekler), np.rint(birim(h) * 120).astype("i1")


def ornek():
    # Özgün eğitim kümesinden bağımsız, küçük ve açık bir gösterim.
    return {
        "zıva": ["soluk mavi", "mavi desen", "serin renk", "soluk renk"],
        "pülo": ["koyu mavi", "mavi çizgi", "serin renk", "koyu renk"],
        "ilüv": ["ince dal", "genç fidan", "ince gövde", "yeşil dal"],
    }


if __name__ == "__main__":
    from baglarca5 import Bag
    adlar, v = egit(ornek())
    b = Bag(adlar, v)
    for ad in adlar:
        a = b.vektor(ad)
        print(ad, a.nbytes, "bayt", a.tolist())
        print("Kosinüs", b.yakin(a))
