"""DK5-T04 ve T05. Sentetik 32 bitlik duyusal izler, iki ayrı yön, yalnız NumPy."""
import os
for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
import argparse
import json
from pathlib import Path
import numpy as np

SEEDS = range(55001, 55009)
NOISE = (0, 5, 20)
N = 512
FIELDS = ["n", "answered", "copy_hits", "xor_hits", "independent_hits", "exact"]
ADDRESS = ["n", "selected", "correct", "wrong", "reject"]
DIRECTIONS = ("image_to_sound", "sound_to_image")


def signs(b):
    return 2. * b - 1.


def bits(i, width):
    return ((i[:, None] >> np.arange(width)) & 1).astype(bool)


def transform(x):
    y = x.copy()
    y[:, ::2] ^= x[:, 1::2]
    return y


def samples(rng):
    shared = bits(rng.permutation(4096)[:2048+2*N], 12)
    assert np.array_equal(shared, transform(transform(shared)))
    out = []
    for block in np.split(shared, (2048, 2048+N)):
        # Sınıf kodu ve iki bağımsız yerel ayrıntı.
        n = len(block)
        c = bits(rng.permutation(np.arange(n) % 16), 4)
        def build(pattern):
            return np.c_[c, pattern, rng.integers(2, size=(n, 16)).astype(bool)]
        out.append((build(block), build(transform(block))))
    for d in (0, 1):
        assert len(np.unique(np.vstack([s[d][:, 4:16] for s in out]), axis=0)) == len(shared)
    return out


def near_event(rng, key, value):
    # Aynı kavram ve ortak düzen, anahtar iki yerel işarette değişiyor.
    x = key.copy()
    idx = rng.random((N, 16)).argsort(1)[:, :2]
    x[np.arange(N)[:, None], idx + 16] ^= True
    y = value.copy()
    y[:, 16:] = rng.integers(2, size=(N, 16))
    assert np.all((x != key).sum(1) == 2)
    return x, y


def shifted(x):
    """Sınıf içi döndürme. Hiçbir adrese kendi eşi gelmez."""
    idx = np.empty(len(x), dtype=int)
    for lab in bits(np.arange(16), 4):
        group = np.flatnonzero((x[:, :4] == lab).all(1))
        idx[group] = np.roll(group, 1)
    assert (idx != np.arange(len(x))).all() and np.array_equal(x[idx, :4], x[:, :4])
    return idx


def network(x, y, seed):
    """32→64→28. ReLU, bit başına lojistik kayıp, Adam, sabit 18 geçiş."""
    r = np.random.default_rng(seed)
    z = signs(x)
    p = [r.normal(0, .18, (32, 64)), np.zeros(64), r.normal(0, .12, (64, 28)), np.zeros(28)]
    m = [np.zeros_like(a) for a in p]
    v = [np.zeros_like(a) for a in p]
    t = 0
    for _ in range(18):
        for i in np.split(r.permutation(len(x)), 16):
            h = np.maximum(0, z[i] @ p[0] + p[1])
            u = h @ p[2] + p[3]
            d = (1 / (1 + np.exp(-np.clip(u, -40, 40))) - y[i]) / len(i)
            b = (d @ p[2].T) * (h > 0)
            grad = (z[i].T @ b, b.sum(0), h.T @ d, d.sum(0))
            t += 1
            for j, g in enumerate(grad):
                m[j] = .9*m[j] + .1*g
                v[j] = .999*v[j] + .001*g**2
                p[j] -= .006 * (m[j]/(1-.9**t)) / (np.sqrt(v[j]/(1-.999**t)) + 1e-8)
    def predict(q):
        return (np.maximum(0, signs(q) @ p[0] + p[1]) @ p[2] + p[3]) >= 0
    return predict


def fit(x, y, seed):
    # Her yöntem 28 hedef bitin tamamını aynı anda öğrenir.
    labels = bits(np.arange(16), 4)
    index = lambda a: a[:, :4] @ (2 ** np.arange(4))
    proto = np.array([y[index(x) == n].mean(0) >= .5 for n in range(len(labels))])
    augment = lambda a: np.c_[signs(a), np.ones(len(a))]
    z = augment(x)
    w = np.linalg.solve(z.T @ z + np.diag([1.]*32 + [0.]), z.T @ signs(y))
    return {"concept": lambda q: proto[index(q)], "linear": lambda q: augment(q) @ w >= 0,
            "net": network(x, y, seed), "net_shuffled": network(x, y[shifted(x)], seed)}


