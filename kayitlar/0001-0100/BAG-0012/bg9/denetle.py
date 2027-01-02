"""Bağlarca 9'un 132 bölgeli, korumalı sürümünü sentetik olaylarla sına."""
import hashlib
import json
import os

# NumPy yüklenmeden önce tek iş parçacığı seçilir.
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
            "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

import data
import model
from koruma import Net

SEEDS = (765301, 136102, 802217)


def first_write(net, region, event):
    """Boş ağdaki ilk yazımı, sıfır tabanlı yerel hücre indisleriyle göster."""
    # İlk yazımda bütün yükler sıfırdır. Seçim, izdüşümün azalan sırasıdır.
    projection = event.ravel() @ model.R / 270.0
    drive = projection[model.M:model.M + model.D]
    cells = np.argsort(-drive, kind="stable")[:model.K]
    signs = net.b[region, cells].astype(np.int16)
    if (not np.all(np.abs(signs) == 1)
            or not np.array_equal(net.w[region, cells], signs[:, None] * event.ravel())
            or not np.array_equal(net.g[region][np.ix_(cells, cells)], np.outer(signs, signs))):
        raise ArithmeticError("İlk yazımın W, b ve G değerleri tutarsız")
    return dict(event=event.tolist(), region=region, cells=cells.tolist(), signs=signs.tolist())


def score(net, targets, cues):
    """Yalnız verilen satırın dışındaki dört satırı (112 bayt) karşılaştır."""
    hits = np.zeros((len(targets), 5), dtype=bool)
    accepted = 0
    for c in range(5):
        result, ok = net.recall(c, cues[:, c].copy())
        if result[~ok].any():
            raise ArithmeticError("Reddedilen yanıtta sıfır dışı değer var")
        hidden = np.arange(5) != c
        matches = (result[:, hidden] == targets[:, hidden]).all(axis=(1, 2))
        hits[:, c] = ok & matches
        accepted += int(ok.sum())
    exact = int(hits.sum())
    return dict(n=hits.size, accepted_exact=exact, false_accept=accepted - exact,
                rejected=hits.size - accepted, all5_accepted=int(hits.all(axis=1).sum()),
                by_channel=hits.sum(axis=0).tolist())


def run(seed):
    # Önceki deneyde ayrılan ikinci blok burada yazılır. Yeni olaylar ayrı
    # bir rastgele sayı akışından gelir ve hiçbir zaman ağa yazılmaz.
    events = np.concatenate((data.events(seed), data.unseen(seed)))
    rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(9,)))
    unseen = data.draw(rng, 5 * len(events)).reshape(len(events), 5, 28)
    data._check(np.concatenate((events, unseen)), 2 * len(events))

    net = Net()
    sample = None
    for block in events.reshape(100, 40, 5, 28):
        for event in block:
            region = net.learn(event)
            if sample is None and seed == SEEDS[0]:
                sample = first_write(net, region, event)
    pruned = net.sleep()
    state = net.dump()
    if len(state) != model.SIZE:
        raise ValueError("Durum boyutu tutarsız")

    scores = {"clean": score(net, events, events)}
    for name in ("noise4", "true7"):
        # Her 2.000'lik blokta aynı gürültü ve silme sıralaması kullanılır.
        cues = np.concatenate([data.damage(block, name) for block in np.split(events, 2)])
        if name == "true7" and not np.all((events != cues).sum(axis=2) == 7):
            raise ArithmeticError("Her ipucundan yedi dolu bileşen silinmeli")
        scores[name] = score(net, events, cues)
    scores["unseen"] = score(net, unseen, unseen)
    if net.dump() != state:
        raise ArithmeticError("Sorgulama kalıcı durumu değiştirdi")
    summary = dict(state_bytes=len(state), sha256=hashlib.sha256(state).hexdigest(),
                   pruned=pruned, scores=scores)
    return summary, sample


def main():
    report = dict(regions=model.M, events_per_seed=4000, hidden_bytes=112, runs={})
    for seed in SEEDS:
        summary, sample = run(seed)
        report["runs"][seed] = summary
        if sample is not None:
            report["first_write"] = dict(seed=seed, **sample)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
