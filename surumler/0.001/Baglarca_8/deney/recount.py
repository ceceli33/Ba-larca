"""Bağlarca 8. Kayıtlı tahminleri model ve puanlayıcıdan bağımsız sayar."""
import argparse
import json
import re
from pathlib import Path

import numpy as np

import data


# Her 1.000 olaylık blokta aynı, önceden seçilmiş ipucu sırası.
SELECT = np.random.default_rng(5117317).permutation(list(range(5)) * 200).tolist() * 2


def omit(event, c):
    """Verilen 28 baytı çıkar, diğer 112 baytın sırasını koru."""
    return event[:28*c] + event[28*(c+1):]


def recount(path, targets):
    with np.load(path, allow_pickle=False) as saved:
        y, accepted = saved["prediction"], saved["accepted"]
    if y.ndim != 4 or y.shape[1:] != (5, 5, 28) or y.dtype != np.int8:
        raise ValueError(f"{path}: prediction int8[N,5,5,28] olmalı")
    n = len(y)
    if not 0 < n <= len(targets) or accepted.shape != (n, 5) or accepted.dtype != np.bool_:
        raise ValueError(f"{path}: N veya accepted bool[N,5] geçersiz")

    events = list(map(bytes, targets[:n]))
    known = [None] * 5
    counts = dict(n=5*n, exact=0, accepted_exact=0, false_accept=0, rejected=0,
                  accepted_full140=0, all5_accepted=0, one_accepted_exact=0,
                  one_raw=0, one_false_accept=0, first_half=0, last_half=0,
                  by_channel=[0]*5, mixed=0)
    for i, target in enumerate(events):
        hits = 0
        for c in range(5):
            prediction = bytes(y[i, c])
            other = omit(prediction, c)
            exact = other == omit(target, c)
            selected = c == SELECT[i]
            counts["exact"] += exact
            counts["one_raw"] += selected and exact
            if not accepted[i, c]:
                counts["rejected"] += 1
            elif exact:
                hits += 1
                counts["accepted_exact"] += 1
                counts["accepted_full140"] += prediction == target
                counts["by_channel"][c] += 1
                if selected:
                    counts["one_accepted_exact"] += 1
                    counts["first_half" if i < n//2 else "last_half"] += 1
            else:
                counts["false_accept"] += 1
                counts["one_false_accept"] += selected
                if known[c] is None:
                    known[c] = {omit(event, c) for event in events}
                counts["mixed"] += other in known[c]
        counts["all5_accepted"] += hits == 5
    return counts


def verify(root):
    conditions = queries = 0
    for path in sorted(root.rglob("scores.json")):
        match = re.fullmatch(r"(?:main|common|tekrar)_([0-9]+)", path.parent.name)
        if not match:
            raise ValueError(f"{path}: dizin adında deney ve tohum bekleniyor")
        seed = int(match[1])
        scores = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(scores, dict) or not scores:
            raise ValueError(f"{path}: koşul yok")
        targets = data.events(seed)
        for name, expected in scores.items():
            if not name or Path(name).name != name or not isinstance(expected, dict):
                raise ValueError(f"{path}: geçersiz koşul {name!r}")
            archive = path.with_name(name + ".npz")
            actual = recount(archive, data.unseen(seed) if name == "unseen" else targets)
            if actual != expected:
                delta = {k: (actual.get(k), expected.get(k))
                         for k in sorted(actual.keys() | expected.keys())
                         if k not in actual or k not in expected or actual[k] != expected[k]}
                raise ValueError(f"{archive}: uyuşmazlık (sayılan, kayıtlı) {delta}")
            conditions += 1
            queries += actual["n"]
    if not conditions:
        raise ValueError(f"{root}: scores.json bulunamadı")
    print(f"Doğrulandı — {conditions} koşul, {queries} sorgu")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("OUTPUTDIR", type=Path)
    verify(parser.parse_args().OUTPUTDIR)
