"""Bağlarca 5 — 28 baytlık kavram satırı, duyu eşleme ve dil katmanları.

Çekirdek dosya okumaz. Adlar ve tüm eğitilmiş katsayılar çağıran tarafından
verilir. Ham uint8 duyu paketleri ve işaretli int8 kavram satırları ayrıdır.
"""

import re
import unicodedata
import zlib

import numpy as np


# Ağ başına giriş, gizli birim ve çıkış sayıları.
BOYUT = {
    "ek": (190, 16, 7),
    "rol": (41, 14, 6),
    "tanima": (25, 6, 2),
    "anlam": (385, 6, 2),
    "anlam8": (6, 12, 2),
}
ROLLER = ("ozne", "nesne", "yon", "yer", "cikis", "diger")


def _kucuk(t):
    return t.translate(str.maketrans("Iİ", "ıi")).lower()


def _kelime(t):
    return re.findall(r"[^\W\d_]+", _kucuk(unicodedata.normalize("NFC", t)))


def _birim(x):
    return x / max(float(np.linalg.norm(x)), 1e-8)


def _kod(p, sekil):
    p = np.asarray(p)
    if p.dtype != np.uint8 or p.shape != sekil:
        raise ValueError(f"uint8 ve {sekil} bekleniyor")
    ikili = np.stack((p >> 4, p & 15), axis=-1)
    return ikili.reshape(len(p), -1).astype("f") - 7.5


def kanallar(g=None, s=None):
    """Her etkin kanal için (kanal no, öznitelik vektörü) üretir."""
    if g is not None:
        z = _kod(g, (85, 28))
        if np.any(g[:, :12] != 136):
            a = np.tanh(z[:21, :16] / 5).ravel()
            b = np.tanh(z[:, 16:18] / 5).ravel()
            yield 0, np.pad(_birim(np.r_[_birim(a), _birim(b)]), (0, 26))
    if s is not None:
        u = _kod(s, (33, 28))[:, 24:]
        if np.any(s[:, 12:] != 136):
            f = np.r_[u[0], u[1:].reshape(64, 2, 8).mean(1).ravel()]
            yield 1, np.pad(_birim(np.tanh(f / 5)), (0, 16))


def _i8(a, sekil):
    a = np.asarray(a)
    if a.dtype != np.int8 or a.shape != sekil:
        raise ValueError(f"int8 ve {sekil} bekleniyor")
    return a.copy(order="C")


class Bag:
    """Bir satır bir kökü temsil eder. Duyu satır sırası bağımsızdır."""

    def __init__(self, adlar, vektorler, *, duyu=None):
        self.ad = list(adlar)
        if not self.ad or len(set(self.ad)) != len(self.ad):
            raise ValueError("Kök dizisi boş olamaz ve tekrarlı ad içeremez")
        if any(not isinstance(t, str) or not t or _kucuk(t.strip()) != t for t in self.ad):
            raise ValueError("Köklerin yazımı küçük harfli ve boşluksuz olmalı")
        self.v = _i8(vektorler, (len(self.ad), 28))
        if not np.all(np.any(self.v, axis=1)):
            raise ValueError("Sıfır kavram satırı için kosinüs tanımsız")
        self.v.setflags(write=False)
        self._ids = []
        self._satir = []
        if duyu is not None:
            ad, g, s = duyu
            self._w = (_i8(g, (len(ad), 532)), _i8(s, (len(ad), 560)))
            for i, isim in enumerate(ad):
                if isinstance(isim, bytes):
                    isim = isim.decode("utf-8")
                if isim and isim in self.ad:
                    self._ids.append(i)
                    self._satir.append(self.ad.index(isim))

    def vektor(self, ad=None, g=None, s=None):
        """Tam kök eşleşmesi veya kanalların mutabakatıyla int8[28] döner."""
        if ad is not None:
            if g is not None or s is not None:
                raise ValueError("Tek metin veya duyu bekleniyor")
            t = _kucuk(ad.strip())
            return self.v[self.ad.index(t)].copy() if t in self.ad else None
        if not self._ids:
            return None
        puanlar = []
        for k, x in kanallar(g, s):
            w = self._w[k][self._ids].astype("f")
            a = (w @ x) / np.maximum(1e-8, np.linalg.norm(w, axis=1))
            if a.max() < 0.25:
                return None
            puanlar.append(a)
        if not puanlar or len({int(p.argmax()) for p in puanlar}) > 1:
            return None
        z = np.mean(puanlar, 0)
        p = np.exp(20 * (z - z.max()))
        t = p @ self.v[self._satir]
        return np.rint(t * (120 / max(1e-6, np.linalg.norm(t)))).astype("i1")

    def yakin(self, v, n=3):
        if v is None:
            return []
        a = self.v.astype("f")
        s = a @ v / (np.linalg.norm(a, axis=1) * max(1e-8, np.linalg.norm(v)))
        return [(self.ad[i], float(s[i])) for i in np.argsort(-s)[:n]]


