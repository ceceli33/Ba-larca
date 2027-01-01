"""Aşırı yükte B matrisinin etkisini karşılaştır. Ana puana katılmaz."""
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
import model
from overload import SEED, count


def measure(net, groups):
    # Yanlış kabul, verilmeyen 112 baytın en az birinde uyuşmazlık demektir.
    split = {name: count(net, x, ch) for name, x, ch in groups}
    totals = {k: sum(v[k] for v in split.values())
              for k in ("n", "accepted_exact", "false_accept", "rejected")}
    return dict(**totals, groups=split)


def compare(net, groups):
    # Yalnız G kullanılır. Sorgular ve puanlama üç kolda da aynıdır.
    g = net.g.astype(np.float64)
    inverse = np.linalg.pinv(g)
    results = {}
    for arm in ("sleep", "pinv_int16", "pinv_float64"):
        copy = deepcopy(net)
        if arm == "sleep":
            copy.sleep()
        elif arm == "pinv_int16":
            copy.b[:] = model.quant(inverse)
        else:
            # layers() B'yi S'ye böler. Bu kol paket biçimine kaydedilmez.
            copy.b = inverse * model.S
        copy._cache = None
        results[arm] = measure(copy, groups)
    return dict(g_rank_sum=int(np.linalg.matrix_rank(g).sum()), **results)


def run(root):
    path = root / f"main_{SEED}" / "bag8.bin"
    net = model.Net.load(path)
    x, extra, ch = data.events(SEED), data.unseen(SEED), data.channels()
    stages = []
    start = 0
    for stop in (400, 800):
        for event in extra[start:stop]:
            net.learn(event.copy())
        start = stop
        total = len(x) + stop
        if net.g.trace(axis1=1, axis2=2).sum() != model.K * total:
            raise ValueError("Beklenmeyen olay sayısı")
        groups = (("first_1000", x[:1000], ch[:1000]),
                  ("second_1000", x[1000:], ch[1000:]),
                  ("added", extra[:stop], ch[:stop]))
        stages.append(dict(added_n=stop, total_n=total, **compare(net, groups)))

    # Simetrik kabul edilip yalnız üst üçgen saklansa dahi float64 sınırı aşar.
    entries = model.M * len(model.TR[0])
    extra_bytes = entries * (np.dtype(np.float64).itemsize - net.b.itemsize)
    return dict(scope="Ek teşhis. Ana puana katılmaz.", seed=SEED,
                bytes_per_answer=112, scale=model.S,
                int16_state_bytes=path.stat().st_size,
                float64_triangular_state_bytes=path.stat().st_size + extra_bytes,
                stages=stages)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(json.dumps(run(parser.parse_args().root), ensure_ascii=False, indent=2))
