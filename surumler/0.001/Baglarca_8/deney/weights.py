"""Ana ağın salt okunur denetimi. python -B weights.py bag8.bin 765301"""
import argparse
import json
from pathlib import Path

import numpy as np

if __package__:
    from . import data, model
else:
    import data
    import model


def hist(values):
    keys, counts = np.unique(values, return_counts=True)
    return dict(zip(map(int, keys), map(int, counts)))


def row_matches(w, x):
    # Sayısal eşitlik için iki tarafı da genişlet. -128 ve -32768 taşmasın.
    ref = set(map(bytes, x.reshape(len(x), -1).astype("<i4")))
    rows = w.reshape(-1, w.shape[-1]).astype("<i4")
    raw = {i for i, r in enumerate(rows) if bytes(r) in ref}
    neg = {i for i, r in enumerate(rows) if bytes(-r) in ref}
    return dict(raw=len(raw), negated=len(neg), either=len(raw | neg))


def links(g, b, loads):
    # Her olaydaki K hücre C(K,2) sırasız çift oluşturur. G işaretli
    # olduğundan ters işaretli iki katkı aynı çifti görünmez kılabilir.
    i, j = np.triu_indices(g.shape[1], 1)
    mag = np.abs(g[:, i, j].astype(np.int64))
    lateral = b[:, i, j] != 0
    possible = loads * (model.K * (model.K - 1) // 2)
    lost = possible - mag.sum(axis=1)
    if np.any(lost < 0) or np.any(lost % 2):
        raise ValueError("G köşegeni ile çift sayıları tutarsız")
    cancelled = int(lost.sum() // 2)
    visible = int(np.count_nonzero(mag))
    excess = int(possible.sum()) - visible
    return dict(
        pair_incidences=int(possible.sum()),
        g_active_pairs=visible, g_abs_histogram=hist(mag),
        cancellation_count=cancelled,
        repeated_pairs=int(np.count_nonzero(mag > 1)) if not cancelled else None,
        repeat_incidences=excess if not cancelled else None,
        repeat_incidences_bounds=[excess - cancelled, excess],
        b_active_pairs=int(lateral.sum()),
        b_pairs_with_g=int(np.count_nonzero(lateral & (mag > 0))),
        b_pairs_without_g=int(np.count_nonzero(lateral & (mag == 0))),
        possible_pairs=int(mag.size),
    )


def audit(path, seed):
    path = Path(path)
    net = model.Net.load(path)
    x = data.events(seed)
    # Her hücre katkısı +1 veya -1. G köşegeninde karesi, yani 1 birikir.
    uses = net.g.diagonal(axis1=1, axis2=2)
    trace = uses.sum(axis=1, dtype=np.int64)
    if np.any(uses < 0) or np.any(trace % model.K) or trace.sum() != len(x) * model.K:
        raise ValueError("Ana ağın hücre kullanım toplamları beklenen olay sayısıyla tutarsız")
    loads = trace // model.K
    ranks = np.linalg.matrix_rank(net.g.astype(np.float64))
    arrays = {}
    for name in ("w", "g", "b", "bias"):
        if hasattr(net, name):
            a = getattr(net, name)
            arrays[name] = dict(shape=list(a.shape), dtype=a.dtype.str,
                                nonzero=int(np.count_nonzero(a)), array_bytes=a.nbytes)
    saved = path.stat().st_size
    source = Path(model.__file__).stat().st_size
    return dict(
        seed=seed, reference_events=len(x), arrays=arrays,
        active_regions=int(np.count_nonzero(loads)), region_load_histogram=hist(loads),
        active_cells=int(np.count_nonzero(uses)), cell_use_histogram=hist(uses),
        single_use_cells=int(np.count_nonzero(uses == 1)),
        full_row_matches=row_matches(net.w, x),
        g_rank_total=int(ranks.sum()), g_rank_histogram=hist(ranks),
        pairs=links(net.g, net.b, loads),
        saved_bytes=saved, source_bytes=source, package_bytes=saved + source,
        scope="Paket, ağ dosyası ile model.py toplamıdır. Dizi boyutları bellekteki "
              "açık biçimdir. Çiftler köşegen dışında bir kez sayılır. Tohum yalnız "
              "tam W satırı karşılaştırması içindir, dosyanın kökenini kanıtlamaz.",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("seed", type=int)
    args = parser.parse_args()
    print(json.dumps(audit(args.path, args.seed), ensure_ascii=False, allow_nan=False, indent=2))
