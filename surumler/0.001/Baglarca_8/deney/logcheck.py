"""Bağlarca 8 kayıtlarını salt okunur olarak denetler.

Ara durum dosyaları saklanmadığından ara turlarda yalnız özet bağlantıları
denetlenir. İlk boş durum ve iki son dosyanın özetleri yeniden hesaplanır.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np


PER_ROUND = {
    "main_765301": 20, "tekrar_136102": 20, "tekrar_802217": 20,
    "common_648153": 10, "shared_765301": 10, "shared_136102": 10,
    "shared_802217": 10, "twins_765301": 20,
}
FILES = ("rounds.jsonl", "train.json", "wake.bin", "bag8.bin")
# Disk biçimini model kodunu çalıştırmadan oku. G ve B üst üçgen olarak saklanır.
MAGIC = b"BAG8v1"
FORMAT = np.dtype([
    ("magic", "S6"), ("W", "<i2", (92, 32, 140)), ("bias", "<i2", (92, 32)),
    ("G", "i1", (92, 528)), ("B", "<i2", (92, 528)),
])
I, J = np.triu_indices(32)
EMPTY = hashlib.sha256(MAGIC + bytes(FORMAT.itemsize - len(MAGIC))).hexdigest()


def full_count(mask):
    """Köşegen bir kez, köşegen dışındaki her eleman iki kez sayılır."""
    return int(np.count_nonzero(mask) + np.count_nonzero(mask[:, I != J]))


def check(path, per_round):
    raw = {name: (path / name).read_bytes() for name in FILES}
    hashes = {name: hashlib.sha256(blob).hexdigest() for name, blob in raw.items()}
    sizes = {name: len(blob) for name, blob in raw.items()}
    rows = [json.loads(line) for line in raw["rounds.jsonl"].splitlines()]
    train = json.loads(raw["train.json"])
    if any(type(r["learn"]) is not int for r in rows):
        raise ValueError("learn tamsayı olmalı")
    before, after = (np.frombuffer(raw[name], dtype=FORMAT)[0] for name in FILES[2:])
    prev = EMPTY
    seen = {prev}
    broken = []
    for i, row in enumerate(rows, 1):
        state = row["state"]
        if (type(row["round"]) is not int or row["round"] != i or row["prev"] != prev
                or not re.fullmatch("[0-9a-f]{64}", state) or state in seen):
            broken.append(i)
        prev = state
        seen.add(state)
    learn = sum(row["learn"] for row in rows)
    trace = int(before["G"][:, I == J].sum())
    changed = full_count(before["B"] != after["B"])
    active = full_count(after["B"] != 0)
    checks = {
        "format": all(sizes[k] == FORMAT.itemsize and raw[k].startswith(MAGIC)
                      for k in FILES[2:]),
        "chain": len(rows) == 100 and not broken,
        "learn": all(r["learn"] == per_round for r in rows)
                 and trace == 4 * learn == 400 * per_round,
        "last_state": prev == hashes["wake.bin"] == train["wake"]["hash"],
        "bag8_hash": hashes["bag8.bin"] == train["bag8"]["hash"],
        "last_activity": rows[-1]["active_w"] == np.count_nonzero(before["W"])
                         and rows[-1]["active_g"] == full_count(before["G"] != 0),
        **{k + "_same": np.array_equal(before[k], after[k]) for k in ("W", "bias", "G")},
        "B_changed": changed > 0,
        "B_counts": changed == train["bag8"]["changed_B"] and active == train["bag8"]["active_B"],
    }
    return dict(ok=all(checks.values()), checks=checks, bytes=sizes, sha256=hashes,
                rounds=len(rows), broken_rounds=broken, last_state=prev, learn=learn,
                G_trace=trace, changed_B=changed, active_B=active)


def main(root):
    runs = {}
    for name, count in PER_ROUND.items():
        try:
            runs[name] = check(root / name, count)
        except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
            runs[name] = dict(ok=False, error=str(exc))
    ok = all(r["ok"] for r in runs.values())
    totals = {k: sum(r.get(k, 0) for r in runs.values()) for k in ("rounds", "learn")}
    print(json.dumps(dict(ok=ok, empty_sha256=EMPTY, totals=totals, runs=runs),
                     ensure_ascii=False, indent=2, allow_nan=False))
    return int(not ok)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path(__file__).with_name("kanit"))
    raise SystemExit(main(parser.parse_args().root))
