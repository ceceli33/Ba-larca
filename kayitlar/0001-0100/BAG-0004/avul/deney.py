"""DK4-T08. Synthetic, fixed-memory recall. The reader never sees labels or the test phase."""
import argparse
import json
from pathlib import Path
import numpy as np

N, WIDTH, K = 64, 8, 8
SEEDS = range(43001, 43257)
POPCOUNT = np.array([i.bit_count() for i in range(256)])
METHODS = ('son_bag', 'esit', 'son_kanit', 'pencere', 'temkinli')


def nearest(bank, query):
    d = POPCOUNT[bank[None] ^ query[:, None]].sum(axis=2)
    idx = d.argmin(axis=1)
    best = d.min(axis=1)
    good = (best <= 7) & ((d == best[:, None]).sum(axis=1) == 1)
    return idx, good


def read(record, cues, fair_bit):
    """Gallery, two links per event and eight previous completed observations."""
    b = np.frombuffer(record, np.uint8)
    bank = b[:3*N*WIDTH].reshape(3, N, WIDTH)
    links = b[3*N*WIDTH:-2*K].reshape(2, N)
    x, y = b[-2*K:].reshape(2, K)
    matches = (links[:, x] == y)
    counts = matches.sum(axis=1)
    winner = int(counts[1] >= counts[0])  # Ties retain the more recent version.
    current = np.flatnonzero(matches.any(axis=0))
    recent = int(matches[1, current[-1]]) if len(current) else 1
    confident = counts[winner] >= 5 and abs(int(counts[0]-counts[1])) >= 3
    hits = [nearest(bank[i], q) for i, q in enumerate(cues) if q is not None]
    idx, ok = hits[0]
    for other, certain in hits[1:]:
        ok &= certain & (idx == other)
    # Same primary cue and gallery for all arms. Extra cues can veto, never reveal a target.
    routes = [1, fair_bit, recent, winner, winner]
    result = {}
    for name, route in zip(METHODS, routes):
        choice = links[route, idx].astype(int)
        if name == 'temkinli':
            choice[~(ok & confident)] = -1
        result[name] = choice
    return result


def world(seed, totals):
    r = np.random.default_rng(seed)

    def noise(n, w=4):
        return r.integers(0, 256, (n, w), dtype=np.uint8)

    def make():
        return np.hstack((noise(16).repeat(4, 0), noise(N)))

    def distort(seq):
        out = np.unpackbits(seq, axis=1)
        flips = np.argsort(r.random(out.shape), axis=1)[:, :3]
        out[np.arange(len(out))[:, None], flips] ^= 1
        return np.packbits(out, axis=1)

    # Same conceptual groups, independent fingerprints, independently shuffled galleries.
    src, dst = r.permutation(N), r.permutation(N)
    bank = np.stack((make()[src], make()[src], make()[dst]))
    assert all(len(np.unique(b, axis=0)) == N for b in bank)
    original = bank.tobytes()
    # Three different within-group permutations, with no common link.
    base = np.argsort(r.random((16, 4)), axis=1)
    offsets = np.argsort(r.random((16, 4)), axis=1)
    truth = np.stack([np.argsort(dst)[4*(src//4) + base[src//4, (src+o[src//4]) % 4]]
                      for o in offsets.T[:3]])
    assert all(len(set(col)) == 3 for col in truth.T)
    # A and B are separate observed blocks. No C block is stored.
    links = np.full((2, N), 255, np.uint8)
    for i in (0, 1):
        order = r.permutation(N)
        links[i, nearest(bank[0], bank[0, order])[0]] = nearest(bank[2], bank[2, truth[i, order]])[0]
    assert (links == truth[:2]).all()
    clean = links.tobytes()
    groups = r.permutation(16)
    probe = np.flatnonzero(np.isin(src//4, groups[:8]))
    seen = r.permutation(np.setdiff1d(np.arange(N), probe))[:24]
    assert not set(src[probe]//4) & set(src[seen]//4)
    vision, sound = (distort(b[probe]) for b in bank[:2])
    fair = r.integers(0, 2, len(probe))
    errors = r.random(len(seen)) < .125

    def evaluate(name, phase=0, step=16, cues=(vision, sound), routes=links,
                 shuffle=False, novel=False, local=False):
        # The last eight observations before the frozen test. Current probes never vote.
        window = np.arange(step, step+K)
        row = seen[window]
        past = np.where(window < K, 1, phase)
        other = np.where(past == 0, 1, 0)
        observed = truth[np.where(errors[window], other, past), row]
        if shuffle:
            observed = np.roll(observed, 1)
        a = nearest(bank[0], bank[0, row])[0]
        b = nearest(bank[2], bank[2, observed])[0]
        packet = original + routes.tobytes() + np.array([a, b], np.uint8).tobytes()
        assert len(packet) == 1680
        result = read(packet, cues, fair)
        target = truth[phase, probe].copy()
        if local:  # Only the evaluator knows four queried groups stayed under B.
            stayed = np.isin(src[probe] // 4, groups[:4])
            target[stayed] = truth[1, probe[stayed]]
        for method, pred in result.items():
            ok = pred >= 0
            exact = int((ok & (pred == target)).sum()) if not novel else 0
            group = int(((dst[pred[ok]] // 4) == (src[probe[ok]] // 4)).sum())
            counts = totals.setdefault(name, {}).setdefault(method, np.zeros(5, dtype=int))
            counts += [len(probe), exact, int(ok.sum())-exact, int((~ok).sum()), group]

    for step in (0, 2, 4, 8, 16):
        evaluate(f'donus_{step:02}', step=step)
    evaluate('devam_B', 1)
    evaluate('yerel_degisim', local=True)
    evaluate('saklanmamis_C', 2)
    evaluate('gecmis_kaymis', shuffle=True)
    evaluate('goruntu_yok', cues=(None, sound))
    wrong = np.argsort(src)[src[probe] ^ 1]
    impostor = distort(bank[0, wrong])
    evaluate('yanlis_goruntu_dogru_ses', cues=(impostor, sound))
    evaluate('yanlis_goruntu_ses_yok', cues=(impostor, None))
    new = np.hstack((bank[0, probe, :4], noise(len(probe))))
    evaluate('yeni_ayni_kavram', cues=(new, None), novel=True)
    # Rotate all four addresses in each of two held-out groups, preserving bijection.
    damaged = links.copy()
    subset = probe[np.isin(src[probe]//4, groups[:2])]
    for group in groups[:2]:
        rows = subset[src[subset]//4 == group]
        damaged[0, rows] = np.roll(links[0, rows], 1)
    assert (links != damaged).sum() == 8 and len(set(damaged[0])) == N
    evaluate('kopru_hasari', routes=damaged)
    assert bank.tobytes() == original and links.tobytes() == clean


def run():
    totals = {}
    for seed in SEEDS:
        world(seed, totals)
    names = ['sorgu', 'tekil_dogru', 'yanlis_kabul', 'ret', 'kavram_dogru']
    for tests in totals.values():
        for key, values in tests.items():
            n, hit, wrong, reject, group = values
            assert hit+wrong+reject == n == 32*len(SEEDS) and hit <= group <= n-reject
            tests[key] = dict(zip(names, map(int, values)))
    return {'tohumlar': [SEEDS.start, SEEDS.stop-1], 'kayit_bayt': 1680,
            'degismezlik_kontrolu': len(SEEDS), 'olcumler': totals}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(), indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
