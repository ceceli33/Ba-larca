"""AVUL'dan bağımsız, yalnız NumPy kullanan zamanlama kontrolü. python zaman.py"""
from pathlib import Path
import json
import platform
import numpy as np

SEEDS = range(741, 749)
N, B = 512, 64
K, T, P = 4, 24, 6
FPS, SR, MAX_DELAY = 40, 16000, 3
BLOCK = SR // FPS
ALPHA = .05
HERE = Path(__file__).resolve().parent


def envelopes(rng, n):
    """Her dizideki altı darbe, 24 farklı yuvadan eşit olasılıkla çekilir."""
    chosen = rng.random((n, T)).argsort(axis=1)[:, :P]
    out = np.zeros((n, T), dtype=bool)
    np.put_along_axis(out, chosen, True, axis=1)
    return out


def near_miss(rng, source):
    """Altı darbenin beşi sabit kalır, biri boş bir yuvaya taşınır."""
    out = source.copy()
    for original, row in zip(source, out):
        row[rng.choice(np.flatnonzero(original))] = False
        row[rng.choice(np.flatnonzero(~original))] = True
    return out


def render(rng, visual, sound, lag):
    """Modalitelerin ortak zaman deseninden başka paylaşılan gürültüsü yok."""
    n = len(visual)
    levels = rng.uniform(58, 130, (n, K, 1))
    flash = rng.uniform(25, 45, (n, K, 1)) * rng.uniform(.75, 1.25, visual.shape)
    light = levels + visual * flash + rng.normal(0, 7, visual.shape)
    raw = light[..., None, None, None] + rng.normal(0, 18, (*visual.shape, 2, 2, 3))
    rgb = np.rint(raw).clip(0, 255).astype(np.uint8)

    gate = np.zeros((n, T + MAX_DELAY))
    gate[np.arange(n)[:, None], lag[:, None] + np.arange(T)] = sound
    hiss = rng.uniform(.035, .06, (n, 1)) * rng.uniform(.85, 1.15, gate.shape)
    bursts = gate * rng.uniform(.07, .14, (n, 1)) * rng.uniform(.75, 1.25, gate.shape)
    noisy = rng.standard_normal((n, T + MAX_DELAY, BLOCK), dtype=np.float32)
    wave = noisy * (hiss + bursts)[..., None]
    pcm = np.rint(wave * 32768).clip(-32768, 32767).astype('<i2').reshape(n, -1)
    return rgb, pcm


def normalize(x):
    x = x - x.mean(axis=-1, keepdims=True)
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def score(rgb, pcm):
    """Yalnız ham sinyaller girer. Gerçek gecikme, darbe zarfı, sınıf ve işaret yok."""
    brightness = rgb.mean(axis=(3, 4, 5), dtype=np.float64)
    blocks = pcm.astype(np.float64).reshape(len(rgb), -1, BLOCK)
    rms = np.sqrt((blocks ** 2).mean(axis=2))
    windows = np.lib.stride_tricks.sliding_window_view(rms, T, axis=1)
    corr = np.einsum('nkt,nlt->nkl', normalize(brightness), normalize(windows))
    return corr.max(axis=2)


def batch(rng, kind, target, lag):
    n = len(target)
    visual = envelopes(rng, n*K).reshape(n, K, T)
    # Aynı dört aday arasında aynı desen iki kere bulunmasın.
    for j in range(1, K):
        while True:
            collision = (visual[:, j:j+1] == visual[:, :j]).all(axis=-1).any(axis=-1)
            if not collision.any():
                break
            visual[collision, j] = envelopes(rng, collision.sum())
    src = visual[np.arange(n), target]
    if kind == 'match':
        sound = src.copy()
    elif kind == 'unrelated':
        sound = envelopes(rng, n)
    elif kind == 'near':
        sound = near_miss(rng, src)
    else:
        raise ValueError(kind)
    # Tam olarak aynı olan negatifler ayırt edilemez. Yeniden çekip say.
    redraws = 0
    if kind != 'match':
        while True:
            same = (sound[:, None] == visual).all(axis=-1).any(axis=1)
            if not same.any():
                break
            redraws += int(same.sum())
            sound[same] = (envelopes(rng, same.sum()) if kind == 'unrelated'
                           else near_miss(rng, src[same]))
    if kind == 'near':
        assert ((sound != src).sum(axis=1) == 2).all()
    assert (sound.sum(axis=1) == P).all()
    rgb, pcm = render(rng, visual, sound, lag)
    assert rgb.dtype == np.uint8 and pcm.dtype == np.int16
    return rgb, pcm, redraws


