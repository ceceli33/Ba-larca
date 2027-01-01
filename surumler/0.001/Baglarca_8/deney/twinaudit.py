"""Yakın seslerde yanlış kabul ve orta nokta kabullerini sonradan incele.

python -B twinaudit.py kanit/twins_765301
Kayıtlı kararlar değiştirilmez. Olay eşleştirmesi yalnız değerlendirmede yapılır.
"""
import json
import os
from pathlib import Path
import sys

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
import model
import twins


class Trace(model.Net):
    """Gerçek geçişleri kaydet. compete çıktısını aynen geri ver."""

    def compete(self, cs, x, width):
        rows = super().compete(cs, x, width)
        for k, cue in enumerate(x[:, 0]):
            record = self.watch.get(cue.tobytes())
            if record is not None:
                record[width] = tuple(a[k].copy() for a in rows)
        return rows


def describe(rows, pair):
    u, h, _, d = rows
    best = d.argmin()
    other = (u != u[best]) | (np.sort(h) != np.sort(h[best])).any(1)
    runner = d[other].min(initial=1e9)
    return dict(pair_present=[bool(m.any()) for m in pair],
                winner_sse=round(float(d[best]), 5),
                gap=round(float(runner - d[best]), 5) if runner < 1e9 else None)


def matches(net, rows, endpoints):
    """Geçerli adayın yuvarlanmış beş kanalı da uçtaki olayla eşleşiyor mu?"""
    u, h, s, d = rows
    raw = (net.layers()[1][u[:, None], h] * s[:, :, None, None]).sum(1)
    values = np.clip(np.rint(raw), -128, 127).astype("i1")
    return [(d < 1e9) & (values == x).all((1, 2)) for x in endpoints]


def inspect(net, q, first, second, x, y, passes):
    ids = [int(first), int(second)]
    endpoints = x[ids]
    delta = (endpoints[:, 0].astype(int) - q) * (q != 0)
    narrow = passes[40]
    wide = passes.get(160)
    # İlk turda kabul varsa, geniş geçişi yalnız tanı için gözle.
    if wide is None:
        wide = tuple(v[0] for v in model.Net.compete(net, [0], q[None, None], 160))
    m40 = matches(net, narrow, endpoints)
    m160 = matches(net, wide, endpoints)
    prediction = next((i for i in ids if np.array_equal(x[i, 1:], y[1:])), None)
    summary = dict(pair=ids, prediction=prediction, nonzero=int(np.count_nonzero(q)),
                   pair_sse=(delta ** 2).sum(1).tolist(), actual_widths=list(passes),
                   width40=describe(narrow, m40), width160=describe(wide, m160))
    # Geniş geçişteki dörtlünün ilk geçişte hangi hücreleriyle başlandı?
    drive = np.abs(q.astype("f") @ net.layers()[0][:, 0].T)
    u, h, _, d = wide
    u0, h0, _, d0 = narrow
    missing = []
    for event, a, b in zip(ids, m40, m160):
        if a.any() or not b.any():
            continue
        k = np.where(b, d, np.inf).argmin()
        strengths = drive[u[k] * model.D + h[k]]
        starts = (u0 == u[k]) & np.isin(h0[:, 0], h[k])
        missing.append(dict(event=event, cells=sorted(h[k].tolist()),
            drive_ranks=sorted(int((drive > v).sum()) + 1 for v in strengths),
            paths40=h0[starts].tolist(), valid_paths40=int((d0[starts] < 1e9).sum())))
    summary["missing40_found160"] = missing
    return summary


def audit(folder, net, label, q, x):
    with np.load(folder / (label + ".npz")) as f:
        y, accepted = f["prediction"], f["accepted"]
    stats = dict(queries=len(q), accepted=int(accepted.sum()),
                 rejected=int((~accepted).sum()))
    sibling = (np.arange(len(q)) + 1000) % 2000
    if label == "midpoint":
        # Orta noktada tek bir hedef tanımlı değil.
        flagged = accepted
    else:
        correct = (x[:, 1:] == y[:, 1:]).all((1, 2))
        swap = (x[sibling, 1:] == y[:, 1:]).all((1, 2))
        flagged = accepted & ~correct
        stats.update(good=int((accepted & correct).sum()), false_accept=int(flagged.sum()),
                     sibling=int((swap & flagged).sum()))
    indices = np.flatnonzero(flagged)
    net.watch = {q[i].tobytes(): {} for i in indices}
    order = np.random.default_rng(29175).permutation(len(q))
    replay, decision = net.recall(0, q[order])
    if not (np.array_equal(replay, y[order]) and np.array_equal(decision, accepted[order])):
        raise ValueError(f"{label} kayıtları yeniden üretilemedi")
    examples = [inspect(net, q[i], i, sibling[i], x, y[i], net.watch[q[i].tobytes()])
                for i in indices]
    stats.update(replay_exact=True, examined=len(examples),
                 only_second_at_40=sum(e["width40"]["pair_present"] == [False, True]
                                       for e in examples),
                 both_at_40=sum(all(e["width40"]["pair_present"]) for e in examples),
                 examples=examples)
    return stats


def main(folder):
    seed = int(folder.name.removeprefix("twins_"))
    x = twins.twins(seed)
    net = Trace.load(folder / "bag8.bin")
    midpoint = np.rint((x[:1000, 0].astype(float) + x[1000:, 0]) / 2).astype("i1")
    result = dict(seed=seed,
        notes=["Olaylar sıfırdan, hücre uyarım sıraları birden başlar.",
               "Çift sırası hedef ve ikizi. Orta noktada ilk bin ve ikinci bin.",
               "pair_sse sıfır olmayan ipucu bileşenlerindeki kare farklar toplamıdır.",
               "gap ağın en iyi iki farklı dörtlüsünün puan farkıdır. Kabul eşiği >48.",
               "actual_widths içinde olmayan 160 geçişi yalnız tanı amaçlıdır."])
    clean = audit(folder, net, "clean", x[:, 0], x)
    noisy = audit(folder, net, "noisy", twins.close_queries(x), x)
    mid = audit(folder, net, "midpoint", midpoint, x)
    result["totals"] = dict(labeled_queries=clean["queries"] + noisy["queries"],
        false_accept=clean["false_accept"] + noisy["false_accept"],
        false_accept_only_sibling_at_40=clean["only_second_at_40"] + noisy["only_second_at_40"],
        midpoint_queries=mid["queries"], midpoint_accepted=mid["accepted"],
        midpoint_only_second_at_40=mid["only_second_at_40"])
    result.update(clean=clean, noisy=noisy, midpoint=mid)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
