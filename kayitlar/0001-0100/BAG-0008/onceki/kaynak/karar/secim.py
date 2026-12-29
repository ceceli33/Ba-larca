"""BAG-0006 T10 için ayrı okuyucu.

Özgün eğitim ve ilk üç grubun bölümlemesi ortak. Dördüncü grupta yalnız
temiz galeri ve ilk okumalarla üç ayrı 120'lik tercih kilitlenir. Her politika
için ikinci kanaldan yalnız kendi 120 gözlemi sayısal diziye açılır. Sıkıştırılmış
NPZ içinde ilerlerken ZIP katmanı ara baytları çözebilir. Bu, fiziksel sensör
tasarrufu ölçümü değildir. Gerçek adresler yalnız kararlar verildikten sonra
sayımda kurulur. Ana ve ters bölmeler aynı kayıtlarda iki ayrı denetimdir.
"""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile

import deney as training
import numpy as np

HERE = Path(__file__).resolve().parent
LIMIT = 120
ROW = 8*8*4


def read_rows(wav, pos, ids, channel):
    """İstenen satırlar dışında hiçbir iz NumPy'ye çevrilmez."""
    indexes = np.asarray(ids)*7 + np.asarray(channel)
    assert len(np.unique(indexes)) == len(ids)
    out = np.empty((len(ids), 8, 8))
    for k in np.argsort(indexes):
        wav.seek(int(pos + ROW*indexes[k]))
        out[k] = np.frombuffer(wav.read(ROW), dtype='<f4').reshape(8, 8)
    assert np.isfinite(out).all()
    return out


def centered(x):
    v = x-x.mean(axis=2, keepdims=True)
    return v / np.maximum(np.sqrt((v*v).sum(axis=2, keepdims=True)), 1e-9)


def gallery(clean):
    codes = np.searchsorted([-.8, 0., .8], centered(clean)*np.sqrt(8), side='right')
    raw = (codes.reshape(-1, 4) @ np.array([64, 16, 4, 1])).astype('u1').tobytes()
    assert len(raw) == 1280
    return centered(codes), hashlib.sha256(raw).hexdigest()


def compare(q, g, fn):
    match = (centered(q)[:, None] * g[None]).sum(-1)
    scale = np.broadcast_to(q.std(-1)[:, None, :], match.shape)
    x = np.concatenate((match, scale, match*scale), axis=2)
    scores = fn(x.reshape(-1, 24)).reshape(len(q), 80)
    assert np.isfinite(scores).all()
    return x, scores


def learn(past):
    first, history, calibration = [training.split(past, i) for i in range(3)]
    net = training.train_scorer(first)
    g, q, labels = calibration
    _, a = compare(np.vstack([q[:, j] for j in (1, 3, 5)]), gallery(g)[0], net)
    negatives = a[np.tile(labels, 3) == -1].max(1)
    cut = float(np.partition(negatives, 227)[227])
    assert len(negatives) == 240 and np.sum(negatives > cut) <= 12

    def train_scores(x):
        return net(x.reshape(-1, 24)).reshape(x.shape[:2])

    return net, cut, training.gain_training(history, train_scores, cut)


def select(x, a, cut, gain):
    winning = np.argmax(a, axis=1)
    best = a[np.arange(len(a)), winning]
    second = np.partition(a, -2, axis=1)[:, -2]
    gap = best-second
    proximity = abs(best-cut)
    observations = np.column_stack([best, gap, second, proximity, x[np.arange(len(a)), winning, :16]])
    ranks = dict(learned=gain(observations), threshold=-proximity, small_gap=-gap)
    order = np.random.default_rng(61009).permutation(len(a))
    chosen = {}
    for policy, priority in ranks.items():
        ids = np.array(sorted(order, key=lambda j: -priority[j])[:LIMIT])
        assert len(np.unique(ids)) == LIMIT
        ids.setflags(write=False)
        chosen[policy] = ids
    return chosen


def predict(a, t):
    result = np.argmax(a, axis=1)
    result[a.max(1) <= t] = -1
    result.setflags(write=False)
    return result


def audit(wav, pos, model, reverse):
    net, cut, gain = model
    r = np.random.default_rng(61103)
    stored = np.flatnonzero((np.arange(160) % 8 >= 4) == reverse)
    r.shuffle(stored)
    order = np.tile(r.permutation(160), 3)
    which = np.repeat([1, 3, 5], 160)
    g, signature = gallery(read_rows(wav, pos, stored, 0))
    initial = read_rows(wav, pos, order, which)
    x, score = compare(initial, g, net)
    score.setflags(write=False)
    start = predict(score, cut)
    choices = select(x, score, cut, gain)
    decisions = {}
    for policy, ids in choices.items():
        added = read_rows(wav, pos, order[ids], which[ids]+1)
        assert len(added) == LIMIT
        _, extra = compare(added, g, net)
        combined = score.copy()
        combined[ids] = .5 * (score[ids]+extra)
        decisions[policy] = predict(combined, cut)

    # Etiket ve isabetler yalnız burada üretiliyor.
    truth = np.full(160, -1)
    truth[stored] = np.arange(len(stored))
    y = truth[order]
    old = y >= 0
    before = start == y
    results = {}
    for policy, end in decisions.items():
        ids = choices[policy]
        after = end == y
        fixed = int(np.count_nonzero(after & ~before))
        spoiled = int(np.count_nonzero(before & ~after))
        assert fixed-spoiled == int(after.sum()-before.sum())
        assert np.all(np.isin(np.flatnonzero(start != end), ids))
        results[policy] = dict(
            requests=len(ids), by_kind=np.bincount(ids//160, minlength=3).tolist(),
            fixed=fixed, spoiled=spoiled, net=fixed-spoiled, total=int(after.sum()),
            right=int((after & old).sum()), wrong=int((old & ~after & (end >= 0)).sum()),
            reject=int((old & (end < 0)).sum()), false=int((~old & ~after).sum()),
            selected_sha256=hashlib.sha256(ids.astype('<i4').tobytes()).hexdigest())
    return dict(gallery_sha=signature, before=int(before.sum()), results=results)


def run():
    with zipfile.ZipFile(HERE/'enerji.npz') as archive, archive.open('energy.npy') as f:
        assert np.lib.format.read_magic(f) == (1, 0)
        shape, fortran, dtype = np.lib.format.read_array_header_1_0(f)
        assert shape == (4, 160, 7, 8, 8) and not fortran and dtype == np.dtype('<f4')
        past = np.frombuffer(f.read(3*160*7*ROW), dtype=dtype).reshape(3, 160, 7, 8, 8).astype(float)
        pos = f.tell()
        model = learn(past)
        out = dict(cut=round(model[1], 8), main=audit(f, pos, model, False), reverse=audit(f, pos, model, True))
    reference = json.loads((HERE/'sonuc.json').read_text(encoding='utf-8'))
    assert out['main']['gallery_sha'] == reference['T01']['gallery_sha']
    assert out['cut'] == reference['T09']['neural']['cut']
    for case in ('main', 'reverse'):
        assert out[case]['before'] == reference['T09']['neural'][case]['total']['total']
        for method, results in out[case]['results'].items():
            expected = reference['T10']['neural'][case][method]
            for key in ('requests', 'by_kind', 'fixed', 'spoiled', 'total', 'right', 'wrong', 'reject', 'false'):
                assert results[key] == expected[key], (case, method, key)
    out['matches_reference'] = True
    return out


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Doğrulamaları etkinleştirin.')
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.parse_args().output.write_text(json.dumps(run(), indent=2, sort_keys=True)+'\n', encoding='utf-8')