def _ac(w, boyut):
    """Düz dizide her gizli birim için giriş ve çıkış, sonda çıkış yanlılığı."""
    n, h, m = boyut
    w = np.asarray(w, dtype="f")
    if w.shape != (h * (n + m) + m,) or not np.isfinite(w).all():
        raise ValueError(f"Geçersiz ağ katsayıları {boyut}")
    w = w.copy(order="C")
    t = w[:-m].reshape(h, n + m)
    return t[:, :n].T, t[:, n:], w[-m:]


def _ileri(x, ag):
    a, b, c = ag
    z = np.tanh(x @ a) @ b + c
    p = np.exp(z - z.max(-1, keepdims=True))
    return p / p.sum(-1, keepdims=True)


def _iz(a, t):
    """Kök adayı ile sözcüğün ortak ön eki ve sınır karakterleri."""
    n, m, l = len(a), len(t), 0
    for x, y in zip(a, t):
        if x != y:
            break
        l += 1
    u, v, s = a[l:], t[l:], t[n:]
    r = np.zeros(190, "f")
    r[:14] = [
        1, l / n, l / m, l == n, n == m, u == "", len(u) == 1,
        len(u) > 1, min(2, n - l), min(7, len(v)) * 0.25, m > n,
        n * 0.1, m * 0.1, min(6, max(0, m - n)) * 0.3,
    ]
    for i in range(7):
        r[14 + i] = m - n == i
    for i, c in enumerate((s[-1:], s[-2:], v[:1], s[:1], u + v[:1], s[-3:], v[-4:])):
        if c:
            r[21 + i * 24 + zlib.crc32(c.encode()) % 24] = 1
    r[-1] = float(a == t)
    return r


def _baglam(p):
    n = len(p)
    f = np.zeros((n, 6), "f")
    s = np.arange(n)
    f[:, 0] = 1
    f[:, 1] = s == 0
    f[:, 2] = s == n - 1
    f[:, 3] = s / max(1, n - 1)
    f[:, 4] = 1 / n
    f[:, 5] = s == n - 2
    z = np.zeros((1, 7), "f")
    once = np.maximum.accumulate(np.vstack((z, p)), 0)[:-1]
    sonra = np.maximum.accumulate(np.vstack((z, p[::-1])), 0)[:-1][::-1]
    return np.c_[p, once, sonra, np.vstack((z, p[:-1])), np.vstack((p[1:], z)), f]


def _metin(t):
    ts = _kelime(t)
    if not ts or len(ts) > 64 or any(len(w) > 32 for w in ts):
        raise ValueError("1–64 sözcük ve sözcük başına en çok 32 harf bekleniyor")
    x = np.zeros(385, "f")
    x[-1] = 1
    for j, w in enumerate(ts):
        y = "^" + w + "$"
        for n in range(2, 6):
            for l in range(len(y) + 1 - n):
                i = zlib.crc32(y[l:l + n].encode()) % 384
                x[i] = max(x[i], 1 if j == len(ts) - 1 else 0.24)
    return x


