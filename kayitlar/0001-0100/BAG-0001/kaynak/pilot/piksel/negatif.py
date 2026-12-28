"""Piksel-ses deneyinin sonradan eklenen iki kontrolü. Python 3 ve NumPy."""
from pathlib import Path
from unittest.mock import patch
import argparse
import json
import pilot as p
import numpy as np

PAIRS, LOSS = p.pairs, p.loss_grad
ARMS = ("trained", "train_audio_shift", "frozen_audio")
MODES = ("hist8", "known")


def shifted_pairs(r, perm, n, test=False):
    x, y = PAIRS(r, perm, n, test)
    # Her eğitim ortamında ayrı dairesel kaydır. Testte geçmiş doğru kalsın.
    return x, y if test else np.roll(y, 1, axis=0)


def frozen_loss(net, x, y, freeze):
    loss, grad = LOSS(net, x, y, freeze)
    # A'da yalnız ses kodlayıcısının gradyanlarını durdur. B'de iki
    # kodlayıcı zaten sabittir. Görüntü ağı ve bağın gradyanları korunur.
    for key in ("aW", "ab", "aU"):
        if key in grad:
            grad[key].fill(0.)
    return loss, grad


def trial(seed):
    baseline = p.run(seed, False)
    with patch.object(p, "pairs", shifted_pairs):
        shifted = p.run(seed, False)
    with patch.object(p, "loss_grad", frozen_loss):
        frozen = p.run(seed, False)
    if any(frozen["changed_l2"][k] != 0 for k in ("aW", "ab", "aU")):
        raise ValueError("Ses kodlayıcısı değişti")
    if any(frozen["changed_l2"][k] <= 0 for k in ("vW", "vb", "vU", "M")):
        raise ValueError("Görüntü veya bağ eğitilmedi")
    if any(frozen[w]["basic"] != baseline[w]["basic"] for w in "AB"):
        raise ValueError("Örnekler değişti")
    result = {"seed": seed}
    for arm, row in zip(ARMS, (baseline, shifted, frozen)):
        result[arm] = {
            "A_change_l2": row["changed_l2"],
            "B_bridge_change_l2": row["B_bridge_change_l2"],
            "B_encoders_unchanged": row["frozen_encoders_unchanged"],
            "counts": {w: {mode: row[w]["neural"][mode] for mode in MODES} for w in "AB"}
        }
    return result


def summarize(rows, arm, mode):
    labels = rows[0][arm]["counts"]["A"][mode]
    return {key: sum(row[arm]["counts"][w][mode][key] for row in rows for w in "AB")
            for key in labels}


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--output", type=Path, default=Path("negatif.json"))
    path = args.parse_args().output
    rows = [trial(seed) for seed in p.SEEDS]
    counts = {arm: {mode: summarize(rows, arm, mode) for mode in MODES} for arm in ARMS}
    n = len(rows)*p.N*2
    data = {"numpy": np.__version__, "n_per_direction": n, "counts": counts, "seeds": rows}
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for key, modes in counts.items():
        for mode, stats in modes.items():
            print(key, mode, " ".join(f"{k}={100*v/n:.2f}%" for k, v in stats.items()))


if __name__ == "__main__":
    main()
