"""Ana ağın bellek içi kopyasında art arda uykuların etkisini ölç."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import warnings

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
            "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

import data
from model import Net, S


SEED = 765301
WAKE = Path(__file__).parent / "kanit" / f"main_{SEED}" / "wake.bin"
CHECKPOINTS = (0, 1, 2, 5, 10, 20)


def score(net, events, channels):
    correct = wrong = 0
    for c in range(5):
        rows = events[channels == c]
        y, accepted = net.recall(c, rows[:, c].copy())
        other = np.arange(5) != c
        exact = (y[:, other] == rows[:, other]).all(axis=(1, 2))
        correct += int((accepted & exact).sum())
        wrong += int((accepted & ~exact).sum())
    return dict(accepted_exact=correct, false_accept=wrong,
                rejected=len(events) - correct - wrong)


def verify(path=WAKE, checkpoints=CHECKPOINTS):
    wake = Net.load(path)
    net = deepcopy(wake)
    x, ch = data.events(SEED), data.channels()
    stages, alerts = [], []
    for i in range(max(checkpoints) + 1):
        with warnings.catch_warnings(record=True) as caught, np.errstate(
                over="warn", invalid="warn", divide="warn"):
            warnings.simplefilter("always", RuntimeWarning)
            if i:
                previous = net.b.copy()
                net.sleep()
            if i in checkpoints:
                # Karşılaştırma aralığı, raporlanan adımlar arasında da tek uykudur.
                changed = int(np.count_nonzero(net.b != previous)) if i else None
                g = net.g.astype(np.float64)
                b = net.b.astype(np.float64) / S
                magnitude = np.abs(net.b.astype(np.int32))
                stages.append(dict(
                    sleep_calls=i, **score(net, x, ch), changed_B=changed,
                    max_abs_B_raw=int(magnitude.max()),
                    max_abs_B=float(np.abs(b).max()),
                    saturated_B=int(np.count_nonzero(magnitude == 32767)),
                    max_abs_residual=float(np.abs(g - g @ b @ g).max()),
                ))
        for warning in caught:
            alerts.append(dict(sleep_calls=i, category=warning.category.__name__,
                               message=str(warning.message)))

    if any(not np.array_equal(getattr(wake, key), getattr(net, key))
           for key in ("g", "w", "bias")):
        raise ValueError("Uyku sırasında yan bağların dışındaki durum değişti")
    return dict(seed=SEED, n=len(x), bytes_per_answer=112, scale=S,
                stages=stages, warnings=alerts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, nargs="?", default=WAKE)
    parser.add_argument("--all", action="store_true", help="0–20 arasındaki tüm turları sına")
    args = parser.parse_args()
    result = verify(args.model, range(max(CHECKPOINTS) + 1) if args.all else CHECKPOINTS)
    print(json.dumps(result, allow_nan=False, indent=2))