def anl(q, r):
    """Sorgunun her satırı için en iyi aday benzerliğinden altı özellik."""
    a, p, b = q
    v, y, c = r
    u = (a @ v.T).max(1)
    return np.array([
        1, np.sqrt(max(0, 1 - u.min())), np.sqrt(max(0, 1 - u.mean())),
        abs(p - y), b, c,
    ], "f")


class Dil8(Bag):
    """Kök seçimi, tanıma, rol, olumsuzluk ve satır eşleme."""

    def __init__(self, adlar, vektorler, aglar, *, duyu=None):
        super().__init__(adlar, vektorler, duyu=duyu)
        self.ag = {k: _ac(aglar[k], boyut) for k, boyut in BOYUT.items()}

    def kok(self, t):
        t = _kucuk(unicodedata.normalize("NFC", t.strip()))
        if not t or len(t) > 32:
            return None
        p = _ileri(np.stack([_iz(a, t) for a in self.ad]), self.ag["ek"])
        k = int(p[:, 0].argmin())
        if p[k, 0] >= 0.5:
            return None
        a = self.ad[k]
        x = _iz(a, t)
        y = np.r_[x[:21], x[-1], len(t) == len(a), len(t) < len(a), 1].astype("f")
        return (a, p[k]) if _ileri(y, self.ag["tanima"])[1] >= 0.5 else None

    def vektor(self, ad=None, g=None, s=None):
        if ad is None or g is not None or s is not None:
            return super().vektor(ad, g, s)
        u = self.kok(ad)
        return None if u is None else super().vektor(u[0])

    def cozum(self, metin):
        ts = re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", metin))[:64]
        if not ts:
            return []
        z = [self.kok(t) for t in ts]
        p = np.array([x[1] if x else [1, 0, 0, 0, 0, 0, 0] for x in z], "f")
        q = _ileri(_baglam(p), self.ag["rol"])
        return [(t, x[0], ROLLER[int(a.argmax())]) for t, x, a in zip(ts, z, q) if x]

    def olumsuz(self, t):
        return float(_ileri(_metin(t), self.ag["anlam"])[1])

    def kodla(self, t, cache, g=None, s=None):
        """Önbellek yalnız bu ağın çağrıları arasında paylaşılabilir."""
        a = []
        if g is not None or s is not None:
            v = self.vektor(g=g, s=s)
            if v is None:
                return None
            a.append(v / np.linalg.norm(v))
        ts = _kelime(t)
        p = self.olumsuz(t) if ts else 0.0
        for w in ts:
            if w not in cache:
                if len(cache) >= 2048:
                    raise ValueError("Sözcük bütçesi aşıldı")
                z = self.vektor(w)
                cache[w] = None if z is None else z / np.linalg.norm(z)
            if cache[w] is not None:
                a.append(cache[w])
        if a:
            return np.array(a), p, int(not ts or cache[ts[-1]] is not None)
        return None

    def deger(self, q, v):
        if q is None or v is None:
            return 0.0
        return float(_ileri(anl(q, v), self.ag["anlam8"])[1])

    def ara(self, rows, sorgular):
        """Satırın son alanı metindir. Her soru için (satır, kabul puanı) döner."""
        if type(sorgular) not in (tuple, list) or not 1 <= len(sorgular) <= 64:
            raise ValueError("1–64 sorgu bekleniyor")
        cache = {}
        sorular = [self.kodla(t, cache) for t in sorgular]
        out = [None] * len(sorular)
        best = [-1.0] * len(sorular)
        for ref in rows:
            a = self.kodla(ref[-1], cache)
            if a is None:
                continue
            for i, q in enumerate(sorular):
                v = self.deger(q, a)
                if v < 0.5:
                    continue
                sim = float((q[0] @ a[0].T).max(1).mean())
                score = v + sim - 0.65 * abs(a[1] - q[1]) * (1 - q[2])
                if score > best[i]:
                    out[i], best[i] = (ref, v), score
        return out


def dis_vektor(kod):
    """Birleşik oturumdaki ilk normalize satırı dış 28 bayt biçimine çevirir."""
    if kod is None:
        return None
    return np.rint(kod[0][0] * 120).clip(-128, 127).astype("i1")
