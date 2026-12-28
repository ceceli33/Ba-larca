"""DK2-T04/T05. 64x64 tek kanallı sentetik sahnenin farklı 160 baytlık kayıtları."""
from pathlib import Path
import argparse
import json
import struct
import numpy as np

N = 128
SEEDS = tuple(range(6351, 6359))
HEAD = struct.Struct('<4sBBH')
MODES = ('grid5', 'block1', 'one4', 'two2', 'one3', 'hint4')
CONDITIONS = ('clear', 'distractor', 'offset')


def grid(x):
    n = len(x)
    return x.reshape(n, 4, 16, 4, 16).transpose(0, 1, 3, 2, 4).reshape(n, 16, 16, 16)


def canvas(g):
    n = len(g)
    return g.reshape(n, 4, 4, 16, 16).transpose(0, 1, 3, 2, 4).reshape(n, 64, 64)


def expand(x, k):
    return x.repeat(k, -2).repeat(k, -1)


def pool(x, k):
    return x.reshape(*x.shape[:-2], 16//k, k, 16//k, k).mean(axis=(-3, -1))


def scene(seed, condition):
    r = np.random.default_rng(seed)
    # Three paired versions per seed. Each version has the same signal and sensor noise.
    large = expand(r.integers(62, 145, (N, 4, 4)), 16)
    bg = large + expand(r.integers(-9, 10, (N, 16, 16)), 4)
    sprite = np.empty((N, 8, 8), dtype=np.int16)
    luminance = r.integers(69, 188, (N, 8, 4))
    contrast = r.integers(8, 35, (N, 8, 4))*r.choice([-1, 1], (N, 8, 4))
    sprite[..., ::2] = luminance + contrast
    sprite[..., 1::2] = luminance - contrast
    sprite = expand(sprite, 2)
    decoy = expand(r.choice([10, 245], (N, 8, 8)), 2)
    roles = np.array([r.permutation(16) for _ in range(N)])
    anchor, other, mark = roles[:, :3].T
    signal = r.choice([-1, 1], N)
    shift = int(condition == 'offset')
    y = (anchor//4)*16 + shift*np.where(anchor//4 == 3, -3, 3)
    x = (anchor%4)*16 + shift*np.where(anchor%4 == 3, -5, 5)
    # Keep probe area and distractor outside all four tiles touched after displacement.
    for i in range(N):
        # Exclude the same tiles in all three versions, including the shifted one.
        base_y, base_x = divmod(int(anchor[i]), 4)
        next_y, next_x = (base_y+1 if base_y<3 else 2), (base_x+1 if base_x<3 else 2)
        reserved = {j*4+k for j in (base_y, next_y) for k in (base_x, next_x)}
        other[i], mark[i] = [a for a in roles[i] if a not in reserved][:2]
    for y0 in (y, y+15):
        for x0 in (x, x+15):
            touched = (y0//16)*4 + x0//16
            assert np.all((touched != other) & (touched != mark))
    b = grid(bg).copy()
    k = np.arange(N)
    b[k, mark, 4:8, 4:8] = (184+signal*18)[:, None, None]
    b[k, mark, 4:8, 8:12] = (184-signal*18)[:, None, None]
    if condition == 'distractor':
        b[k, other] = decoy
    img = canvas(b)
    for i in range(N):
        img[i, y[i]:y[i]+16, x[i]:x[i]+16] = sprite[i]
    img = (img + r.integers(-5, 6, img.shape)).astype('uint8')
    return img, dict(x=x, y=y, anchor=anchor, mark=mark, sign=signal,
                     fine=np.sign(contrast).reshape(N, -1))


def bits(x, width):
    a = np.asarray(x, dtype=np.int32).reshape(len(x), -1)
    assert a.min() >= 0 and a.max() < 2**width
    return ((a[..., None] >> np.arange(width-1, -1, -1)) & 1).reshape(len(a), -1)


def quant(x, width):
    return np.rint(np.asarray(x, dtype=float)*(2**width-1)/255)


def palette(x, size):
    a = x.reshape(len(x), -1, 1)
    lut = np.broadcast_to((np.arange(size)+.5)*255/size, (len(x), size)).copy()
    for _ in range(5):
        label = np.abs(a-lut[:, None]).argmin(-1)
        for j in range(size):
            mask = label == j
            cnt = mask.sum(1)
            lut[:, j] = np.divide((a[..., 0]*mask).sum(1), cnt, out=lut[:, j], where=cnt>0)
    return lut


def encode(img, mode, hint=None):
    g = grid(img).astype(float)
    n = len(g)
    assert (mode == 'hint4') == (hint is not None)
    if mode == 'grid5':
        fields = [bits(quant(pool(g, 4), 5), 5)]
    elif mode == 'block1':
        # Two reconstruction levels and 64 binary assignments per tile.
        a = pool(g, 2).reshape(n*16, 64)
        lut = np.rint(palette(a, 2))
        idx = np.abs(a[:, :, None]-lut[:, None]).argmin(-1)
        fields = [bits(lut.reshape(n, 32), 8), bits(idx.reshape(n, 1024), 1)]
    else:
        k = 2 if mode == 'two2' else 1
        fine = dict(one4=4, hint4=4, two2=2, one3=3)[mode]
        coarse = 2 if mode == 'one3' else 1
        cbits = dict(one4=6, hint4=6, two2=8, one3=7)[mode]
        top = (np.argsort(-g.var((-2, -1)), kind="stable")[:, :k] if hint is None
               else hint[:, None])
        rows = np.arange(n)[:, None]
        keep = np.ones((n, 16), bool)
        keep[rows, top] = False
        m = pool(g[keep].reshape(n, 16-k, 16, 16), 4).reshape(n, -1)
        lut = quant(palette(m, 2**coarse), cbits)
        idx = np.abs(m[:, :, None]-lut[:, None]*255/(2**cbits-1)).argmin(-1)
        fields = [bits(top, 4), bits(quant(g[rows, top], fine), fine),
                  bits(lut, cbits), bits(idx, coarse)]
        if k == 2:
            fields.append(np.zeros((n, 8), dtype=np.int32))
    v = np.concatenate(fields, axis=1)
    assert v.shape == (n, 1280)
    return HEAD.pack(b'FOV1', MODES.index(mode), 64, n) + np.packbits(v, axis=1).tobytes()


def decode(raw):
    magic, code, dim, n = HEAD.unpack_from(raw)
    assert magic == b'FOV1' and dim == 64 and len(raw) == HEAD.size+160*n
    a = np.unpackbits(np.frombuffer(raw, dtype=np.uint8, offset=HEAD.size)).reshape(n, -1)
    pos = 0
    def take(count, width, scale=False):
        nonlocal pos
        p = pos
        pos += count*width
        x = a[:, p:pos].reshape(n, count, width) @ (1 << np.arange(width-1, -1, -1))
        return x*255/(2**width-1) if scale else x
    mode = MODES[code]
    g = np.empty((n, 16, 16, 16))
    top = None
    if mode == 'grid5':
        g = expand(take(256, 5, True).reshape(n, 16, 4, 4), 4)
    elif mode == 'block1':
        lut = take(32, 8).reshape(n*16, 2)
        idx = take(1024, 1).reshape(n*16, 64)
        g = expand(np.take_along_axis(lut, idx, 1).reshape(n, 16, 8, 8), 2)
    else:
        k = 2 if mode == 'two2' else 1
        fine = dict(one4=4, hint4=4, two2=2, one3=3)[mode]
        coarse = 2 if mode == 'one3' else 1
        cbits = dict(one4=6, hint4=6, two2=8, one3=7)[mode]
        top = take(k, 4)
        rows = np.arange(n)[:, None]
        g[rows, top] = take(256*k, fine, True).reshape(n, k, 16, 16)
        keep = np.ones((n, 16), bool)
        keep[rows, top] = False
        lut = take(2**coarse, cbits, True)
        idx = take((16-k)*16, coarse)
        g[keep] = expand(np.take_along_axis(lut, idx, 1).reshape(-1, 4, 4), 4)
        if k == 2:
            assert not take(1, 8).any()
    assert pos == 1280
    return canvas(g), top


def measure(img, truth, raw):
    pred, top = decode(raw)
    idx = np.arange(len(img))
    mark = grid(pred)[idx, truth['mark']]
    distance = mark[:, 4:8, 4:8].mean((1, 2))-mark[:, 4:8, 8:12].mean((1, 2))
    zz = np.arange(16)
    roi = (idx[:, None, None], truth['y'][:, None, None]+zz[None, :, None],
           truth['x'][:, None, None]+zz[None, None, :])
    detail = pool(pred[roi], 2)
    delta = (detail[..., ::2]-detail[..., 1::2]).reshape(len(img), -1)
    err = (img.astype(float)-pred)**2
    answer = dict(sse_all=round(float(err.sum()), 4), sse_object=round(float(err[roi].sum()), 4))
    for name, margin in (('object', delta*truth['fine']), ('marker', distance*truth['sign'])):
        answer[name+'_right'] = int((margin > 1e-7).sum())
        answer[name+'_tie'] = int((np.abs(margin) <= 1e-7).sum())
    if top is not None:
        answer['focus_hit'] = int(np.any(top == truth['anchor'][:, None], axis=1).sum())
    return answer


def run():
    out = dict(seeds=SEEDS, per_seed=N, header_bytes=HEAD.size, record_bytes=160,
               bytes_per_batch=HEAD.size+N*160, rows=[], summary={})
    for case in CONDITIONS:
        rows = []
        for seed in SEEDS:
            img, truth = scene(seed, case)
            data = {}
            for mode in MODES:
                buf = encode(img, mode, truth['anchor'] if mode=='hint4' else None)
                assert len(buf) == out['bytes_per_batch']
                data[mode] = measure(img, truth, buf)
            rows.append(data)
            out['rows'].append(dict(seed=seed, case=case, methods=data))
        n = N*len(rows)
        out['summary'][case] = {}
        for mode in MODES:
            a = {key:sum(r[mode][key] for r in rows) for key in rows[0][mode]}
            d = {}
            for task, count in [('object', n*32), ('marker', n)]:
                d[task+'_score'] = round((a[task+'_right']+.5*a[task+'_tie'])/count, 6)
                d[task+'_ties'] = a[task+'_tie']
            d['object_rmse'] = round((a['sse_object']/n/256)**.5, 3)
            d['background_rmse'] = round(((a['sse_all']-a['sse_object'])/n/3840)**.5, 3)
            d['frame_rmse'] = round((a['sse_all']/n/4096)**.5, 3)
            if 'focus_hit' in a:
                d['focus_hits'] = a['focus_hit']
            out['summary'][case][mode] = d
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Python doğrulamalarını açın.')
    metrics = run()
    args.output.write_text(json.dumps(metrics, indent=2)+'\n', encoding='utf-8')
    for c, data in metrics['summary'].items():
        for m, row in data.items():
            print(c, m, *row.values())
