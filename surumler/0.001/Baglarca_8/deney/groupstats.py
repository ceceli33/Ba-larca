"""Ortak ses ve ses–mekân sınavlarında yalnızca hakemin kullandığı işlevler."""
from math import fsum

import numpy as np

if __package__:
    from .data import make, shared_meta
else:
    from data import make, shared_meta


def pairs(seed):
    """Kayıt sırasındaki 1.000 çifti ve maskenin dışındaki 1.000 çifti ver."""
    q = make(seed, "shared")[:, [0, 3]]
    sounds, places, valid = shared_meta(seed)
    i, j = np.nonzero(~valid)
    bad = np.stack((sounds[i], places[j]), axis=1)
    return q, bad


def _ratios(correct, extra, missing):
    return dict(jaccard=correct / (correct + extra + missing),
                precision=correct / (correct + extra) if correct + extra else 0.0,
                recall=correct / (correct + missing))


def score_many(seed, batches):
    """shared_meta ses sırasındaki 50 kabul grubunu BG7 gibi değerlendir.

    Her grup int8[m,5,28] biçimindedir. Üyelik için verilen ses dışındaki
    112 baytın tamamı eşleşmelidir. Tekrarlar oranları değiştirmez ancak
    eksiksiz küme sayılmayı engeller. Oranlar ses başına ortalamadır,
    micro_ ile başlayanlar tüm seslerin toplamlarından hesaplanır.
    """
    sounds, _, _ = shared_meta(seed)
    if len(batches) != len(sounds):
        raise ValueError("50 ses için 50 yanıt grubu gerekli")

    x = make(seed, "shared")
    targets = {s.tobytes(): set() for s in sounds}
    for record in x:
        targets[record[0].tobytes()].add(record[1:].tobytes())
    if any(len(group) != 20 for group in targets.values()):
        raise ValueError("Her ses 20 farklı kayıt gerektiriyor")
    recorded = set().union(*targets.values())
    channels = [set(map(bytes, x[:, j])) for j in range(1, 5)]

    per_sound = []
    for i, sound in enumerate(sounds):
        out = np.asarray(batches[i])
        if out.ndim != 3 or out.shape[1:] != (5, 28):
            raise ValueError(f"batches[{i}] biçimi (m,5,28) olmalı")
        if out.dtype != np.int8:
            raise TypeError(f"batches[{i}] int8 olmalı")
        pred = {record[1:].tobytes() for record in out}
        truth = targets[sound.tobytes()]
        wrong = pred - truth
        fabricated = wrong - recorded
        unknown = [sum(b[28*j:28*(j+1)] not in rows
                       for j, rows in enumerate(channels)) for b in fabricated]
        correct = len(pred & truth)
        extra = len(wrong)
        missing = len(truth) - correct
        duplicate = len(out) - len(pred)
        per_sound.append(dict(
            sound=i, exact=not (missing or extra or duplicate),
            returned=len(out), unique=len(pred), correct=correct,
            duplicate=duplicate, extra=extra, missing=missing,
            other_sound=extra - len(fabricated), fabricated=len(fabricated),
            fabricated_parts=sum(unknown), recombined=unknown.count(0),
            **_ratios(correct, extra, missing)))

    counts = ("exact", "returned", "unique", "correct", "duplicate", "extra",
              "missing", "other_sound", "fabricated", "fabricated_parts", "recombined")
    totals = {k: sum(row[k] for row in per_sound) for k in counts}
    micro = _ratios(totals["correct"], totals["extra"], totals["missing"])
    for name, value in micro.items():
        totals[name] = fsum(row[name] for row in per_sound) / len(per_sound)
        totals["micro_" + name] = value
    return dict(n=len(per_sound), **totals, per_sound=per_sound)


if __name__ == "__main__":
    import json

    seed = 765301
    x = make(seed, "shared")
    sounds, places, _ = shared_meta(seed)
    q, bad = pairs(seed)
    assert q.shape == bad.shape == (1000, 2, 28)
    assert q.dtype == bad.dtype == np.int8
    assert np.array_equal(q, x[:, [0, 3]])
    assert set(map(bytes, q)) | set(map(bytes, bad)) == {
        bytes(s) + bytes(p) for s in sounds for p in places}

    batches = [x[(x[:, 0] == s).all(1)][::-1] for s in sounds]
    for group in batches:
        group[:, 0] = 0  # Verilen ses değerlendirilmez.
    clean = score_many(seed, batches)
    assert clean["exact"] == 50 and clean["correct"] == 1000
    assert clean["precision"] == clean["jaccard"] == clean["recall"] == 1

    batches[0] = np.concatenate((batches[0], batches[0][:1]))
    batches[0][-1, 0] = 1  # Yalnızca ses değiştiği için kopya.
    batches[1] = batches[1][:0]
    batches[2][0] = batches[3][0]
    batches[2][1, 4, 27] = -128
    batches[2][2, 1] = batches[2][3, 1]
    batches[2] = np.concatenate((batches[2], batches[2][:2]))
    mixed = score_many(seed, batches)
    expected = dict(exact=47, returned=983, unique=980, correct=977, duplicate=3,
                    extra=3, missing=23, fabricated=2, fabricated_parts=1,
                    recombined=1, other_sound=1, micro_precision=977/980,
                    micro_jaccard=977/1003, micro_recall=977/1000)
    assert all(mixed[k] == v for k, v in expected.items())
    assert mixed["jaccard"] == (48 + 17/23)/50
    assert mixed["precision"] == mixed["recall"] == (48 + 17/20)/50
    for result in (clean, mixed):
        result.pop("per_sound")
    print(json.dumps(dict(clean=clean, mixed=mixed), allow_nan=False, indent=2))
