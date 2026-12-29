"""BAG-0006 · T07–08. Synthetic active sensing, 8 remembered bytes, 64+16 samples."""
import os
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
import argparse
from pathlib import Path
import json
import numpy as np

H, K, STEPS, BATCH, N = 16, 8, 256, 128, 2048
SIMPLE = ("mean", "median", "trim", "equal", "trim_pool")


def samples(x):
    return np.rint(x).clip(0, 255).astype(np.uint8)


def world(r, n):
    """Draw the potential sensor outcomes before selection. Only queried entries are read."""
    i = np.arange(n)
    base = r.integers(70, 191, (n, K))
    old = samples(base[:, :, None] + r.normal(0, 6, (n, K, 64)))
    packet = samples(old.mean(2)).tobytes()
    assert len(packet) == n*8
    reference = np.frombuffer(packet, np.uint8).reshape(n, K).astype(float)
    location = r.integers(0, K, n)
    direction = r.choice([-1, 1], size=n)
    direction[r.permutation(n)[:n//2]] = 0
    truth = direction*(location+1)
    spot = np.zeros_like(base)
    spot[i, location] = direction
    first = base[:, :, None] + r.normal(0, 6, (n, K, 8))
    later = base[:, :, None] + r.normal(0, 6, (n, K, 16))
    nuisance = r.integers(0, K, n)
    sign = r.choice([-1, 1], size=n)
    points = r.random((n, 8)).argsort(axis=1)[:, :2]

    def observe(contrast=5, flash=False):
        brief = first + contrast*spot[:, :, None]
        if flash:
            brief[i, nuisance] += 5*sign[:, None]
        else:
            brief[i[:, None], nuisance[:, None], points] += 24*sign[:, None]
        x = samples(brief)-reference[:, :, None]
        y = samples(later+contrast*spot[:, :, None])-reference[:, :, None]
        return x, y

    # A persistent offset starts after the reference. A new detector removes that offset.
    def alternate_detector():
        return samples(later)-reference[:, :, None]
    return truth, observe, alternate_detector


def summary(x):
    z = np.sort(x, axis=2)
    center = z[:, :, 2:-2].mean(2)
    median = (z[:, :, 3]+z[:, :, 4])/2
    mean = x.mean(2)
    f = np.stack((np.abs(mean)/5, np.abs(median)/5, np.abs(center)/5,
                  x.std(2)/6, np.abs(np.sign(x).mean(2)), (z[:, :, -1]-z[:, :, 0])/20), 2)
    return f, mean, median, center


def init(r):
    return [r.normal(0, .35, (6, H)), np.zeros(H), r.normal(0, .25, H)]


def forward(model, f):
    w, b, v = model
    h = np.tanh(f @ w+b)
    return h, h @ v


def choose(idx, value, threshold):
    return np.where(np.abs(value) >= threshold, (idx+1)*np.sign(value), 0).astype(int)


def learn(state, f, uniform, get_reward, t, shuffle=None):
    """The policy receives one binary outcome, no correct spatial label."""
    model, m, v = state
    h, score = forward(model, f)
    p = np.exp(score-score.max(axis=1, keepdims=True))
    p /= p.sum(axis=1, keepdims=True)
    action = (p.cumsum(1) < uniform[:, None]).sum(1)
    reward = get_reward(action)
    if shuffle is not None:
        reward = reward[shuffle]
    # Score-function gradient with fixed baseline and entropy bonus.
    logp = np.log(p)
    e = ((np.eye(K)[action]-p)*(reward-.5)[:, None]
         - .02*p*(logp-(p*logp).sum(1, keepdims=True)))/BATCH
    dh = e[:, :, None]*model[2]*(1-h*h)
    grads = (f.reshape(-1, 6).T @ dh.reshape(-1, H), dh.sum((0, 1)),
             h.reshape(-1, H).T @ e.ravel())
    for param, a, b, g in zip(model, m, v, grads):
        a[:] = .9*a+.1*g
        b[:] = .999*b+.001*g*g
        param += .018*(a/(1-.9**t))/(np.sqrt(b/(1-.999**t))+1e-8)
    return int(reward.sum())


def freeze(model):
    packet = b''.join(a.astype('<f4').tobytes() for a in model)
    assert len(packet) == 512
    p = np.frombuffer(packet, '<f4').astype(float)
    return [p[:6*H].reshape(6, H), p[6*H:7*H], p[7*H:]]


def train(seed):
    r = np.random.default_rng(seed)
    w = init(r)
    states = [([a.copy() for a in w], [np.zeros_like(a) for a in w],
               [np.zeros_like(a) for a in w]) for _ in range(2)]
    logs = np.zeros((2, 4), dtype=int)
    for t in range(1, STEPS+1):
        truth, observe, _ = world(r, BATCH)
        x, later = observe()
        f = summary(x)[0]
        u, perm = r.random(BATCH), r.permutation(BATCH)

        def reward(action):
            extra = later[np.arange(BATCH), action]
            return choose(action, extra.mean(1), 3) == truth

        for j, state in enumerate(states):
            logs[j, (t-1)//64] += learn(state, f, u, reward, t, perm if j else None)
    return [freeze(s[0]) for s in states], logs.tolist()


def candidates(models, x, later, coin, oracle):
    i = np.arange(len(x))
    f, avg, median, center = summary(x)
    actions = {'policy':forward(models[0], f)[1].argmax(1),
               'shuffled':forward(models[1], f)[1].argmax(1),
               'random':coin, 'mean':np.abs(avg).argmax(1), 'median':np.abs(median).argmax(1),
               'trim':np.abs(center).argmax(1), 'oracle_location':oracle}
    out = {k:(a, later[i, a].mean(1)) for k, a in actions.items()}
    # Pool four central readings in the preview and all 16 additional ones.
    for k in ('trim', 'policy'):
        addr = actions[k]
        out[k+'_pool'] = addr, (4*center[i, addr]+16*out[k][1])/20
    # Spatially equal second scan. No unqueried later samples are used.
    all_ten = np.concatenate((x, later[:, :, :2]), axis=2)
    even = np.sort(all_ten, axis=2)[:, :, 2:-2].mean(2)
    j = np.abs(even).argmax(1)
    out['equal'] = j, even[i, j]
    j = actions['trim']
    out['preview'] = j, center[i, j]
    j = actions['policy']
    out['replay'] = j, np.tile(x[i, j], (1, 2)).mean(1)
    return out


def oracle(truth, coin):
    return np.where(truth != 0, np.abs(truth)-1, coin)


def thresholds(models, seed):
    r = np.random.default_rng(seed)
    truth, observe, _ = world(r, N)
    coin = r.integers(0, K, N)
    data = candidates(models, *observe(), coin, oracle(truth, coin))
    grid = np.arange(40, -1, -1)/4
    return {k:float(grid[(choose(j, value, grid[:, None]) == truth).sum(1).argmax()])
            for k, (j, value) in data.items()}


def count(truth, address, pred):
    signal = truth != 0
    alarm = pred != 0
    wrong_site = np.abs(pred) != np.abs(truth)
    counts = dict(located=(signal & (address+1 == np.abs(truth))).sum(),
                  hit=(signal & (truth == pred)).sum(), missed=(signal & ~alarm).sum(),
                  wrong_site=(signal & alarm & wrong_site).sum(),
                  wrong_sign=(signal & alarm & ~wrong_site & (truth != pred)).sum(),
                  false_alarm=(~signal & alarm).sum(), quiet=(~signal & ~alarm).sum(),
                  right=(truth == pred).sum())
    assert sum(counts[k] for k in ('hit', 'missed', 'wrong_site', 'wrong_sign')) == N//2
    assert counts['false_alarm']+counts['quiet'] == N//2
    return {k:int(v) for k,v in counts.items()}


def evaluate(models, limits, seed):
    r = np.random.default_rng(seed)
    truth, observe, alternative = world(r, N)
    coin = r.integers(0, K, N)
    exact = oracle(truth, coin)
    cases, comparisons = {}, {}
    for key, (x, later) in [('normal', observe()), ('weak', observe(2)), ('flash', observe(flash=True))]:
        data = candidates(models, x, later, coin, exact)
        cases[key] = {k:count(truth, j, choose(j, y, limits[k])) for k,(j,y) in data.items()}
        exact_predictions = {k:choose(j, y, limits[k]) == truth for k,(j,y) in data.items()}
        comparisons[key] = {}
        for a, b in [('policy','trim'), ('policy','trim_pool'), ('policy_pool','trim_pool')]:
            ca, cb = exact_predictions[a], exact_predictions[b]
            comparisons[key][a+'_vs_'+b] = dict(a_only=int((ca & ~cb).sum()),
                                                b_only=int((cb & ~ca).sum()))
        if key != 'normal':
            continue
        # Paired twins are the same nonzero offset and noise, but in the twin the
        # scene is unchanged. All sensor samples match until the detector changes.
        keep = truth != 0
        paired = {}
        first_clean, later_clean = observe(0)
        sensor_offset = np.zeros((N, K, 1))
        sensor_offset[np.arange(N), exact, 0] = 5*np.sign(truth)
        first_fault = first_clean + sensor_offset
        later_fault = later_clean + sensor_offset
        assert np.array_equal(first_fault, x) and np.array_equal(later_fault, later)
        fixed_detector = candidates(models, first_fault, later_fault, coin, exact)
        # Post hoc sensitivity. The second sensor still has a two-level common bias.
        partial_detector = candidates(models, first_fault, later_clean+2*np.sign(sensor_offset), coin, exact)
        partial = {}
        new_detector = candidates(models, first_fault, alternative(), coin, exact)
        for k,(j,y) in data.items():
            j1, y1 = fixed_detector[k]
            ja, ya = partial_detector[k]
            partial[k] = int((choose(ja, ya, limits[k])[keep] != 0).sum())
            j2, y2 = new_detector[k]
            if k != 'equal':  # Equal sampling chooses the address after all 80 measurements.
                assert np.array_equal(j2, j)
            scene = choose(j, y, limits[k])[keep]
            same = choose(j1, y1, limits[k])[keep]
            assert np.array_equal(scene, same)
            moved = choose(j2, y2, limits[k])[keep]
            correct = scene == truth[keep]
            assert int(correct.sum()) + int((same == 0).sum()) <= N//2
            paired[k] = dict(true_hits=int(correct.sum()), fixed_false=int((same != 0).sum()),
                             shifted_false=int((moved != 0).sum()),
                             fixed_right=int(correct.sum()+(same == 0).sum()),
                             shifted_right=int(correct.sum()+(moved == 0).sum()))
    return dict(**cases, twins=paired, comparisons=comparisons, residual_offset_false=partial)


def total(rows):
    if isinstance(rows[0], dict):
        return {k:total([a[k] for a in rows]) for k in rows[0]}
    return sum(rows)


def run():
    runs = []
    for i in range(1, 9):
        models, logs = train(61000+i)
        limits = thresholds(models, 62000+i)
        scores = evaluate(models, limits, 63000+i)
        runs.append(dict(seeds=[61000+i, 62000+i, 63000+i], thresholds=limits,
                         training_rewards=logs, scores=scores))
    normal = [x['scores']['normal'] for x in runs]
    wins = sum(10*(x['policy']['right']-x['random']['right']) >= N for x in normal)
    beats = sum(x['policy']['right'] > max(x[k]['right'] for k in SIMPLE) for x in normal)
    totals = total([x['scores'] for x in runs])
    return dict(train_per_seed=BATCH*STEPS, dev_per_seed=N, test_per_seed=N, runs=runs,
                model_bytes=512, reference_bytes=8, reference_samples=512,
                test_samples=80, preview_or_replay_samples=64, simple_methods=list(SIMPLE),
                totals=totals, wins_vs_random_10pp=wins, wins_vs_best_simple=beats)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', required=True, type=Path)
    args = ap.parse_args()
    if not __debug__:
        raise RuntimeError("Doğrulama açık olmalı.")
    args.output.write_text(json.dumps(run(), indent=2, allow_nan=False)+'\n', encoding='utf-8')
