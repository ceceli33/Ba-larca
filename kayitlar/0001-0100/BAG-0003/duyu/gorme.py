"""DK3-T03. Görev değişimine karşı iki bölgeye paylaştırılmış görsel bellek."""
import numpy as np

SEEDS = tuple(range(9051, 9059))
N = 128
CASES = ('plain', 'noise_tile', 'lookalike', 'shift')
RULES = ('even', 'variance', 'priority', 'reserve31', 'reserve22', 'four', 'auto')


def tiles(x):
    return x.reshape(-1, 4, 16, 4, 16).transpose(0, 1, 3, 2, 4).reshape(-1, 16, 16, 16)


def grow(x, k):
    return x.repeat(k, -2).repeat(k, -1)


def pool(x, k):
    return x.reshape(*x.shape[:-2], 16//k, k, 16//k, k).mean((-3, -1))


def panel(r):
    # Yatay şeridin içinde 32 sağ-sol karşılaştırması.
    phase = r.choice([-1, 1], (N, 1, 1))
    stripe = phase * (-1)**np.arange(8).reshape(1, 8, 1)
    base = 128 + stripe*r.integers(32, 65, (N, 1, 1)) + r.integers(-8, 9, (N, 8, 4))
    delta = r.integers(6, 35, (N, 8, 4))*r.choice([-1, 1], (N, 8, 4))
    x = np.stack([base+delta, base-delta], axis=-1).reshape(N, 8, 8)
    return grow(x, 2), np.sign(delta)


def scene(seed, condition):
    r = np.random.default_rng(seed)
    task = r.integers(2, size=N)
    loc = np.array([r.permutation(16)[:3] for _ in range(N)])
    x = grow(r.integers(74, 181, (N, 16, 4, 4)), 4)
    h, hbits = panel(r)
    v, vbits = panel(r)
    clone, _ = panel(r)
    lure = grow(r.choice([9, 246], (N, 8, 8)), 2)
    j = np.arange(N)
    x[j, loc[:, 0]], x[j, loc[:, 1]] = h, v.transpose(0, 2, 1)
    if condition == 'shift':
        x[j, loc[:, 0]] = np.roll(h, (1, 1), axis=(1, 2))
        x[j, loc[:, 1]] = np.roll(v.transpose(0, 2, 1), (1, 1), axis=(1, 2))
    if condition in ('noise_tile','shift'):
        x[j, loc[:, 2]] = lure
    if condition == 'lookalike':
        x[j, loc[:, 2]] = np.where(task[:, None, None] == 0, clone, clone.transpose(0, 2, 1))
    x += r.integers(-5, 6, x.shape)
    img = x.reshape(N, 4, 4, 16, 16).transpose(0, 1, 3, 2, 4).reshape(N, 64, 64).astype(np.uint8)
    assert np.array_equal(tiles(img), x)
    return img, task, loc, np.stack([hbits, vbits], axis=1)


def bits(x, width):
    x = np.asarray(x, dtype=np.int32).reshape(len(x), -1)
    assert np.all((x>=0) & (x<2**width))
    return ((x[..., None] >> np.arange(width-1, -1, -1)) & 1).reshape(len(x), -1)


def quant(x, width):
    return np.rint(x*((2**width-1)/255))


def levels(x, width):
    flat = x.reshape(len(x), -1)
    low = flat.min(1)
    high = flat.max(1)
    for _ in range(3):
        lim = ((low+high)*.5)[:, None]
        small = flat <= lim
        low = (flat*small).sum(1)/np.maximum(1, small.sum(1))
        high = (flat*~small).sum(1)/np.maximum(1, (~small).sum(1))
    lut = quant(np.stack([low, high], 1), width)
    mask = flat > (lut.mean(1)*255/(2**width-1))[:, None]
    return lut, mask


def choose(g, task):
    # Yatay şeritlerde satır ortalamaları arasındaki fark büyüktür.
    row = np.std(g.mean(-1), axis=2)
    col = np.std(g.mean(-2), axis=2)
    diff = row - col
    scores = np.where(task[:, None] == 0, diff, -diff)
    seq = np.argsort(-scores, axis=1, kind="stable")
    return seq[:, 0], seq[:, -1], seq[:, [0, 1, -1, -2]]


def code(g, idx, alt, mode):
    # Tüm kiplerde ilk iki bit kayıt türünü gösterir.
    n = len(g)
    a = np.arange(n)
    fields = [bits(np.full(n, mode), 2), bits(idx, 4)]
    keep = np.ones((n, 16), dtype=bool)
    keep[a, idx] = False
    if mode > 0:
        fields.append(bits(alt, 4))
        keep[a, alt] = False
    coarse = pool(g[keep].reshape(n, -1, 16, 16), 4)
    levels_bg, mask = levels(coarse, 5)
    fields.extend([bits(levels_bg, 5), bits(mask, 1)])
    if mode == 0:
        fields.append(bits(quant(g[a, idx], 4), 4))
    elif mode == 1:
        lut, secondary = levels(g[a, alt], 6)
        fields.extend([bits(lut, 6), bits(quant(g[a, idx], 3), 3), bits(secondary, 1)])
    else:
        fields.extend([bits(np.zeros(n), 12), bits(quant(g[a, idx], 2), 2),
                       bits(quant(g[a, alt], 2), 2)])
    stream = np.concatenate(fields, axis=1)
    assert stream.shape == (n, 1280)
    return np.packbits(stream, axis=1)


def four(g, addresses):
    n = len(g)
    j = np.arange(n)[:, None]
    keep = np.ones((n, 16), dtype=bool)
    keep[j, addresses] = False
    bg = pool(g[keep].reshape(n, 12, 16, 16), 4)
    table, mask = levels(bg, 5)
    main = pool(g[j, addresses], 2)
    fields = [bits(np.full(n, 7), 3), bits(addresses, 4), bits(table, 5),
              bits(mask, 1), bits(quant(main, 4), 4), bits(np.zeros(n), 35)]
    payload = np.concatenate(fields, axis=1)
    assert payload.shape == (n, 1280)
    return np.packbits(payload, axis=1)


def decode(raw):
    if len(raw) % 160:
        raise ValueError('Eksik kayıt')
    a = np.unpackbits(np.frombuffer(raw, dtype='uint8').reshape(-1, 160), axis=1)
    modes = a[:, 0]*2+a[:, 1]
    modes += (modes == 3)*a[:, 2]
    value = np.empty((len(a), 16, 16, 16), float)
    for mode in np.unique(modes):
        source = a[modes == mode]
        n = len(source)
        pos = 2
        def take(count, width, real=False):
            nonlocal pos
            start = pos
            pos += count*width
            codes = source[:, start:pos].reshape(n, count, width) @ (1 << np.arange(width-1, -1, -1))
            return codes*255/(2**width-1) if real else codes
        if mode == 4:
            pos = 3
            out = np.empty((n, 16, 16, 16), float)
            j = np.arange(n)[:, None]
            chosen = take(4, 4)
            keep = np.ones((n, 16), dtype=bool)
            keep[j, chosen] = False
            table = take(2, 5, True)
            bg = take(192, 1)
            out[keep] = grow(np.take_along_axis(table, bg, 1).reshape(-1, 4, 4), 4)
            out[j, chosen] = grow(take(256, 4, True).reshape(n, 4, 8, 8), 2)
            assert not take(35, 1).any()
            value[modes == mode] = out
        elif mode == 3:
            pos = 3
            # 3 bit kip + 16 × 2 × 7 bit düzey + 1024 bit seçim + 29 bit dolgu.
            lut = take(32, 7, True).reshape(n*16, 2)
            mask = take(1024, 1).reshape(n*16, 64)
            assert not take(29, 1).any()
            value[modes == mode] = grow(np.take_along_axis(lut, mask, 1).reshape(n, 16, 8, 8), 2)
        else:
            out = np.empty((n, 16, 16, 16), float)
            j = np.arange(n)
            idx = take(1, 4).ravel()
            keep = np.ones((n, 16), dtype=bool)
            keep[j, idx] = False
            if mode > 0:
                alt = take(1, 4).ravel()
                assert (idx != alt).all()
                keep[j, alt] = False
            table = take(2, 5, True)
            bg = take((14 if mode else 15)*16, 1)
            out[keep] = grow(np.take_along_axis(table, bg, 1).reshape(-1, 4, 4), 4)
            if mode == 0:
                out[j, idx] = take(256, 4, True).reshape(n, 16, 16)
            elif mode == 1:
                lut = take(2, 6, True)
                out[j, idx] = take(256, 3, True).reshape(n, 16, 16)
                out[j, alt] = np.take_along_axis(lut, take(256, 1), 1).reshape(n, 16, 16)
            else:
                assert not take(12, 1).any()
                out[j, idx] = take(256, 2, True).reshape(n, 16, 16)
                out[j, alt] = take(256, 2, True).reshape(n, 16, 16)
            value[modes == mode] = out
        assert pos == 1280
    return value, modes


def encode(img, task):
    g = tiles(img).astype(float)
    n = len(g)
    j = np.arange(n)
    lut, mask = levels(pool(g, 2).reshape(n*16, 64), 7)
    even = np.concatenate([bits(np.full(n, 6), 3), bits(lut.reshape(n, 32), 7),
                           bits(mask.reshape(n, 1024), 1), bits(np.zeros(n), 29)], 1)
    variance = g.var((-2, -1)).argmax(1)
    idx, alt, addresses = choose(g, task)
    buffers = [code(g, idx, alt, mode) for mode in range(3)]
    buffers.append(four(g, addresses))
    # Yalnız tahmin edilen bölgelerde hata ölç. Mevcut göreve üç pay ver.
    losses = []
    for buf in buffers:
        pred, _ = decode(buf.tobytes())
        error = ((g-pred)**2).mean((-2, -1))
        losses.append(3*error[j, idx]+error[j, alt])
    chosen = np.argmin(losses, axis=0)
    auto = np.stack(buffers, axis=1)[j, chosen]
    outputs = [np.packbits(even, 1), code(g, variance, None, 0), *buffers, auto]
    return {label:buf.tobytes() for label, buf in zip(RULES, outputs)}, idx, alt, variance


def score(raw, task, loc, answers, shift):
    g, modes = decode(raw)
    k = np.arange(len(g))
    p = {'modes': np.bincount(modes, minlength=5).tolist()}
    for name, q in [('current', task), ('switched', 1-task)]:
        found, _, _ = choose(g, q)
        target = loc[k, q]
        cropped = g[k, target]
        if shift:
            cropped = np.roll(cropped, (-1, -1), axis=(1, 2))
        z = pool(cropped, 2)
        z = np.where(q[:, None, None] == 0, z, z.transpose(0, 2, 1))
        margin = (z[..., ::2]-z[..., 1::2])*answers[k, q]
        p[name+'_localized'] = int((found==target).sum())
        p[name+'_joint'] = int(((margin>1e-7) & (found==target)[:, None, None]).sum())
        p[name] = dict(right=int((margin>1e-7).sum()), tie=int((abs(margin)<=1e-7).sum()),
                       wrong=int((margin<-1e-7).sum()))
    return p


def run():
    result = dict(seeds=SEEDS, cases={}, bytes_per_frame=160, rows=[])
    for condition in CASES:
        group = []
        for seed in SEEDS:
            img, task, loc, answers = scene(seed, condition)
            outputs, idx, alt, variance = encode(img, task)
            assert all(len(v) == N*160 for v in outputs.values())
            n = np.arange(N)
            row = dict(case=condition, seed=seed, n=N,
                       first=int((idx == loc[n, task]).sum()),
                       other=int((alt == loc[n, 1-task]).sum()),
                       variance_hit=int((variance == loc[n, task]).sum()))
            row['scores'] = {m:score(raw, task, loc, answers, condition == 'shift') for m, raw in outputs.items()}
            group.append(row)
        result['rows'].extend(group)
        summary = {k:sum(r[k] for r in group) for k in ['n', 'first', 'other', 'variance_hit']}
        for m in RULES:
            p = [r['scores'][m] for r in group]
            summary[m] = dict(modes=np.sum([r['modes'] for r in p], axis=0).tolist())
            for name in ['current', 'switched']:
                counts = {k:sum(w[name][k] for w in p) for k in ['right', 'wrong', 'tie']}
                total = sum(counts.values())
                assert total == N*32*len(SEEDS)
                counts['score'] = round((counts['right']+.5*counts['tie'])/total, 6)
                counts['localized'] = sum(w[name+'_localized'] for w in p)
                counts['joint'] = sum(w[name+'_joint'] for w in p)
                summary[m][name] = counts
        result['cases'][condition] = summary
    return result
