"""İki çevrimiçi eğitim akışını kayıtlı ana ağlarla bayt bayt karşılaştırır."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from data import events
from model import Net


SEED = 765301
MIDPOINT = 1000


def replay(x, reference, scratch, local_sleep):
    net = Net()
    checkpoint = scratch / "midpoint.bin"
    learn_s = sleep_s = 0.0
    sleep_calls = 0
    for i, event in enumerate(x, start=1):
        start = perf_counter()
        u = net.learn(event)
        learn_s += perf_counter() - start
        if local_sleep:
            start = perf_counter()
            net.sleep(block=u)
            sleep_s += perf_counter() - start
            sleep_calls += 1
        if i == MIDPOINT:
            start = perf_counter()
            net.save(checkpoint)
            net = Net.load(checkpoint)
            checkpoint_s = perf_counter() - start

    final = scratch / reference.name
    net.save(final)
    return {
        "reference": reference.name,
        "byte_identical": final.read_bytes() == reference.read_bytes(),
        "sleep_calls": sleep_calls,
        "learn_s": learn_s,
        "sleep_s": sleep_s,
        "train_s": learn_s + sleep_s,
        "checkpoint_s": checkpoint_s,
    }


def verify(outputdir):
    root = outputdir / f"main_{SEED}"
    x = events(SEED)
    with TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        return {
            "seed": SEED,
            "events_per_run": len(x),
            "resume_at_event": MIDPOINT + 1,
            "wake": replay(x, root / "wake.bin", scratch, False),
            "local_sleep": replay(x, root / "bag8.bin", scratch, True),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("OUTPUTDIR", type=Path)
    print(json.dumps(verify(parser.parse_args().OUTPUTDIR), indent=2))
