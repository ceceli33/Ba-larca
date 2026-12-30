"""Bağlarca · AVUL 0.004 REV2. Yayımlanmış A havuzundaki iki kararı izle.

Kullanım: python -B izle.py Dibekgoz/avul/0.004 deney004
Yalnızca belirtilen sürümün güvenilir kaynak kodu ve kendi tam koşunuzla kullanın.
Ağ erişimi, eğitim, dosya yazma ve yeni sınav yoktur.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
sys.dont_write_bytecode = True
import numpy as np

MANIFEST = "e723c8cb3639996d7f33f89ad7d7584d08336f38b678a90ba0e08677e43dc19f"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def checked_source(src):
    raw = (src / "MANIFEST.sha256").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == MANIFEST, "Beklenmeyen kaynak sürümü.")
    for row in raw.decode("utf8").splitlines():
        digest, name = row.split("  ", 1)
        require(hashlib.sha256((src / name).read_bytes()).hexdigest() == digest,
                f"Kaynak içeriği farklı: {name}")
    sys.path[:0] = [str(src / "src"), str(src / "taban")]


def load(path):
    with np.load(path, allow_pickle=False) as data:
        return dict(data)


def trace(src, work):
    checked_source(src)
    import audio42, banka, doku4, gate42, gorsel, gozoz, ortak42, ortam
    import ses4, sesoz, tini4, vision42

    p = load(work / "kilit/ortak.npz")
    q = load(work / "kilit/gate00.npz")
    b = load(work / "veri/b3.npz")
    features = load(work / "ara/f3.npz")
    require(ortak42.konf[3] == ("cca", 1, .015, "raw"), "CCA ayarı farklı.")
    require(sum(a.size for a in q.values()) == 4882, "İlişki ağı boyutu farklı.")
    print("İlişki ağı", sum(a.nbytes for a in q.values()), "bayt")
    print("CCA ağırlıkları ve ortalamaları",
          sum(p[key].nbytes for key in ("mu0", "mu1", "w0", "w1")), "bayt")

    # Bütün b3 paketlerinden özellikleri yeniden çıkar. Hazır ara çıktıyı yalnız denetle.
    parts = []
    for grid, functions in (
        (gorsel.map32(b["v"]), (gozoz.features, doku4.features, vision42.features)),
        (ses4.unpack(b["a"]), (sesoz.features, tini4.features, audio42.features)),
    ):
        parts.append([fn(grid) for fn in functions])
    mats = [np.column_stack(group) for group in parts]
    for key, mat in zip("xy", mats):
        np.testing.assert_allclose(mat, features[key], rtol=1e-5, atol=1e-6)
    bank = np.stack([ortak42.don(3, p, mat, m) for m, mat in enumerate(mats)])
    bank = bank.reshape(2, 12, 64, 2)
    x, choices, keys, _ = ortam.test(bank, 5, 499105)
    y = gate42.predict(q, x)
    scores = np.einsum("nd,nkd->nk", y, choices)
    decisions = ortam.score(y, choices, keys)
    with np.load(work / "sonuc/A.npz", allow_pickle=False) as results:
        saved = results["ana"]
    np.testing.assert_array_equal(decisions, saved[0, 4])
    expected = json.loads((src / "kayit/kararlar.json").read_text(encoding="utf8"))
    require(hashlib.sha256(saved.tobytes()).hexdigest() == expected["A"]["ana"],
            "A havuzunun ana kararları yayımlanan kayıtla farklı.")
    print("A havuzunun ana karar özeti eşleşti. Öğrenci 0, alan 5, 256 karar aynı.")

    # Okuyucuya yönelik kayıt konumları. Öğrencinin tahmininden sonra çıkarılır.
    m, n, j = np.indices((2, 12, 64))
    board, options, _, _ = ortam.test(np.stack([m, n + 1, j], axis=-1), 5, 499105)
    np.testing.assert_array_equal(x[0, 15:], x[1, 15:])
    np.testing.assert_array_equal(choices[0], choices[1])
    print("Farklı giriş konumları", np.flatnonzero((x[0] != x[1]).any(axis=1)))
    for i in (0, 1):
        print("Görsel üçlüler", board[i, 6:15, 1].astype(int).reshape(3, 3).tolist())
    print("Sorgu ve seçenekler", board[0, 15:, 1].astype(int), options[0, :, 1])

    for slot, packet in ((6, 0), (15, 3), (16, 1)):
        m, count, sample = map(int, board[0, slot])
        row = 64 * (count - 1) + sample
        records = b["va"[m]][row]
        rebuilt = banka.tek((34, count, sample, 0))[m]
        np.testing.assert_array_equal(records, rebuilt)
        print(f'{"va"[m]}[{row},{packet}]', records[packet].tobytes().hex(" "))
        # Üç özellik grubu için merkezlenmiş doğrusal katkıların toplamı z'dir.
        terms = (mats[m][row] - p[f"mu{m}"]) * p[f"w{m}"][:, 0]
        cuts = np.cumsum([a.shape[1] for a in parts[m]])[:-1]
        groups = [float(t.sum()) for t in np.split(terms, cuts)]
        z = sum(groups)
        vec = np.array([z, 1]) / np.hypot(z, 1)
        np.testing.assert_allclose(vec, x[0, slot], rtol=1e-5, atol=1e-6)
        print("Grup katkıları", np.array(groups), "z", round(z, 7), "yön", vec)

    _, _, proposal, h, gates = gate42._memory(q, x)
    for i in (0, 1):
        print("Pano", i, "kapı ortalamaları", gates[:, i].mean(axis=1))
        print("Kanal 0, sütunlar: önceki durum, öneri, kapı, yeni durum")
        print(np.column_stack((h[:-1, i, 0], proposal[:, i, 0], gates[:, i, 0], h[1:, i, 0])))
        print("Tahmin", y[i], "kosinüsler", scores[i], "anahtar ve yanıt", decisions[i])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kaynak", type=Path, help="Dibekgoz deposundaki avul/0.004")
    parser.add_argument("cikti", type=Path, help="Tam koşudaki --cikti dizini")
    args = parser.parse_args()
    trace(args.kaynak.resolve(), args.cikti.resolve() / "rev2")
