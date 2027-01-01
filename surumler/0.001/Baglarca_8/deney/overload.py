"""Uyku sonrası ana ağa eklenen olayların eski ve yeni anılara etkisi."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
            "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

import data
from model import K, Net


SEED = 765301
STAGES = (100, 200, 400, 600, 800, 1000, 1500, 2000)


def count(net, x, ch):
    """Her olay için yalnız seçilmiş ipucunu ver ve kalan 112 baytı karşılaştır."""
    correct = wrong = 0
    for c in range(5):
        rows = x[ch == c]
        if not len(rows):
            continue
        y, ok = net.recall(c, rows[:, c].copy())
        other = np.arange(5) != c
        exact = (y[:, other] == rows[:, other]).all(axis=(1, 2))
        correct += int((ok & exact).sum())
        wrong += int((ok & ~exact).sum())
    return dict(n=len(x), accepted_exact=correct, false_accept=wrong,
                rejected=len(x) - correct - wrong)


def verify(path):
    net = Net.load(path)
    original = data.events(SEED)
    extra = data.unseen(SEED)
    ch = data.channels()
    stages = []
    start = 0
    for stop in STAGES:
        for event in extra[start:stop]:
            net.learn(event.copy())
        start = stop
        total = len(original) + stop
        if net.g.trace(axis1=1, axis2=2).sum() != K * total:
            raise ValueError("Ağdaki olay sayısı beklenen yükle uyuşmuyor")

        # Ara uykular bir sonraki kademenin öğrenme akışına karışmasın.
        snapshot = deepcopy(net)
        snapshot.sleep()
        stages.append(dict(
            added_n=stop, total_n=total,
            g_rank_sum=int(np.linalg.matrix_rank(snapshot.g).sum()),
            first_1000=count(snapshot, original[:1000], ch[:1000]),
            second_1000=count(snapshot, original[1000:], ch[1000:]),
            added=count(snapshot, extra[:stop], ch[:stop]),
        ))
    return dict(seed=SEED, bytes_per_answer=112, stages=stages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    print(json.dumps(verify(parser.parse_args().model), indent=2))
