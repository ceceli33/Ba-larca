"""AVUL 0.005 REV10 • K07, A, alan 17, ilk ikizin hesap izi.

python -B izle.py DIBEKGOZ_KOKU TAM_DENEY_CIKTISI
Sabit kaynak sürümü 3746c30798a1ffab7f22031ae7efe877cec96b63.
Python 3.11+, NumPy 2.3.5. Yalnızca yerel okuma yapar.
"""
import argparse
import hashlib
import os
import sys
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
sys.dont_write_bytecode = True

def check(condition, msg):
    if not condition:
        raise ValueError(msg)

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("dibekgoz", type=Path)
    cli.add_argument("sonuc", type=Path)
    args = cli.parse_args()
    root = args.dibekgoz.resolve() / "avul/0.005"
    out = args.sonuc.resolve()
    manifest = (root / "MANIFEST.sha256").read_bytes()
    digest = "7d01e23860c602d3072805fbacff1856dba918e9c63354b9e7a00bb20efac048"
    check(hashlib.sha256(manifest).hexdigest() == digest, "REV10 kaynak listesi farklı.")
    for line in manifest.decode().splitlines():
        sha, filename = line.split("  ", 1)
        if filename.startswith("src/"):
            check(hashlib.sha256((root / filename).read_bytes()).hexdigest() == sha, filename)
    os.environ["AVUL_OUT"] = str(out)
    sys.path.insert(0, str(root / "src"))
    import numpy as np
    import pipeline as p
    import iz
    check(iz.verify(out), "Önce tam deneyle aynı modelleri üretin.")
    np.set_printoptions(precision=7, suppress=True)
    blocks, active, _, chosen = p.blocks10("K07")
    check(active == () and chosen == (5, 8), "Etkin blok kümesi farklı.")
    keys = (0, *chosen)
    print("Bloklar", keys, "• dizi baytı", [p.sizes(blocks)[j] for j in keys])

    # Tahmini bütün 256 soru için özgün parti sırasıyla yap. Yalnızca ilk ikizi göster.
    data, ix = p.questions(7, 0, 17)
    h, tags, cue, query = data[:4]
    pair = ix[:2]
    for arr in (h, tags, query):
        np.testing.assert_array_equal(arr[pair[0]], arr[pair[1]])
    check(not np.array_equal(cue[pair[0]], cue[pair[1]]), "İpuçları aynı.")
    y = p.single(blocks, active, chosen, data[:4])
    panels = p.recall.reduce(tags, cue, h.reshape(len(h), 2, -1), "nearest").reshape(-1, 5, 8)
    base = p.brain.joint.prior(blocks, active, panels, query)
    post = p.brain.gather(blocks, keys, panels, query)
    sim = np.einsum("nld,nd->nl", tags[pair].astype(float), cue[pair].astype(float))
    sim /= np.linalg.norm(tags[pair].astype(float), axis=2) * np.linalg.norm(cue[pair].astype(float), axis=1)[:, None]
    print("Karışık sıralar (0 tabanlı)", pair)
    print("Etiket ve ipucu kosinüsleri\n", sim)
    print("Pano payları\n", p.recall.weights(tags, cue, "nearest")[pair])
    print("Aynı sesli sorgunun üç yönü\n", query[pair[0]].reshape(3, 2))
    print("Kök yönleri\n", base[pair])

    # K07'nin tek kalıcı bloğu kök. Bu örnekte kök grubunun paydası 1.
    scores = np.stack([post[j][2][pair] for j in keys], 1)
    mass = np.exp(np.maximum(-24., scores - scores.max(1, keepdims=True)))
    mass /= mass.sum(1, keepdims=True)
    print("Blok kanıtları (0, 5, 8)\n", scores)
    print("Blok payları (0, 5, 8)\n", mass)
    # 8 + 8 + 8 açı ve bir kök yönü. İlk blok payının dörtte biri kök yönüne gider.
    angles = [post[j][0][pair] for j in keys]
    angles.append(np.arctan2(base[pair, :1], base[pair, 1:]))
    votes = [post[j][1][pair] * mass[:, i:i+1] * (.75 if j == 0 else 1.) for i, j in enumerate(keys)]
    votes.append(.25 * mass[:, :1])
    angles, votes = np.hstack(angles), np.hstack(votes)
    np.testing.assert_allclose(votes.sum(1), 1, atol=1e-6)
    print("25 oy için toplam pay", votes.sum(1))
    merged = p.brain.joint.unit(p.brain.compact.read(angles, votes, .075, 10))
    np.testing.assert_allclose(merged, y[pair], rtol=0, atol=1e-6)
    print("Son yönler\n", y[pair])

    # Yalnızca tahminden sonra dış puanlayıcının verisine ve miktar açıklamalarına bak.
    options, gold = data[4:6]
    np.testing.assert_array_equal(options[pair[0]], options[pair[1]])
    graded = p.world.score(y, options, gold)[pair]
    root_only = p.world.score(base, options, gold)[pair]
    check(np.all(graded[:, 0] == graded[:, 1]), "İkizin en az bir yanıtı yanlış.")
    check(np.all(root_only[:, 1] >= 0), "Kök okumasında eşitlik var.")
    check(graded[0, 1] != graded[1, 1], "İkiz yanıtlar aynı.")
    bank = p.bank(0)
    def amounts(row, modality):
        # Açıklama için her iki boyutlu yönü üretildiği kayıtla birebir eşleştir.
        values = []
        for vector in row.reshape(-1, 2):
            matches = np.argwhere(np.all(bank[modality] == vector, axis=-1))
            check(len(matches) == 1, "Yönün kaynağı tekil bulunamadı.")
            values.append(int(matches[0, 0]) + 1)
        return np.array(values)
    for idx in pair:
        print("Görsel ipucu", amounts(cue[idx], 0))
        print("Görsel pano (a, b, c, gözlem)\n", amounts(panels[idx, -3:], 0).reshape(3, 4))
    print("Sesli sorgu", amounts(query[pair[0]], 1))
    choices = amounts(options[pair[0]], 1)
    print("Dört sesli seçenek", choices)
    print("Dış puanlayıcının kosinüsleri\n", np.einsum("nd,nkd->nk", y[pair], options[pair]))
    print("Yalnız kök ile seçilen miktarlar", choices[root_only[:, 1]])
    print("Tam yol ile seçilen miktarlar", choices[graded[:, 1]])

    # Aynı sabit modelle bu kez ipucunu kapat. Eşit pano payını ve sonucu denetle.
    blank = np.zeros_like(cue)
    blind = p.single(blocks, active, chosen, (h, tags, blank, query))
    blind_grade = p.world.score(blind, options, gold)[pair]
    np.testing.assert_allclose(p.recall.weights(tags, blank, "nearest")[pair], .5)
    np.testing.assert_allclose(blind[pair[0]], blind[pair[1]], atol=1e-6)
    check(np.all(blind_grade[:, 1] >= 0), "İpucusuz okumada eşitlik var.")
    np.testing.assert_array_equal(choices[blind_grade[:, 1]], [9, 9])
    np.testing.assert_array_equal(choices[graded[:, 1]], [8, 10])
    np.testing.assert_array_equal(choices[root_only[:, 1]], [8, 10])
    print("İpucusuz yönler\n", blind[pair])
    print("İpucusuz seçilen miktarlar", choices[blind_grade[:, 1]])

    # Yayımlanmış yöntemle eğitimdeki seçim hesabını ayrı bir adımda yeniden say.
    import json
    note = json.loads((out / "learn/K07.json").read_text(encoding="utf-8"))
    with np.load(out / "learn/K07.npz", allow_pickle=False) as z:
        candidates = {k[1:]: z[k] for k in z.files if k.startswith("s") and k != "sn"}
        valid = {}
        for k, loss in candidates.items():
            diff = candidates["0"] - loss
            if diff.mean() >= -.015 and min(diff[z["ns"] == j].mean() for j in (2,3,4)) >= -.06:
                valid[k] = loss
        leader = min(valid, key=lambda k: valid[k].mean())
        close = []
        for k, loss in valid.items():
            d = loss - valid[leader]
            if d.mean() <= .65*d.std(ddof=1)/np.sqrt(len(d)) + .001:
                close.append(k)
        def cost(k):
            return sum(p.sizes(blocks)[int(j)] for j in k if j != "0")
        winner = min(close, key=lambda k: (cost(k), valid[k].mean()))
        check(winner == "58" and note["chosen"] == [5, 8], "Seçim uyuşmuyor.")
        check(len(candidates) == 20 and len(valid) == 15 and set(close) == {"58","568"},
              "İç seçimdeki adaylar farklı.")
        diff = z["c0"] - z["c" + winner]
        gains = [diff[z["nc"] == j].mean() for j in (2,3,4)]
        check(diff.mean() >= -.015 and min(gains) >= -.06, "Son kontrol başarısız.")
        print("Öğrenme • ilk ortak hata ve seçilen kalıcı tekrarlar", note["ortak"], note["kalici"])
        print("İç seçim • aday, uygun ve yakın", len(candidates), len(valid), len(close))
        for k in sorted(close):
            print("Ekler", k, "kayıp", valid[k].mean(), "etkin bayt", cost(k)+p.sizes(blocks)[0])
        print("Son kontrol • kök ve seçilen kayıp", z["c0"].mean(), z["c"+winner].mean())
        print("Son kontrol • 2, 3 ve 4 görünür satır için kazanç", np.array(gains))

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Python -O kullanmayın.")
    main()
