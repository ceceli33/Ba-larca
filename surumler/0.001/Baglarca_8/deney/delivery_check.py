"""Dağıtımın satır başına tek JSON isteyen arayüzünü sınar.

Çalıştırma: python -B delivery_check.py kanit
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

import data

SEED = 765301
MODEL = Path(__file__).resolve().parent / "dagitim" / "model.py"


def run(directory, questions):
    sources = (MODEL, directory / "bag8.bin")
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1")
    with TemporaryDirectory() as tmp:
        here = Path(tmp)
        for source in sources:
            shutil.copyfile(source, here / source.name)
        lines = "".join(json.dumps(q) + "\n" for q in questions)
        result = subprocess.run(
            [sys.executable, "-IB", "model.py"], cwd=here, env=env,
            input=lines, text=True, stdout=subprocess.PIPE, check=True,
        )
        if (set(here.iterdir()) != {here / s.name for s in sources}
                or any((here / s.name).read_bytes() != s.read_bytes() for s in sources)):
            raise ValueError(f"{directory.name} dağıtım dosyaları değişti")
    replies = [json.loads(line) for line in result.stdout.splitlines()]
    if len(replies) != len(questions):
        raise ValueError(f"{directory.name} yanıt sayısı hatalı")
    return replies


def compare_bytes(values, reference, label):
    arr = np.asarray(values)
    if (arr.shape != reference.shape or arr.dtype.kind != "i"
            or reference.dtype != np.int8 or np.any((arr < -128) | (arr > 127))
            or arr.astype(np.int8).tobytes() != reference.tobytes()):
        raise ValueError(f"{label} tahmin uyuşmazlığı")


def compare_single(replies, predictions, accepted, label):
    if any(set(r) != {"tahmin", "kabul"} or type(r["kabul"]) is not bool
           for r in replies):
        raise ValueError(f"{label} yanıt biçimi hatalı")
    compare_bytes([r["tahmin"] for r in replies], predictions, label)
    decisions = np.array([r["kabul"] for r in replies])
    if (accepted.dtype != np.bool_ or decisions.shape != accepted.shape
            or decisions.tobytes() != accepted.tobytes()):
        raise ValueError(f"{label} kabul uyuşmazlığı")


def check(root):
    main, shared = root / f"main_{SEED}", root / f"shared_{SEED}"
    x, channels = data.events(SEED), data.channels()
    idx = np.arange(2000), channels
    questions = [dict(kanal=int(c), ipucu=q.tolist())
                 for c, q in zip(channels, x[idx])]
    # Bu ek sorgu varsayılan genişlikte reddedilir. Ana 2.000'e dahil değil.
    questions.append(dict(kanal=4, ipucu=x[126, 4].tolist(), genis=True))
    answers = run(main, questions)
    with np.load(main / "clean.npz") as ref:
        predictions, accepted = ref["prediction"][idx], ref["accepted"][idx]
        compare_single(answers[:-1], predictions, accepted, "clean")
        if ref["accepted"][126, 4]:
            raise ValueError("Geniş arama örneği varsayılan aramada reddedilmeliydi")
    compare_single(answers[-1:], x[126:127], np.array([True]), "genis")

    sounds = data.shared_meta(SEED)[0]
    pair = data.make(SEED, "shared")[0]
    questions = [dict(kanal=0, ipucu=s.tolist(), coklu=True) for s in sounds]
    questions.append(dict(kanal=0, ipucu=pair[0].tolist(), mekan=pair[3].tolist()))
    answers = run(shared, questions)
    with np.load(shared / "many.npz") as ref:
        if len(answers) != 51 or set(ref.files) != {str(i) for i in range(50)}:
            raise ValueError("50 ses bekleniyor")
        for i, reply in enumerate(answers[:-1]):
            if set(reply) != {"anilar"}:
                raise ValueError(f"Ses {i} yanıt biçimi hatalı")
            compare_bytes(reply["anilar"], ref[str(i)], f"Ses {i}")
    with np.load(shared / "pair.npz") as ref:
        compare_single(answers[-1:], ref["prediction"][:1], ref["accepted"][:1], "mekan")
    return dict(seed=SEED, isolated=True, files=["model.py", "bag8.bin"],
                clean=dict(queries=len(accepted), prediction_bytes=predictions.nbytes,
                           decision_bytes=accepted.nbytes, byte_equal=True),
                genis=dict(event_index=126, kanal=4, accepted_exact=True),
                coklu=dict(sounds=len(sounds), byte_equal=True),
                mekan=dict(queries=1, byte_equal=True))


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), ensure_ascii=False))
