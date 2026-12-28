"""DK2-T10 · Rakam tahminlerinden Türkçe hedef kaydına sınırlı bir köprü.

1–4 yapay durak numarasıdır. Görsel çıktı işaret, işitsel çıktı önceki
söz alanına aktarılır. Rakamdan yer adına eşleme elle tanımlıdır.
Tanıma puanı ve belleğin verilen adresteki veriyi koruması ayrıdır.
"""
import importlib.util
from pathlib import Path


def _load():
    source = Path(__file__).resolve().parents[1] / "dil" / "deney.py"
    spec = importlib.util.spec_from_file_location("baglarca_dil_t10", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dil = _load()
STOPS = (1, 2, 3, 4)
PHRASES = ("Oraya gideceğim.", "Oraya gitmeyeceğim.")


def _by_class(items):
    out = {k: [] for k in STOPS}
    for label, prediction in items:
        # Doğruluğa veya güvene göre seçim yok. Sınıf içi sıra korunur.
        if int(label) in out:
            out[int(label)].append(int(prediction))
    return out


def _write(visual=None, audio=None, negative=False):
    # Gelmeyen ipucu None. Geçersiz tahmin '?' ikili sorguyu da reddettirir.
    def name(x):
        return dil.PLACES[x] if x in STOPS else "?"
    ctx = dil.Context(pointer="" if visual is None else name(visual),
                      prior="" if audio is None else name(audio)+" işaretlendi.")
    return dil.encode(PHRASES[int(negative)], context=ctx)


def evaluate(visual, audio):
    """Girdiler (gerçek rakam, tahmin) çiftleri. Sonuçlar ham sayımdır."""
    v, a = _by_class(visual), _by_class(audio)
    limit = min(len(x[k]) for k in STOPS for x in (v, a))
    if not limit:
        raise ValueError("Her iki kaynakta da 1–4 için en az birer örnek gerekir.")
    counts = {}

    def score(key, payload, target):
        r = counts.setdefault(key, dict(n=0, correct=0, wrong=0, unknown=0))
        place = dil.unpack(payload)[0][0]
        r["n"] += 1
        r["unknown" if not place else "correct" if place == target else "wrong"] += 1

    saved = {"visual": bytearray(), "audio": bytearray()}
    targets = []
    mismatch = false_agreement = invalid = 0
    for k in STOPS:
        other = k % 4 + 1
        for i in range(limit):
            targets.append(k)
            x, y = v[k][i], a[k][i]
            left, right = _write(visual=x), _write(audio=y)
            score("visual", left, k)
            score("audio", right, k)
            score("both", _write(x,y), k)
            score("no_cues", _write(), k)
            # Ayrı gerçek duraklardan oluşan çiftin ortak hedefi yoktur.
            # Bu koşulda yalnız 'unknown' doğru davranıştır.
            score("crossed", _write(x,a[other][i]), None)
            # İki kaynağın da yanlış durağa kaydırılması ortak hata sınamasıdır.
            score("both_shifted", _write(v[other][i],a[other][i]), k)
            if x not in STOPS or y not in STOPS:
                invalid += 1
            elif x != y:
                mismatch += 1
            elif x != k:
                false_agreement += 1
            for key, positive, negative in (
                    ("visual", left, _write(visual=x, negative=True)),
                    ("audio", right, _write(audio=y, negative=True))):
                saved[key].extend(positive + negative)

    # Okuyucuya yalnız kayıt ve adres gelir. Yeni görüntü, ses, söz verilmez.
    # Gerçek etiket yalnızca okuma sonrasında puanlamak için kullanılır.
    memory = {}
    for key, bank in saved.items():
        data = bytes(bank)
        kept = 0
        for i, target in enumerate(targets):
            pos = data[4*i:4*i+2]
            neg = data[4*i+2:4*i+4]
            r1, src1, fmt1 = dil.unpack(pos)
            r2, src2, fmt2 = dil.unpack(neg)
            score("recall_"+key, pos, target)
            kept += int(r1[1:] == (0,0,0,2,0) and r2 == (*r1[:5],1)
                        and src1 == src2 and fmt1 == fmt2 == 0)
        memory[key] = dict(pair_count=len(targets), bytes_for_both_polarities=len(data),
                           role_and_negation_kept=kept)
    return dict(stops={str(i):dil.PLACES[i] for i in STOPS}, per_class=limit,
                available={key:{str(k):len(s[k]) for k in STOPS}
                           for key,s in [("visual",v),("audio",a)]},
                paired=len(targets), counts=counts, invalid_in_pair=invalid,
                valid_disagreement=mismatch, same_wrong_prediction=false_agreement,
                memory=memory, bytes_per_statement=2,
                rule="İkili koşulda iki tahmin de geçerli ve aynı olmalı. "
                     "crossed koşulunda her kabul hatalı. both_shifted iki kaynağı da "
                     "bir sonraki duraktan alır. Belleği açarken satır adresi verilir.")