def find(q, bank):
    # Adresi öğreniciye vermeden aynı sınıftaki en yakın biricik anahtar aranır.
    distance = (28 - signs(q[:, 4:]) @ signs(bank[:, 4:]).T) / 2
    distance[signs(q[:, :4]) @ signs(bank[:, :4]).T < 4] = 29
    lo = distance.min(1)
    ok = (lo <= 4) & ((distance == lo[:, None]).sum(1) == 1)
    return distance.argmin(1), ok


def score(pred, y, ok):
    hits = (pred[ok] == y[ok])
    return [len(y), int(ok.sum()), int(hits[:, 1:12:2].sum()), int(hits[:, :12:2].sum()),
            int(hits[:, 12:].sum()), int(hits.all(1).sum())]


def observe(source, u, noise):
    q = source.copy()
    q[:, 4:] ^= u < noise / 100
    return q


def predict_trials(rng, models, bank, fresh, close):
    data = {}
    keys, vals = bank[0], bank[1][:, 4:]
    other = vals[shifted(keys)]
    for kind, (x, target) in (("old", bank), ("new", fresh), ("near_new", close)):
        y = target[:, 4:]
        u = rng.random((N, 28))
        for noise in NOISE:
            q = observe(x, u, noise)
            idx, ok = find(q, keys)
            same = ok & (idx == np.arange(N)) & (kind == "old")
            if kind == "old" and noise == 0:
                assert same.all()
            row = {"address": [N, int(ok.sum()), int(same.sum()), int((ok & ~same).sum()), int((~ok).sum())]}
            all_rows = np.ones(N, dtype=bool)
            out = {k: f(q) for k, f in models.items()}
            row.update({k: score(prediction, y, all_rows) for k, prediction in out.items()})
            row["memory"] = score(vals[idx], y, ok)
            for name, payload in (("hybrid", vals), ("hybrid_shifted", other)):
                pred = np.where(ok[:, None], payload[idx], out["net"])
                row[name] = score(pred, y, all_rows)
            if kind == "old" and noise == 0:
                assert row["hybrid"][-1] == N
            data[f"{kind}/{noise}"] = row
    return data


def feedback_trials(rng, net, fresh):
    """Sabit adreslere gerçek ve üretilmiş hedef yaz. Sonra adresi ipucuyla bul."""
    x, full = fresh
    y = full[:, 4:]
    guess = net(x)
    u = rng.random((N, 28))
    out = {}
    for noise in NOISE:
        idx, ok = find(observe(x, u, noise), x)
        row = {"address": [N, int(ok.sum()), int((ok & (idx == np.arange(N))).sum()),
                           int((ok & (idx != np.arange(N))).sum()), int((~ok).sum())]}
        for fake in (0, 1, 4):
            for real in (0, 1, 2, 5):
                vote = fake * signs(guess) + real * signs(y)
                confirmed = (vote != 0).all(1)
                pred = (vote > 0)[idx]
                got = ok & confirmed[idx]
                row[f"generated_{fake}/observed_{real}"] = score(pred, y, got)
        if noise == 0:
            assert row["generated_0/observed_0"][1] == 0
            assert row["generated_0/observed_1"][-1] == N
            assert row["generated_4/observed_5"][-1] == N
        out[str(noise)] = row
    return out


def trial(seed):
    r = np.random.default_rng(seed)
    train, old, new = samples(r)
    result = {}
    for d, tag in enumerate(DIRECTIONS):
        flip = lambda pair: (pair[d], pair[1-d])
        x, y = flip(train)
        bank, fresh = flip(old), flip(new)
        near = near_event(r, *bank)
        # Erişim sırasında sıra ipucu verilmez. Satır karşılaştırması yalnız puanlamada.
        models = fit(x, y[:, 4:], 2*seed + d)
        result[tag] = {"T04": predict_trials(r, models, bank, fresh, near),
                       "T05": feedback_trials(r, models["net"], fresh)}
    return result


def aggregate(rows):
    if isinstance(rows[0], dict):
        return {k: aggregate([r[k] for r in rows]) for k in rows[0]}
    return np.sum(rows, axis=0).tolist()


def run():
    if not __debug__:
        raise RuntimeError("Python doğrulamalarını açık tutun.")
    rows = {str(seed): trial(seed) for seed in SEEDS}
    return {"score_fields": FIELDS, "address_fields": ADDRESS, "summary": aggregate(list(rows.values())), "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(), separators=(",", ":")) + "\n", encoding="utf-8")
