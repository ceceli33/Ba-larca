"""Her olayı tek gösterimin hemen ardından önceden seçilmiş ipucuyla sına."""
import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
            "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

from data import channels, events
from model import Net


SEED = 765301
ROUND_SIZE = 20


def counts(exact, accepted):
    return dict(n=len(exact), exact=int(exact.sum()),
                accepted_exact=int((exact & accepted).sum()),
                false_accept=int((~exact & accepted).sum()),
                rejected=int((~accepted).sum()))


def verify(reference):
    x, ch = events(SEED), channels()
    if len(x) != 2000 or len(ch) != len(x):
        raise ValueError("Her olay için önceden belirlenmiş tek kanal gerekli")
    exact = np.empty(len(x), dtype=bool)
    accepted = np.empty_like(exact)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "wake.bin"
        Net().save(path)
        for start in range(0, len(x), ROUND_SIZE):
            net = Net.load(path)
            for i in range(start, start + ROUND_SIZE):
                event, c = x[i], int(ch[i])
                net.learn(event.copy())
                prediction, ok = net.recall(c, event[c:c + 1].copy())
                other = np.arange(5) != c
                exact[i] = np.array_equal(prediction[0, other], event[other])
                accepted[i] = ok[0]
            net.save(path)
        same = path.read_bytes() == reference.read_bytes()

    return dict(seed=SEED, bytes_per_answer=112, byte_identical=same,
                total=counts(exact, accepted),
                first_half=counts(exact[:1000], accepted[:1000]),
                last_half=counts(exact[1000:], accepted[1000:]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, nargs="?",
                        default=Path(__file__).parent / "kanit" / f"main_{SEED}" / "wake.bin")
    result = verify(parser.parse_args().reference)
    print(json.dumps(result, indent=2))
    if not result["byte_identical"]:
        raise SystemExit(1)
