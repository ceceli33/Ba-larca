"""DK2-T08 ve T09. Sentetik olay adresleme ve gözlem kaynağı denetimi."""
import argparse
import json
import itertools
import struct
from pathlib import Path

import numpy as np

SEEDS = list(range(8301, 8309))
CHECK = list(range(8401, 8409))
N = 128
WIDTH = 24
MAX_DISTANCE = 4
MIN_GAP = 2
# Üç eş biçimli rol. Rastgele bitler, öğrenilmiş kodlayıcı yok.
HEADER = struct.Struct("<4sHBB")
OBSERVED = 0b111


def coarse_interface():
    """T100 ucuz tablosunun işaret kuralını sentetik sınıf birleşimlerinde say."""
    tables = []
    for assoc in itertools.permutations(range(3)):
        values = [0] * 16
        for shape, color, size, tone in itertools.product(range(3), range(3), range(2), (0, 1, 2, None)):
            same = tone is not None and shape == assoc[tone]
            index = int(same) + 2 * (color == 0) + 4 * size + 8 * (shape == 0)
            values[index] += 1
        assert len(values) == 16 and min(values) == 1 and max(values) == 12
        tables.append(values)
    assert len(tables) == 6 and all(v == tables[0] for v in tables)
    return dict(permutations=len(tables), cases_per_permutation=sum(tables[0]),
                addresses=len(tables[0]), per_address=tables[0])


def words(rng, size):
    x = rng.choice(2**WIDTH, size, replace=False).astype(">u4")
    return np.unpackbits(x.view("u1").reshape(-1, 4)[:, 1:], axis=1)


def world(rng):
    # 16 × 16 olası bağdan 8 düzenli köşegen saklanır. Diğer yarısı hiç görülmez.
    # Yer ve bağlam kodlarının her biri bellekte tam sekiz defa var.
    loc = np.repeat(rng.permutation(16), 8)
    offsets = rng.permutation(16)
    c = rng.permutation(16)
    seen = c[(loc + np.tile(offsets[:8], 16)) % 16]
    unseen = c[(loc + np.tile(offsets[8:], 16)) % 16]
    place, context = words(rng, 16), words(rng, 16)
    events = np.stack([place[loc], context[seen], words(rng, N)], axis=1)
    novel = np.stack([place[loc], context[unseen]], axis=1)
    assert len(set(map(bytes, events[:, :2]))) == N
    assert set(map(bytes, events[:, :2])).isdisjoint(map(bytes, novel))
    return events[rng.permutation(N)], novel


def encode(events):
    return HEADER.pack(b"B2E1", N, WIDTH, OBSERVED) + np.packbits(events, axis=-1).tobytes()


def decode(blob):
    if len(blob) != HEADER.size + N * 9 or HEADER.unpack_from(blob) != (b"B2E1", N, WIDTH, OBSERVED):
        raise ValueError("Kayıt biçimi uyuşmuyor.")
    return np.unpackbits(np.frombuffer(blob, "u1", offset=HEADER.size).reshape(N, 3, 3), axis=-1)


def distances(q, keys):
    return (q[:, None] != keys[None]).sum(-1, dtype="i2")


def read(mem, query):
    """Okuyucu yalnızca iki ipucu görür. Eksik bağlamda aynı yerin sekiz anısı eşit."""
    d = distances(query[:, 0], mem[:, 0])
    e = distances(query[:, 1], mem[:, 1]) if query.shape[1] == 2 else np.zeros_like(d)
    joint = d + e
    nearest = joint.argmin(axis=1)
    top2 = np.partition(joint, 1, axis=1)[:, :2]
    accepted = (top2[:, 1] - top2[:, 0]) >= MIN_GAP
    ix = np.arange(len(nearest)), nearest
    accepted &= (d[ix] <= MAX_DISTANCE) & (e[ix] <= MAX_DISTANCE)
    return nearest, accepted


def counts(mask, good):
    return dict(n=len(mask), right=int((mask & good).sum()), wrong=int((mask & ~good).sum()),
                reject=int((~mask).sum()))


def changed(rng, x, p):
    return x ^ (rng.random(x.shape) < p).astype("u1")


