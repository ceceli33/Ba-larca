"""Ortak ipuçlarında tekli kabul ve bilinmeyen seslerde çoklu yanıt denetimi."""
import argparse
import hashlib
import json
import os
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
            "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

import data
from model import Net


def single(net, channel, cues, events):
    # Ret halinde de dönen ham tahmin ile kabul kararını ayrı say.
    predictions, accepted = net.recall(channel, cues.copy())
    hidden = np.arange(5) != channel
    groups = {bytes(cue): set() for cue in cues}
    for event in events:
        groups[bytes(event[channel])].add(event[hidden].tobytes())
    sizes = list(map(len, groups.values()))
    if min(sizes) < 2 or sum(sizes) != len(events):
        raise ValueError("Her ipucu birden çok farklı anıya karşılık gelmeli")
    member = np.array([pred[hidden].tobytes() in groups[bytes(cue)]
                       for pred, cue in zip(predictions, cues, strict=True)])
    return dict(queries=len(cues), min_choices=min(sizes), max_choices=max(sizes),
                raw_member=int(member.sum()), accepted=int(accepted.sum()),
                accepted_member=int((accepted & member).sum()),
                accepted_nonmember=int((accepted & ~member).sum()),
                rejected=int((~accepted).sum()),
                accepted_indices=np.flatnonzero(accepted).tolist())


def unknown_many(net, cues, recorded):
    # Beklenen küme boş. Başka bir sesten çağrılan gerçek anı da fazladır.
    counts, extra, fabricated = [], 0, 0
    for cue in cues:
        out = net.many(cue.copy())
        answers = {row[1:].tobytes() for row in out}
        counts.append(len(out))
        extra += len(answers)
        fabricated += len(answers - recorded)
    return dict(queries=len(cues), empty=counts.count(0),
                nonempty=len(cues) - counts.count(0), max_returned=max(counts),
                returned=sum(counts), extra=extra, duplicate=sum(counts) - extra,
                other_sound=extra - fabricated, fabricated=fabricated)


def audit(folder, seed):
    path = folder / "bag8.bin"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != json.loads((folder / "train.json").read_text())["bag8"]["hash"]:
        raise ValueError(f"Ağırlık dosyası eğitim kaydıyla eşleşmiyor {path}")
    net = Net.load(path)
    sounds, places, _ = data.shared_meta(seed)
    events = data.make(seed, "shared")
    fresh = data.unseen(seed)[:1000, 0]
    inverted = -sounds
    if len(set(map(bytes, np.concatenate((sounds, fresh, inverted))))) != 1100:
        raise ValueError("Ses kümeleri çakışıyor veya yinelenen ses var")
    recorded = set(map(bytes, events[:, 1:]))
    return dict(seed=seed, sha256=digest,
                single_sound=single(net, 0, sounds, events),
                single_place=single(net, 3, places, events),
                many_unseen=unknown_many(net, fresh, recorded),
                many_inverted=unknown_many(net, inverted, recorded))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    result = {f"shared_{seed}": audit(root / f"shared_{seed}", seed)
              for seed in (765301, 136102, 802217)}
    print(json.dumps(result, indent=2, allow_nan=False))
