"""Bağlarca 6 ve 7'yi aynı yapay veride sıfırdan eğitip eski ölçümleri sınar."""
import os
for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from deney import data, score
from onceki import bag6, egit6, bag7

ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(x, q, read):
    y = np.empty((len(q), 5, 5, 28), "i1")
    flags = np.empty((len(q), 5), bool)
    for c in range(5):
        y[:, c], flags[:, c] = read(c, q[:, c].copy())
    s = score.stats(x, y, flags, data.channels()[:len(x)])
    keys = ["n", "exact", "accepted_exact", "false_accept", "all5_accepted"]
    return {k: s[k] for k in keys}


def repeat():
    seed = 648153
    x = data.make(seed)
    state = egit6.init(x, seed)
    for _ in range(100):
        egit6.update(state)
    net6 = bag6.unpack(egit6.pack(state))
    net7 = bag7.Net()
    for event in x:
        net7.learn(event.copy())

    def six(c, q):
        pred, similarity = bag6.recall(net6, c, q)
        return pred, similarity >= .80

    common = {}
    for name in ("clean", "noise2", "noise4", "mask1", "mask7"):
        q = data.damage(x, name)
        common[name] = {"bg6": measure(x, q, six), "bg7": measure(x, q, net7.recall)}

    x = data.events(765301)
    ch = data.channels()
    n = bag7.Net()
    out = {}
    with TemporaryDirectory() as td:
        path = Path(td) / "bag7.bin"
        start = 0
        for stop in (1000, 2000):
            for event in x[start:stop]:
                n.learn(event.copy())
            n.save(path)
            n = bag7.Net.load(path)
            good = np.zeros(stop, bool)
            ok = np.zeros(stop, bool)
            for c in range(5):
                mask = ch[:stop] == c
                y, flags = n.recall(c, x[:stop][mask, c].copy())
                rest = np.arange(5) != c
                good[mask] = (y[:, rest] == x[:stop][mask][:, rest]).all((1, 2))
                ok[mask] = flags
            out[str(stop)] = dict(sha256=sha(path), raw=int(good.sum()),
                                  first=int((ok & good)[:1000].sum()),
                                  last=int((ok & good)[1000:].sum()),
                                  bad=int((ok & ~good).sum()))
            start = stop
    return dict(common_648153=common, capacity_765301=out,
                all5_765301=measure(x, x, n.recall))


if __name__ == "__main__":
    observed = repeat()
    expected = json.loads((ROOT / "kanit/onceki.json").read_text(encoding="utf-8"))
    print(json.dumps(observed, indent=2))
    if observed != expected:
        raise SystemExit("Önceki ölçümlerle fark var")
    print("Bağlarca 6 ve 7 referansları doğrulandı.")
