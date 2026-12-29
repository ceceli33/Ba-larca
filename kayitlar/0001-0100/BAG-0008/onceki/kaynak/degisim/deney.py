"""DK6-T05–T06. Aynı başlangıçlı iki dünyada nedensel kayıt ve geri okuma."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[key] = '1'
import argparse
from pathlib import Path
import json
import numpy as np

T, BITS = 88, 64
SEEDS = tuple(range(60521, 60529))
DURATIONS = (0, 1, 2, 4, 8, 16, 24)
RULES = (4, 8, 12, 16, 24)


def sample(n, seed):
    r = np.random.default_rng(seed)
    return (r.integers(0, 2, (n, BITS), dtype=np.uint8).astype(bool),
            r.integers(16, 32, n), r.random((n, BITS)).argsort(1).argsort(1),
            r.random((n, T, BITS), dtype=np.float32))


def material(stream, size, noise):
    a, start, rank, u = stream
    delta = rank < np.broadcast_to(size, start.shape)[:, None]
    assert np.all(delta.sum(1) == size)
    return a, start, delta, u < noise


def observe(scene, length):
    a, start, delta, noise = scene
    age = np.arange(T)[None, :] - start[:, None]
    changed = (age >= 0) & (age < np.broadcast_to(length, start.shape)[:, None])
    x = a[:, None, :] ^ noise ^ (changed[:, :, None] & delta[:, None, :])
    return x, changed


def counts(cumulative, width):
    # Olmayan geçmiş A ile doldurulur, fark sayısı sıfır.
    c = cumulative.copy()
    c[:, width:] -= cumulative[:, :-width]
    return c


def features(x, a, tuning=False):
    """Her sırada sadece mevcut ve daha önceki gözlemler kullanılır."""
    mismatch = (x ^ a[:, None, :]).astype(np.uint8)
    acc = mismatch.cumsum(1, dtype=np.uint8)  # T=88 olduğundan taşmaz.
    cols, rules = [], {}
    for w in (1, 2, 4, 8, 16):
        c = counts(acc, w)
        maxima = np.partition(c, -2, axis=2)[:, :, -2:]
        cols.extend([c.sum(2), maxima[:, :, 1], maxima[:, :, 0], (2*c > w).sum(2)])
        if w == 1:
            rules['tek'] = cols[0]
        if w in RULES:
            rules['p'+str(w)] = maxima[:, :, 1]
    if tuning:
        for w in (12, 24):
            rules['p'+str(w)] = counts(acc, w).max(2)
    return np.stack(cols, axis=2).astype(float), rules


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -40, 40)))


def fit(x, y):
    r = np.random.default_rng(60502)
    mu, sd = x.mean(0), np.maximum(x.std(0), .01)
    z = (x-mu)/sd
    par = [r.normal(size=(20, 8))/np.sqrt(20), np.zeros(8),
           r.normal(size=8)/np.sqrt(8), np.zeros(1)]
    m, v = [[np.zeros_like(p) for p in par] for _ in range(2)]
    step = 0
    for _ in range(24):
        for i in np.split(r.permutation(len(x)), len(x)//256):
            h = np.tanh(z[i] @ par[0] + par[1])
            e = (sigmoid(h @ par[2] + par[3]) - y[i])/len(i)
            b = e[:, None] * par[2] * (1-h*h)
            step += 1
            for j, g in enumerate((z[i].T @ b, b.sum(0), h.T @ e, e.sum())):
                m[j] = .9*m[j] + .1*g
                v[j] = .999*v[j] + .001*g*g
                par[j] -= .005*m[j]/(1-.9**step)/(np.sqrt(v[j]/(1-.999**step))+1e-8)
    mu, sd, w, b, u, c = [p.astype('<f4').astype(float) for p in (mu, sd, *par)]
    return lambda a: sigmoid(np.tanh((a-mu)/sd @ w + b) @ u + c)


def train():
    r = np.random.default_rng(60500)
    sizes = r.choice([1, 2, 4], 2048)
    lengths = r.choice([0, 1, 2, 4, 32, 32, 32, 32], 2048)
    scene = material(sample(2048, 60501), sizes, .05)
    x, active = observe(scene, lengths)
    target = active & (lengths[:, None] == 32)
    f, _ = features(x, scene[0])
    # Eşit aralıklı alt örnekleme. İlk 0–3 adım arası başlangıç rastgele.
    keep = np.arange(T)[None, :] % 4 == r.integers(4, size=(2048, 1))
    x, y = f[keep], target[keep].astype(float)
    assert len(y) == 45056
    return {'ag': fit(x, y), 'karisik': fit(x, r.permutation(y))}


def scores(x, a, nets):
    f, rules = features(x, a, True)
    return {**rules, **{k: np.round(fn(f), 10) for k, fn in nets.items()}}


def first(s, threshold):
    fire = s > threshold
    return np.where(fire.any(1), fire.argmax(1), T)


def delay(when, start):
    age = when-start+1
    return np.where((age > 0) & (age <= 32), age, 33)


def tune(nets):
    r = np.random.default_rng(60503)
    neg = material(sample(1024, 60504), r.choice([1, 2, 4], 1024), .05)
    pos = material(sample(1024, 60505), r.choice([1, 2, 4], 1024), .05)
    xn, _ = observe(neg, r.choice([0, 1, 2, 4], 1024))
    xp, _ = observe(pos, 32)
    bad = scores(xn, neg[0], nets)
    good = scores(xp, pos[0], nets)
    choices = {}
    for k in bad:
        threshold = float(np.sort(bad[k].max(1))[-52])
        fa = int((first(bad[k], threshold) < T).sum())
        loss = int(delay(first(good[k], threshold), pos[1]).sum())
        assert fa <= 51
        choices[k] = dict(esik=threshold, yanlis_alarm=fa, kayip_toplam=loss, ortalama=loss/1024)
    best = min(('p'+str(w) for w in RULES), key=lambda k: choices[k]['kayip_toplam'])
    return choices, best


def freeze(x, a, when):
    # İlk ölçümden önce A kabul edilir. Alarm yoksa yeni kayıt yoktur.
    diff = (x ^ a[:, None, :]).astype(np.uint8)
    s = counts(diff.cumsum(1, dtype=np.uint8), 8)
    changed = s[np.arange(len(x)), np.minimum(when, T-1)] > 4
    candidate = a ^ (changed & (when < T)[:, None])
    raw = np.packbits(np.stack((a, candidate), axis=1), axis=2)
    assert raw.nbytes == 16 * len(a)
    return np.unpackbits(raw, axis=2).astype(bool)


def read(x, stored, when, at, mode):
    """Dört son ölçüye Hamming uzaklığı. İstenen gerçek cevap burada yok."""
    original, new = stored[:, 0], stored[:, 1]
    written = when <= at
    if mode == 'donuk':
        return original, np.zeros(len(x), bool)
    if mode == 'ez':
        return np.where(written[:, None], new, original), np.zeros(len(x), bool)
    view = x[np.arange(len(x))[:, None], at[:, None]-np.arange(4)]
    da = (view != original[:, None]).sum((1, 2))
    db = (view != new[:, None]).sum((1, 2))
    reject = written & (da == db) & (original != new).any(1)
    return np.where((written & (db < da))[:, None], new, original), reject


def memory(x, a, delta, start, when):
    b = a ^ delta
    stored = freeze(x, a, when)
    assert np.array_equal(stored[:, 0], a)
    opened = when < T
    identical = (stored[:, 1] == a).all(1)
    exact = (stored[:, 1] == b).all(1)
    result = dict(alarm=int(opened.sum()), tekrar_a=int((opened & identical).sum()),
                  tam_b=int(exact.sum()), b_sirasinda_tam_b=int((exact & (delay(when,start)<=32)).sum()),
                  diger=int((opened & ~identical & ~exact).sum()))
    for mode in ('arsiv', 'ez', 'donuk'):
        hits, row = {}, {}
        for name, n in [('B16',16),('B32',32),('A1',33),('A4',36),('A8',40),('A16',48)]:
            pred, abstain = read(x, stored, when, start+n-1, mode)
            gold = b if n <= 32 else a
            hits[name] = (pred == gold).all(1) & ~abstain
            right, ret = int(hits[name].sum()), int(abstain.sum())
            row[name] = [right, len(x)-right-ret, ret]
        row['B32_ve_A8'] = int((hits['B32'] & hits['A8']).sum())
        assert mode == 'arsiv' or row['B32_ve_A8'] == 0
        result[mode] = row
    return result


def distribution(when, start):
    duration = delay(when, start)
    found = duration < 33
    before = when < start
    late = (when >= start+32) & (when < T)
    never = when == T
    assert np.all(before.astype(int) + found + late + never == 1)
    return dict(n=len(start), erken=int(before.sum()), gec=int(late.sum()), alarmsiz=int(never.sum()),
                kacirilan=int((~found).sum()), tespit=int(found.sum()),
                ilk_adim={str(k): int((duration <= k).sum()) for k in [1, 4, 8, 16, 24, 32]},
                gecikme_toplam=int(duration[found].sum()), kayip_toplam=int(duration.sum()),
                gecikme=round(float(duration[found].mean()), 5) if found.any() else None,
                kayip=round(float(duration.mean()), 5))


def run_condition(scene, nets, choices, best):
    a, start, delta, _ = scene
    true_x, _ = observe(scene, 32)
    ref = scores(true_x, a, nets)
    methods = {'tek':'tek', 'sekiz':'p8', 'secilen':best, 'ag':'ag', 'karisik':'karisik'}
    alarms = {k: first(ref[v], choices[v]['esik']) for k, v in methods.items()}
    result = {}
    for k, when in alarms.items():
        row = dict(kalici=distribution(when,start), bellek=memory(true_x,a,delta,start,when), gecici={})
        row['tohumlar'] = [distribution(w,s)['kayip_toplam'] for w,s in
                           zip(np.split(when,8),np.split(start,8))]
        result[k] = row
    for length in DURATIONS:
        x, _ = observe(scene, length)
        current = scores(x, a, nets)
        prefix = np.arange(T)[None, :] < (start+length)[:, None]
        assert np.array_equal(x[prefix], true_x[prefix])
        for k, v in methods.items():
            when = first(current[v], choices[v]['esik'])
            assert np.array_equal(current[v][prefix], ref[v][prefix])
            # Aynı başlangıç boyunca kararlar eşit olmalı.
            assert np.array_equal(np.minimum(when, start+length), np.minimum(alarms[k], start+length))
            early = when < start
            within = (when >= start) & (when < start+length)
            after = (when >= start+length) & (when < T)
            written = freeze(x, a, when)[:, 1]
            result[k]['gecici'][str(length)] = dict(yanlis_alarm=int((when<T).sum()),
                once=int(early.sum()), surerken=int(within.sum()), sonra=int(after.sum()),
                degisen_kayit=int((written != a).any(1).sum()))
            assert within.sum() == (delay(alarms[k], start)<=length).sum()
    return result


def confirm(nets, choices, best):
    """İlk gözlemler sonrasında eklenen denetim. Yeni başlangıç, sabit model ve eşik."""
    extra_seeds = tuple(range(60621, 60629))
    stream = tuple(np.concatenate(samples) for samples in zip(*(sample(128,s) for s in extra_seeds)))
    output = {'tohumlar': extra_seeds}
    for noise in (5, 12):
        scene = material(stream, 2, noise/100)
        a, start = scene[:2]
        report = {'ag': {}, 'secilen': {}}
        for length in (0, 4, 8, 16, 24, 32):
            x, _ = observe(scene, length)
            points = scores(x, a, nets)
            for key, method in [('ag','ag'), ('secilen',best)]:
                initial = first(points[method], choices[method]['esik'])
                for wait in (0, 4, 8, 16):
                    # Bekleme sırasında yeni bir alarma izin verme. Süre dolunca
                    # son sekiz okumanın çoğunluğu A ile aynıysa açma.
                    when = np.minimum(initial+wait, T)
                    novel = (freeze(x, a, when)[:, 1] != a).any(1)
                    commit = np.where(novel, when, T)
                    row = report[key].setdefault(str(wait), {'gecici_yazma': {}})
                    if length == 32:
                        row['kalici'] = distribution(commit, start)
                        row['bellek'] = memory(x, a, scene[2], start, commit)
                    else:
                        row['gecici_yazma'][str(length)] = int((commit < T).sum())
        output[str(noise)] = report
    return output


def replay(nets, choices):
    """Sonradan eklenen tek adımlı kontrol. Gelecek örneklere erişim yok."""
    scene = material(sample(32, 60650), 2, .05)
    a, start, delta, _ = scene
    stream, _ = observe(scene, 32)
    # Her adımda 16 satırlık dairesel fark geçmişinden yeniden say.
    raw = np.zeros((len(a), 16, 8), dtype=np.uint8)
    elapsed = np.full(len(a), T, int)
    original = np.packbits(a, axis=1)
    bank = original.copy()
    per_step = []
    for t, current in enumerate(stream.transpose(1, 0, 2)):
        raw[:, t % 16] = np.packbits(current ^ a, axis=1)
        cols = []
        for width in [1, 2, 4, 8, 16]:
            window = raw[:, (t-np.arange(width)) % 16]
            votes = np.unpackbits(window, axis=2).sum(1)
            largest = np.sort(votes, axis=1)
            cols.extend([votes.sum(1), largest[:, -1], largest[:, -2], (2*votes>width).sum(1)])
            if width == 8:
                candidate = np.packbits(votes>4, axis=1) ^ original
        q = np.round(nets['ag'](np.column_stack(cols)), 10)
        per_step.append(q)
        accept = (elapsed == T) & (q > choices['ag']['esik'])
        bank[accept] = candidate[accept]
        elapsed[accept] = t
    # Tam dizi ile hesaplanan sonuç yalnız bu noktada okunur.
    ref = scores(stream, a, nets)['ag']
    assert np.array_equal(np.column_stack(per_step), ref)
    assert np.array_equal(elapsed, first(ref, choices['ag']['esik']))
    assert np.array_equal(bank, np.packbits(freeze(stream, a, elapsed)[:, 1], axis=1))
    return dict(adim_puani=int(ref.size), ayni_karar=len(a), ayni_iz=len(a),
                gecmis_tampon_bayt=raw.nbytes//len(a))


def run():
    if not __debug__:
        raise RuntimeError("Python kontrollerini açık tutun.")
    nets = train()
    choices, best = tune(nets)
    stream = tuple(np.concatenate(batches) for batches in zip(*(sample(128,s) for s in SEEDS)))
    cases = {}
    for rate in (5, 12):
        for size in (2, 1, 4):
            scene = material(stream, size, rate / 100)
            cases[f'{rate}_{size}'] = run_condition(scene, nets, choices, best)
    return dict(tohumlar=SEEDS, egitim_adimi=45056, sure=T, isaret=BITS, secilen=best,
                gelistirme=choices, sonuclar=cases, ek=confirm(nets, choices, best),
                adim_denetimi=replay(nets, choices), okuma_alanlari=['dogru','yanlis','ret'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(), indent=2, ensure_ascii=False, sort_keys=True)+'\n', encoding='utf-8')