def one(seed):
    rng = np.random.default_rng(seed)
    src, novel = world(rng)
    blob = encode(src)
    mem = decode(blob)
    assert np.array_equal(src, mem)
    assert encode(mem) == blob
    order = rng.permutation(N)
    true = src[order]
    simple = changed(rng, true[:, :2], .06)
    hard = changed(rng, true[:, :2], .18)
    unknown = changed(rng, words(rng, N * 2).reshape(N, 2, WIDTH), .06)
    mixed = changed(rng, novel, .06)
    queries = dict(place_only=simple[:, :1], observed_pair=simple, noisy_pair=hard,
                   unbound_pair=mixed, new_pair=unknown)
    report = {}
    for name, q in queries.items():
        ix, ok = read(mem, q)
        good = (mem[ix, 2] == true[:, 2]).all(axis=1)
        if name in ("unbound_pair", "new_pair"):
            good[:] = False
        report[name] = dict(nearest=counts(np.ones(N, bool), good), gated=counts(ok, good))

    # Karıştırılmış üçüncü iz. Arama adresi başarılı olsa bile eksik içerik bozulur.
    ix, accepted = read(mem, simple)
    shuffled = np.roll(mem[:, 2], 1, axis=0)
    report["shuffled_content"] = counts(accepted, (shuffled[ix] == true[:, 2]).all(axis=1))
    assert (ix == order).sum() == (mem[ix, 2] == true[:, 2]).all(axis=1).sum()

    # İz gerçek bir gözlemden ya da modelden gelebilir. Yalnızca güncelleme yetkisi sayılır.
    same = changed(rng, true[:, 2], .06)
    incompatible = changed(rng, np.roll(true[:, 2], 1, axis=0), .06)
    near = true[:, 2].copy()
    # Üçüncü kodun ilk biti yapay anlam kuralında olumsuzluğu temsil ediyor.
    near[:, 0] ^= 1
    recalled = mem[ix, 2].copy()
    # İki gözlem yanlışlıkla başka bir mevcut çifti destekliyor.
    # Üçüncü alan aynı eski çiftten hatırlanırsa baytları gerçekten uyumludur.
    false_ix, false_ok = read(mem, np.roll(simple, 1, axis=0))
    scenarios = [
        ("same", ix, accepted, same, OBSERVED, ix == order),
        ("conflict", ix, accepted, incompatible, OBSERVED, np.zeros(N, bool)),
        ("one_bit_revision", ix, accepted, near, OBSERVED, np.zeros(N, bool)),
        ("inferred", ix, accepted, recalled, 0b011, np.zeros(N, bool)),
        ("stale_inferred", false_ix, false_ok, mem[false_ix, 2], 0b011, np.zeros(N, bool)),
        ("mislabelled_inference", false_ix, false_ok, mem[false_ix, 2], OBSERVED, np.zeros(N, bool)),
    ]
    permissions = {}
    for name, idx, ok, probe, mask, valid in scenarios:
        similar = ok & ((mem[idx, 2] != probe).sum(axis=1) <= MAX_DISTANCE)
        permissions[name] = {
            "address": counts(ok, valid),
            "agreement": counts(similar, valid),
            "agreement_observed": counts(similar & (mask == OBSERVED), valid),
            "protected_bit": counts(similar & (mask == OBSERVED) &
                                    (mem[idx, 2, 0] == probe[:, 0]), valid)
        }
    assert encode(mem) == blob
    return dict(seed=seed, bytes=len(blob), read=report, write=permissions)


def summed(rows):
    if isinstance(rows[0], dict):
        return {k: summed([r[k] for r in rows]) for k in rows[0]}
    return sum(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    rows = [one(seed) for seed in SEEDS]
    totals = {k: summed([r[k] for r in rows]) for k in ("read", "write")}
    # Bir bit değişimi kontrolü ilk sonuçları gördükten sonra eklendi.
    # Önceki tohumlardan farklı sekiz bankada kurallar sabit tutularak yeniden sınanır.
    checkrows = [one(seed) for seed in CHECK]
    check = {k: summed([r[k] for r in checkrows]) for k in ("read", "write")}
    result = dict(coarse_interface=coarse_interface(), parameters=dict(seeds=SEEDS, rows=N, roles=3, bits=WIDTH,
                                  max_distance=MAX_DISTANCE, min_gap=MIN_GAP,
                                  noise=[.06, .18], row_bytes=9, header_bytes=HEADER.size,
                                  bank_bytes=rows[0]["bytes"], query_origin_bits=3, protected_payload_index=0),
                  summary=totals, per_seed=rows,
                  confirmation=dict(seeds=CHECK, summary=check, per_seed=checkrows))
    args.output.write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(check))


if __name__ == "__main__":
    main()
