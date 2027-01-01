"""Ana ağın tek ipucuyla kesme, karıştırma ve geri yükleme deneyi."""
import argparse
import json
import os
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
            "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

import data
from model import Net


SEED = 765301
SHUFFLE_SEED = 9982


def query(path, action, ch, cues):
    net = Net.load(path)
    if action == "cut_w":
        net.w.fill(0)
    elif action == "cut_b":
        net.b.fill(0)
    elif action == "cut_g":
        net.g.fill(0)
    elif action == "shuffle_w":
        # Hücrenin 140 ağırlığını bir arada tut, yalnız hücrelerin yerini değiştir.
        cells = net.w.reshape(-1, 140)
        np.random.default_rng(SHUFFLE_SEED).shuffle(cells, axis=0)
    elif action not in ("clean", "restored"):
        raise ValueError(action)

    y = np.empty((len(ch), 5, 28), np.int8)
    ok = np.empty(len(ch), bool)
    for c in range(5):
        rows = ch == c
        y[rows], ok[rows] = net.recall(c, cues[rows])
    return y, ok


def count(x, ch, y, ok):
    missing = np.arange(5) != ch[:, None]
    exact = (y[missing] == x[missing]).reshape(len(x), 112).all(axis=1)
    return dict(exact=int(exact.sum()), accepted_exact=int((ok & exact).sum()),
                false_accept=int((ok & ~exact).sum()), rejected=int((~ok).sum()))


def verify(path):
    x, ch = data.events(SEED), data.channels()
    cues = x[np.arange(len(x)), ch]
    scores = {}
    for action in ("clean", "cut_w", "cut_b", "cut_g", "shuffle_w", "restored"):
        y, ok = query(path, action, ch, cues)
        scores[action] = count(x, ch, y, ok)
        if action == "clean":
            clean_y, clean_ok = y, ok
    return dict(seed=SEED, shuffle_seed=SHUFFLE_SEED, n=len(x), scores=scores,
                predictions_identical=clean_y.tobytes() == y.tobytes(),
                acceptance_identical=clean_ok.tobytes() == ok.tobytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    result = verify(parser.parse_args().model)
    print(json.dumps(result, indent=2))
    if not (result["predictions_identical"] and result["acceptance_identical"]):
        raise SystemExit("Geri yükleme sonrasında yanıtlar değişti.")