def sample(seed, split, kind):
    rng = np.random.default_rng(np.random.SeedSequence([seed, split]))
    labels = rng.permutation(np.arange(N) % K)
    lags = rng.permutation(np.arange(N) % (MAX_DELAY+1))
    scores, redraws = [], 0
    for i in range(0, N, B):
        rgb, pcm, n = batch(rng, kind, labels[i:i+B], lags[i:i+B])
        s = score(rgb, pcm)
        if i == 0:
            # Aday sırasını ters çevirince skorlar da tam aynı sırayla dönmeli.
            np.testing.assert_allclose(s[:, ::-1], score(rgb[:, ::-1], pcm), atol=1e-10)
        scores.append(s)
        redraws += n
    return np.concatenate(scores), labels, lags, redraws


def run(seed):
    dev, _, _, r = sample(seed, 0, 'unrelated')
    top = dev.max(axis=1)
    # Katı ">" kuralı ile en fazla floor(N*alpha) yanlış kabule izin ver.
    threshold = float(np.sort(top)[-1-int(ALPHA*N)])
    dev_hits = int((top > threshold).sum())
    assert dev_hits <= int(ALPHA*N)
    row = dict(seed=seed, threshold=threshold, dev_false=dev_hits, redraws={'dev': r})
    for split, kind in enumerate(('match', 'unrelated', 'near'), 1):
        scores, labels, lags, r = sample(seed, split, kind)
        row['redraws'][kind] = r
        accepted = scores.max(axis=1) > threshold
        if kind == 'match':
            ok = scores.argmax(axis=1) == labels
            hits = ok & accepted
            row.update(correct=int(hits.sum()), wrong=int((~ok & accepted).sum()),
                       rejected=int((~accepted).sum()), no_rejection_correct=int(ok.sum()),
                       correct_per_lag=[int(hits[lags == d].sum()) for d in range(MAX_DELAY+1)],
                       correct_per_slot=[int(hits[labels == j].sum()) for j in range(K)])
            assert row['correct'] + row['wrong'] + row['rejected'] == N
        else:
            row[kind + '_false'] = int(accepted.sum())
    return row


def main():
    rows = [run(seed) for seed in SEEDS]
    totals = {}
    for k in ('dev_false', 'correct', 'wrong', 'rejected', 'no_rejection_correct',
              'unrelated_false', 'near_false'):
        counts = np.array([r[k] for r in rows])
        totals[k] = dict(count=int(counts.sum()), n=N*len(rows),
                         pct=round(float(100*counts.mean()/N), 4),
                         seed_sd_pp=round(float(100*counts.std(ddof=1)/N), 4),
                         min_pct=round(float(100*counts.min()/N), 4),
                         max_pct=round(float(100*counts.max()/N), 4))
    for k in ('correct_per_lag', 'correct_per_slot'):
        totals[k] = dict(counts=np.sum([r[k] for r in rows], axis=0).tolist(),
                         n_each=N*len(rows)//len(rows[0][k]))
    data = dict(python=platform.python_version(), numpy=np.__version__,
                config=dict(n_per_group_per_seed=N, batch=B, candidates=K, frames=T,
                            pulses=P, rgb_shape=[2, 2, 3], fps=FPS, pcm16_hz=SR,
                            delays_ms=[d*1000//FPS for d in range(MAX_DELAY+1)], alpha=ALPHA),
                totals=totals, runs=rows)
    (HERE/'sonuc.json').write_text(json.dumps(data, indent=2, allow_nan=False)+'\n', encoding='utf8')
    print(json.dumps(totals, indent=2))


if __name__ == '__main__':
    main()
