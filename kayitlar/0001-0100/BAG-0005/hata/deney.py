"""DK5-T02–03. Tahmini kilitle, risk bildir, ardından doğruluğu ölç."""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import argparse
import json
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression

SEEDS = range(5201, 5206)
SIGMA = (0.5, 2., 4.)
CUTS = (50, 80, 95)


def soft(z):
    a = np.exp(z - z.max(1, keepdims=True))
    return a / a.sum(1, keepdims=True)


def train(x, y, seed, monitor=False):
    """Sınıflandırıcı ve ayrı hata ağı. Çapraz entropi, Adam ve sabit geçiş sayısı."""
    rand = np.random.default_rng(seed)
    k, width, epochs, rate = (2, 8, 40, .005) if monitor else (10, 64, 32, .005)
    d = x.shape[1]
    sd = x.std(0)
    mu, scale = x.mean(0), np.maximum(.05 * sd.max(), sd)
    z = np.clip((x - mu) / scale, -4, 4)
    w = [rand.normal(size=(d, width)) / np.sqrt(d), np.zeros(width),
         rand.normal(size=(width, k)) / np.sqrt(width), np.zeros(k)]
    m = [np.zeros_like(a) for a in w]
    v = [np.zeros_like(a) for a in w]
    step = 0
    for _ in range(epochs):
        for idx in np.array_split(rand.permutation(len(z)), (len(z)+39)//40):
            h = np.tanh(z[idx] @ w[0] + w[1])
            dz = (soft(h @ w[2] + w[3]) - np.eye(k)[y[idx]]) / len(idx)
            dh = (dz @ w[2].T) * (1 - h*h)
            step += 1
            for j, grad in enumerate([z[idx].T @ dh, dh.sum(0), h.T @ dz, dz.sum(0)]):
                m[j] = .9*m[j] + .1*grad
                v[j] = .999*v[j] + .001*grad*grad
                w[j] -= rate * (m[j]/(1-.9**step)) / (np.sqrt(v[j]/(1-.999**step))+1e-8)
    return tuple(a.astype('<f4').astype(float) for a in [mu, scale, *w])


def forward(model, x):
    mu, scale, w, b, u, c = model
    return np.tanh(np.clip((x-mu)/scale, -4, 4) @ w + b) @ u + c


def shift(x, offset):
    a = x.reshape(-1, 8, 8)
    dst = np.zeros_like(a)
    for step in (-1, 0, 1):
        mask = offset == step
        dst[mask] = np.roll(a[mask], step, axis=2)
        if step:
            dst[mask, :, 0 if step == 1 else -1] = 0
    return dst.reshape(-1, 64)


def inspect(base, centers, x, gain=1.):
    """Sadece o anki resim, sabit sınıflandırıcı ve eğitimden öğrenilmiş merkezler."""
    logits = forward(base, x)
    top = logits.argmax(1)
    p = soft(logits * gain)
    strongest = p.max(1)
    gap = strongest - np.partition(p, -2, axis=1)[:, -2]
    entropy = -(p*np.log(np.maximum(1e-50, p))).sum(1) / np.log(10)
    lateral = x @ np.tile(np.arange(8)-3.5, 8) / np.maximum(x.sum(1), 1)
    move = np.clip(np.rint(-lateral), -1, 1).astype(int)
    adjusted = soft(forward(base, shift(x, move)) * gain)
    conflict = (adjusted.argmax(1) != top).astype(float)
    dis = np.sqrt(((x[:, None] - centers)**2).mean(2))
    idx = np.arange(len(x))
    own = dis[idx, top]
    dis[idx, top] = np.inf
    nearest_other = dis.min(1)
    rim = x.reshape(-1, 8, 8)[:, :, [0, -1]].mean((1, 2))
    features = np.column_stack([1-strongest, gap, entropy, own, own-nearest_other,
                                np.abs(lateral), rim, conflict, 1-adjusted[idx, top],
                                adjusted.max(1)])
    return top, features


def noisy(x, rng):
    return np.vstack([np.clip(x + rng.normal(0, sd, x.shape), 0, 16) for sd in SIGMA])


def calibrate(a, target):
    mu, scale = a.mean(0), np.maximum(a.std(0), 1e-6)
    reg = LogisticRegression(C=1., max_iter=500, tol=1e-9)
    reg.fit((a-mu)/scale, target)
    return lambda x: reg.predict_proba((x-mu)/scale)[:, 1]


def learn(history, errors, seed):
    head = train(history, errors, seed+500, True)
    perm = np.random.default_rng(seed+800).permutation(len(errors))
    shuffled = train(history, errors[perm], seed+500, True)
    # İlk sonuçlardan sonra eklenen ipucu çıkarma kontrolleri.
    # Aynı genişliği ve ilk ağırlıkları korumak için kapalı sütunlar sıfır.
    keep = {'ek_merkezsiz': [0, 1, 2, 5, 6, 7, 8, 9], 'ek_tek_gecis': [0, 1, 2]}
    mask = {k: np.isin(np.arange(history.shape[1]), ids) for k, ids in keep.items()}
    partial = {k: train(history * m, errors, seed+500, True) for k, m in mask.items()}
    parts = {'ek_merkez_farki': [4], 'guven_ayari': [0], 'zorluk': [3], 'uyusmazlik': [7],
             'dogrusal': list(range(history.shape[1]))}
    regressions = {key: calibrate(history[:, ids], errors) for key, ids in parts.items()}
    prior = float(errors.mean())

    def risk(features):
        ans = {'sabit': np.full(len(features), prior), 'ham': features[:, 0],
               'ag': soft(forward(head, features))[:, 1],
               'karisik': soft(forward(shuffled, features))[:, 1]}
        for key, model in partial.items():
            ans[key] = soft(forward(model, features * mask[key]))[:, 1]
        for key, fit in regressions.items():
            ans[key] = fit(features[:, parts[key]])
        for values in ans.values():
            assert np.isfinite(values).all() and 0 <= values.min() <= values.max() <= 1
        return ans
    return risk, sum(a.size for a in head)


def lock(primary, scores, threshold, ties):
    """Etiket görmeyen işlemler. Sıralı kıyas çevrimdışı, diğer kararlar tekil."""
    frozen = {}
    for name, p in scores.items():
        order = np.lexsort((ties, p))
        masks = {'esik_035': p <= .35, 'gelistirme_80': p <= threshold[name]}
        for cut in CUTS:
            chosen = np.zeros(len(p), dtype=bool)
            chosen[order[:round(len(p)*cut/100)]] = True
            masks['sabit_' + str(cut)] = chosen
        for arr in [p, *masks.values()]:
            arr.setflags(write=False)
        frozen[name] = (p, masks)
    primary.setflags(write=False)
    return primary, frozen


def ratio(a, b):
    return round(float(a/b), 7) if b else None


def count(accept, wrong):
    retained = int(accept.sum())
    missed = int(np.count_nonzero(accept & wrong))
    caught = int(np.count_nonzero(~accept & wrong))
    false_alarm = int(np.count_nonzero(~accept & ~wrong))
    right = retained - missed
    assert retained + false_alarm + caught == len(wrong)
    assert caught + missed == wrong.sum()
    return dict(kalan=retained, kapsama=ratio(retained, len(wrong)),
                tutulan_dogru=right, tutulan_yanlis=missed, yakalanan_hata=caught,
                bosuna_alarm=false_alarm, hata_yakalama=ratio(caught, caught+missed),
                tutulan_hata_orani=ratio(missed, retained))


def measure(locked, labels, full):
    pred, fixed = locked
    wrong = pred != labels
    confident = fixed['ham'][0] <= .05
    result = dict(n=len(wrong), yanlis=int(wrong.sum()), dogru=int((~wrong).sum()),
                  guven_095=int(confident.sum()), guven_095_yanlis=int((confident & wrong).sum()))
    for key, (p, masks) in fixed.items():
        stats = dict(brier=round(float(np.mean((wrong.astype(float)-p)**2)), 8),
                     ortalama_risk=round(float(p.mean()), 8))
        for k, mask in masks.items():
            if full or k in ('sabit_80', 'gelistirme_80'):
                stats[k] = count(mask, wrong)
        result[key] = stats
    return result


def trial(x, y, seed):
    r = np.random.default_rng(seed+1000)
    base = train(x[:900], y[:900], seed)
    centers = np.stack([x[:900][y[:900] == k].mean(0) for k in range(10)])
    centers = centers.astype('<f4').astype(float)
    # Geçmiş örneklerde de ilk karar doğruluk bildiriminden önce alınır.
    oldpred, old = inspect(base, centers, noisy(x[900:1350], r))
    errors = (oldpred != np.tile(y[900:1350], 3)).astype(int)
    risk, head_n = learn(old, errors, seed)
    _, check = inspect(base, centers, noisy(x[1350:1530], r))
    thresholds = {key: float(np.sort(a)[round(.8*len(a))-1]) for key, a in risk(check).items()}
    probe = noisy(x[1530:], r)
    n = len(x[1530:])
    shifted = shift(probe[n:2*n], r.choice([-1, 1], n))
    order = r.permutation(len(probe))
    locked = {}
    for name, data, mult, tie in [
        ('ana', probe, 1., order), ('sahte_guven', probe, 4., order),
        ('orta', probe[n:2*n], 1., order[n:2*n]), ('kayma', shifted, 1., order[n:2*n])]:
        primary, inputs = inspect(base, centers, data, mult)
        locked[name] = lock(primary, risk(inputs), thresholds, tie)
    assert np.array_equal(locked['ana'][0], locked['sahte_guven'][0])
    assert np.array_equal(locked['orta'][0], locked['ana'][0][n:2*n])
    # Sınama etiketlerine ilk erişim. Ana tahminler ve bütün kararlar donduruldu.
    truth = y[1530:]
    scores = {k: measure(v, np.tile(truth, len(v[0])//n), seed == SEEDS.start)
              for k, v in locked.items()}
    return dict(baslangic=seed, gecmis_hata=int(errors.sum()), esik80={k:round(v,9) for k,v in thresholds.items()},
                alan_float32_bayt=dict(ana=4*sum(a.size for a in base), merkezler=4*centers.size,
                                       hata_basligi=4*head_n), kosullar=scores)


def run():
    x, y = load_digits(return_X_y=True)
    assert x.shape == (1797, 64) and len(np.unique(x, axis=0)) == len(x)
    roots = [trial(x, y, s) for s in SEEDS]
    return {'oturumlar': ['DK5-T02', 'DK5-T03'], 'ornek_sayilari': [900, 450, 180, 267],
            'gurultu': SIGMA, 'ana_tohum': SEEDS.start, 'tekrarlar': roots}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    args.output.write_text(json.dumps(run(), indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
