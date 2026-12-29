"""BAG-0005 · T06–T07. One reward per image. No location gradients."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'
import argparse
from pathlib import Path
import json
import numpy as np

BATCH, STEPS, TEST, H = 128, 256, 512, 16


def stripe(r, command):
    n = len(command)
    sign = r.choice([-1, 1], (n, 1, 1))
    y, x = np.indices((6, 8))
    wave = np.where(command[:, None, None] == 0, (-1)**y, (-1)**x)
    return (r.integers(82, 174, (n, 1, 1)) + sign*r.integers(34, 65, (n, 1, 1))*wave
            + r.integers(-5, 6, (n, 6, 8)))


def scene(r, n):
    i = np.arange(n)
    q = r.integers(0, 2, n)
    order = r.random((n, 6)).argsort(1)
    loc = order[:, :2]
    im = np.empty((n, 8, 12, 8), dtype=np.uint8)
    im[:, :, :6] = (r.integers(85, 171, (n, 8, 1, 1))
                     + r.integers(-65, 66, (n, 8, 6, 8)))
    for task in range(2):
        im[i, loc[:, task], :6] = stripe(r, np.full(n, task))
    # 24 independent comparisons in every region. No clue to their answer in the marker.
    base = r.integers(55, 201, (n, 8, 6, 4))
    delta = r.choice([-12, 12], size=base.shape)
    im[:, :, 6:, ::2] = base + delta
    im[:, :, 6:, 1::2] = base - delta
    return im, q, loc, order[:, 2]


def variants(r, base, q, loc, nuisance):
    i = np.arange(len(q))
    yield 'normal', base, loc
    bright = base.copy()
    bright[i, nuisance, :6] = np.where(np.indices((6, 8)).sum(0) % 2, 110, 255)
    yield 'bright', bright, loc
    mimic = base.copy()
    mimic[i, nuisance, :6] = stripe(r, q)
    yield 'mimic', mimic, loc
    moved = base.copy()
    perm = r.integers(0, 2, len(q))
    new = 6 + np.column_stack((perm, 1-perm))
    for k in (0, 1):
        moved[i, new[:, k]] = base[i, loc[:, k]]
        moved[i, loc[:, k]] = base[i, new[:, k]]
    yield 'moved', moved, new


def features(im):
    a = im[:, :, :6].astype(float)
    return np.stack(((a.mean((2, 3))-128)/64, a.std((2, 3))/64,
                     np.abs(np.diff(a, axis=2)).mean((2, 3))/96,
                     np.abs(np.diff(a, axis=3)).mean((2, 3))/96), axis=2)


def details(im):
    return (im[:, :, 6:, ::2] > im[:, :, 6:, 1::2]).reshape(len(im), 8, 24)


def pack(bits, loc, q, mode):
    # Two 3-bit address slots + 2-bit layout. Single-focus layouts 0 and 1 encode the task.
    i = np.arange(len(q))
    if mode == 'one':
        data = bits[i, loc]
        head = q*64 + loc
    else:
        head = (128 if mode == 'two' else 192) + loc[:, 0] + 8*loc[:, 1]
        if mode == 'two':
            data = bits[i[:, None], loc, :12].reshape(-1, 24)
        else:
            data = bits[:, :, :3].reshape(-1, 24)
    raw = np.column_stack((head, np.packbits(data, axis=1))).astype(np.uint8).tobytes()
    assert len(raw) == 4*len(q)
    return raw


def read(raw, q, fallback):
    a = np.frombuffer(raw, np.uint8).reshape(-1, 4)
    head = a[:, 0].astype(int)
    mode = int(head[0] >> 6)  # A minibatch of one layout may contain both task values.
    data = np.unpackbits(a[:, 1:], axis=1)
    ans = fallback.copy()
    i = np.arange(len(q))
    if mode < 2:
        assert np.all(head < 128)
        valid = (head >> 6) == q
        idx = np.where(valid, head & 7, -1)
        ans[valid] = data[valid]
        return idx, ans, 24
    assert np.all((head >> 6) == mode)
    idx = (head >> (3*q)) & 7
    count = 12 if mode == 2 else 3
    address = q if mode == 2 else idx
    ans[:, :count] = data.reshape(len(q), -1, count)[i, address]
    return idx, ans, count


def init(r):
    return [r.normal(0, .45, (5, H)), np.zeros(H), r.normal(0, .25, H)]


def forward(model, f, cmd):
    w, b, v = model
    x = np.concatenate((f, np.broadcast_to(cmd[:, None, None], f.shape[:2]+(1,))), axis=2)
    h = np.tanh(x @ w + b)
    return x, h, h @ v


def step(state, f, cmd, u, reward_fn, t, permutation=None, entropy=0.):
    model, m, v = state
    x, h, logits = forward(model, f, cmd)
    p = np.exp(logits-logits.max(1, keepdims=True))
    p /= p.sum(1, keepdims=True)
    action = (np.cumsum(p, axis=1) < u[:, None]).sum(1)
    reward = reward_fn(action)
    if permutation is not None:
        reward = reward[permutation]
    # REINFORCE. The only learning signal is the binary result of the sampled action.
    e = (np.eye(8)[action]-p)*((reward-.5)/len(action))[:, None]
    if entropy:
        logp = np.log(p)
        e -= entropy*p*(logp-(p*logp).sum(axis=1, keepdims=True))/len(action)
    dh = e[:, :, None]*model[2]*(1-h*h)
    grads = (x.reshape(-1, 5).T @ dh.reshape(-1, H), dh.sum((0, 1)),
             h.reshape(-1, H).T @ e.ravel())
    for a, mm, vv, g in zip(model, m, v, grads):
        mm[:] = .9*mm+.1*g
        vv[:] = .999*vv+.001*g*g
        a += .025*(mm/(1-.9**t))/(np.sqrt(vv/(1-.999**t))+1e-8)
    return int(reward.sum())


def freeze(model):
    raw = b''.join(a.astype('<f4').tobytes() for a in model)
    p = np.frombuffer(raw, dtype='<f4').astype(float)
    restored = [p[:5*H].reshape(5, H), p[5*H:6*H], p[6*H:]]
    assert len(raw) == 7*H*4 and b''.join(a.astype('<f4').tobytes() for a in restored) == raw
    return restored


def train(seed, extra=False):
    r = np.random.default_rng(seed)
    original = init(r)
    states = [[[a.copy() for a in original], *[[np.zeros_like(a) for a in original]
                                                for _ in range(2)]] for _ in range(2)]
    rewards = np.zeros((2, 4), dtype=int)
    i = np.arange(BATCH)
    for t in range(1, STEPS+1):
        im, q, loc, _ = scene(r, BATCH)
        f, bits = features(im), details(im)
        u, permutation = r.random(BATCH), r.permutation(BATCH)
        asked = r.integers(0, 24, BATCH)

        def reward(action):
            raw = pack(bits, action, q, 'one')
            _, answers, _ = read(raw, q, np.zeros((BATCH, 24), dtype=np.uint8))
            return answers[i, asked] == bits[i, loc[i, q], asked]

        for j, state in enumerate(states):
            rewards[j, (t-1)//64] += step(
                state, f, 2*q-1, u, reward, t,
                permutation if j and not extra else None, .10 if j and extra else 0.)
    return [freeze(state[0]) for state in states]+[freeze(original)], rewards.tolist()


def by_task(loc, candidate, q):
    i = np.arange(len(q))
    hit = candidate == loc[i, q]
    return {str(k):dict(n=int((q == k).sum()), located=int((hit & (q == k)).sum()))
            for k in (0, 1)}


def audit_after(raw, q, loc, bits):
    """Post hoc only. Inspect the physical record independently of the task gate."""
    rows = np.frombuffer(raw, np.uint8).reshape(-1, 4)
    saved = rows[:, 0] & 7
    payload = np.unpackbits(rows[:, 1:], axis=1)
    i = np.arange(len(q))
    assert np.array_equal(rows[:, 0] >> 6, q)
    assert np.array_equal(payload, bits[i, saved])
    original = saved == loc[i, q]
    other = saved == loc[i, 1-q]
    assert not (original & other).any()
    # The marker 2 cannot occur in a binary payload. It makes rejected reads observable.
    sentinel = np.full_like(payload, 2)
    decoded, out, _ = read(raw, 1-q, sentinel)
    assert np.all(decoded == -1) and np.array_equal(out, sentinel)
    same_bit = payload == bits[i, loc[i, 1-q]]
    assert same_bit[other].all()
    return dict(scenes=len(q), original=int(original.sum()), new_target=int(other.sum()),
                neither=int((~original & ~other).sum()), usable_but_blocked=int(24*other.sum()),
                used_after_change=int((out != 2).sum()),
                ungated_right=int(same_bit.sum()),
                ungated_right_other_address=int(same_bit[~other].sum()))


def test(models, seed, audit):
    r = np.random.default_rng(seed)
    base, q, pos, nuisance = scene(r, TEST)
    i = np.arange(TEST)
    guess = r.integers(0, 2, (TEST, 24), dtype=np.uint8)
    random = r.integers(0, 8, TEST)
    results = {}
    for condition, im, loc in variants(r, base, q, pos, nuisance):
        f, bits = features(im), details(im)
        target = bits[i[:, None], loc]
        picks = np.column_stack([forward(models[0], f, np.full(TEST, c))[2].argmax(1)
                                 for c in (-1, 1)])
        direction = f[:, :, 2] - f[:, :, 3]
        selected = {
            'policy': picks[i, q], 'random': random, 'brightest': f[:, :, 0].argmax(1),
            'variance': f[:, :, 1].argmax(1),
            'direction': (direction*(1-2*q[:, None])).argmax(1),
            'untrained': forward(models[2], f, 2*q-1)[2].argmax(1),
            'shuffled': forward(models[1], f, 2*q-1)[2].argmax(1),
            'off': np.zeros(TEST, dtype=int),
            'no_command': forward(models[0], f, np.zeros(TEST))[2].argmax(1),
            'oracle': loc[i, q]}
        packets = {name:pack(bits, idx, q, 'one') for name, idx in selected.items()}
        packets.update(equal=pack(bits, picks, q, 'equal'), split=pack(bits, picks, q, 'two'),
                       oracle_split=pack(bits, loc, q, 'two'))
        audit[condition] = audit_after(packets["policy"], q, loc, bits)
        group = {}
        if condition == "normal":
            command = by_task(loc, selected["policy"], q)
        for name, blob in packets.items():
            row = {}
            for label, query in [('same', q), ('changed_after', 1-q)]:
                idx, ans, length = read(blob, query, guess)
                independent = read(blob[20:24], query[5:6], guess[5:6])
                assert independent[0][0] == idx[5] and np.array_equal(independent[1][0], ans[5])
                matched = idx == loc[i, query]
                correct = ans == target[i, query]
                assert correct[matched, :length].all()
                row[label] = dict(right=int(correct.sum()), located=int(matched.sum()),
                                  retained=int(matched.sum()*length))
            group[name] = row
        alternate = pack(bits, picks[i, 1-q], 1-q, 'one')
        idx, ans, length = read(alternate, 1-q, guess)
        matched = idx == loc[i, 1-q]
        group['policy']['changed_before'] = dict(right=int((ans == target[i, 1-q]).sum()),
                        located=int(matched.sum()), retained=int(matched.sum()*length))
        assert group['oracle']['same']['retained'] == TEST*24
        results[condition] = group
    assert results['moved']['policy'] == results['normal']['policy']
    return results, command


def extra_test(seed, audit):
    models, scores = train(53000+seed, extra=True)
    r = np.random.default_rng(54000+seed)
    im, q, loc, nuisance = scene(r, TEST)
    f, bits = features(im), details(im)
    i = np.arange(TEST)
    result = {}
    for j, name in enumerate(('baseline', 'entropy')):
        idx = forward(models[j], f, 2*q-1)[2].argmax(1)
        raw = pack(bits, idx, q, 'one')
        audit[name] = {'normal':audit_after(raw, q, loc, bits)}
        saved, answers, _ = read(raw, q, np.zeros((TEST, 24), dtype=np.uint8))
        assert np.array_equal(idx, saved)
        result[name] = dict(right=int((answers == bits[i, loc[i, q]]).sum()),
                            located=int((saved == loc[i, q]).sum()), by_task=by_task(loc, saved, q))
    for cond, altered, newloc in variants(r, im, q, loc, nuisance):
        if cond == 'normal':
            continue
        for j, name in enumerate(('baseline', 'entropy')):
            idx = forward(models[j], features(altered), 2*q-1)[2].argmax(1)
            b = details(altered)
            packet = pack(b, idx, q, 'one')
            audit[name][cond] = audit_after(packet, q, newloc, b)
            saved, answers, _ = read(packet, q, np.zeros((TEST, 24), dtype=np.uint8))
            result[name][cond] = dict(right=int((answers == b[i, newloc[i, q]]).sum()),
                                      located=int((saved == newloc[i, q]).sum()))
    return dict(train_seed=53000+seed, test_seed=54000+seed, reward_blocks=scores, scores=result)


def summed(items):
    if isinstance(items[0], dict):
        return {k:summed([x[k] for x in items]) for k in items[0]}
    return sum(items)


def run():
    rows = []
    primary_audit, extra_audit = [{} for _ in range(8)], [{} for _ in range(8)]
    for k in range(1, 9):
        models, rewards = train(51000+k)
        scores, command = test(models, 52000+k, primary_audit[k-1])
        rows.append(dict(train_seed=51000+k, test_seed=52000+k, reward_blocks=rewards,
                         scores=scores, by_task=command))
    wins = {}
    for baseline in ['random', 'equal', 'direction']:
        def gap(row):
            a = row['scores']['normal']
            return a['policy']['same']['right']-a[baseline]['same']['right']
        wins[baseline] = sum(10*gap(x) >= TEST*24 for x in rows)
    extra = [extra_test(k, extra_audit[k-1]) for k in range(1, 9)]
    return dict(model_bytes=7*H*4, record_bytes=4, train_per_seed=BATCH*STEPS,
                scenes_per_condition=TEST*8, questions_per_condition=TEST*8*24,
                wins_by_10pp=wins, total=summed([x['scores'] for x in rows]), runs=rows,
                extra=dict(total=summed([x['scores'] for x in extra]), runs=extra),
                posthoc=dict(primary=dict(total=summed(primary_audit), runs=primary_audit),
                             extra=dict(total=summed(extra_audit), runs=extra_audit)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Doğrulamalar etkin olmalıdır.")
    args.output.write_text(json.dumps(run(), indent=2, allow_nan=False)+'\n', encoding='utf-8')
