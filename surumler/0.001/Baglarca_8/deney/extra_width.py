"""Yakın seslerde aday genişliği için ek teşhis. Ana sınavı değiştirmez.

Çalıştırma: python -B extra_width.py kanit
"""
import argparse
import json
import os
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
            "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

from model import Net
from twins import close_queries, twins


ORIGINAL = 765301
# SHA-256("baglarca8/extra_width/{i}"), i=1,2. İlk dört bayt, büyük uçlu.
NEW_SEEDS = (2838879421, 459521763)


def train(events):
    net = Net()
    for event in events:
        net.learn(event.copy())
    net.sleep()
    return net


def compare(net, events, cues):
    # Her iki arama da yalnız ses satırını alır. Hedefler puanlamaya aittir.
    cues = np.ascontiguousarray(cues)
    cues.flags.writeable = False
    target = events[:, 1:]
    sibling = np.roll(target, len(target) // 2, axis=0)
    stats = {}
    hits = {}
    for name, opts in (("standard", {}), ("width256", {"width": 256})):
        pred, accepted = net.recall(0, cues, **opts)
        hidden = pred[:, 1:]
        exact = (hidden == target).all(axis=(1, 2))
        wrong = accepted & ~exact
        hits[name] = accepted & exact
        stats[name] = dict(
            good=int(hits[name].sum()),
            false_accept=int(wrong.sum()),
            reject=int((~accepted).sum()),
            sibling=int((wrong & (hidden == sibling).all(axis=(1, 2))).sum()),
        )
    stats["gained"] = int((~hits["standard"] & hits["width256"]).sum())
    stats["lost"] = int((hits["standard"] & ~hits["width256"]).sum())
    return stats


def run(root):
    runs = {}
    for seed in (ORIGINAL, *NEW_SEEDS):
        events = twins(seed)
        if seed == ORIGINAL:
            net = Net.load(root / f"twins_{seed}" / "bag8.bin")
        else:
            net = train(events)
        runs[str(seed)] = {
            "clean": compare(net, events, events[:, 0]),
            "noisy": compare(net, events, close_queries(events)),
        }
    return dict(
        scope="Ek teşhis. Ana skorlar değişmez.",
        standard="40, kararsızsa yeterli ipucunda 160",
        width256="Tüm sorgularda doğrudan 256",
        queries_per_condition=2000, hidden_bytes=112, noisy_sigma=2,
        sibling="Yanlış kabullerin yakın eşe ait olan alt kümesi.",
        gained_lost="256 ile kazanılan ve kaybedilen tam doğru kabuller.",
        runs=runs,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(json.dumps(run(parser.parse_args().root), ensure_ascii=False, indent=2))
