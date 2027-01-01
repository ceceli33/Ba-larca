"""Yalnız sentetik girdiler. Anahtar, indirme veya hazır ağırlık gerekmez."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
import numpy as np

ROOT = Path(__file__).resolve().parent
RUNS = ("main_765301", "tekrar_136102", "tekrar_802217", "common_648153",
        "shared_765301", "shared_136102", "shared_802217", "twins_765301")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    """NPZ için ZIP zaman damgası yerine ad, biçim, boyut ve açılmış değerler."""
    h = hashlib.sha256()
    if path.suffix == ".npz":
        with np.load(path, allow_pickle=False) as z:
            for name in sorted(z.files):
                arr = z[name]
                h.update(json.dumps([name, arr.dtype.str, arr.shape]).encode() + b"\0")
                h.update(arr.tobytes())
    elif path.suffix == ".json":
        item = read(path)
        if path.name == "continuous.json":
            for group in ("wake", "local_sleep"):
                item[group] = {k:v for k,v in item[group].items() if not k.endswith("_s")}
        if path.name == "blind.json":
            item.pop("python", None)
            item.pop("numpy", None)
        h.update(json.dumps(item, sort_keys=True, allow_nan=False).encode())
    else:
        h.update(path.read_bytes())
    return h.hexdigest()


def verify(out, full):
    wanted = read(ROOT / "kanit/ozetler.json")
    if not full:
        wanted = {k:v for k,v in wanted.items() if k.startswith("main_765301/")}
    diff = [k for k, v in wanted.items() if not (out/k).is_file() or digest(out/k) != v]
    if diff:
        raise RuntimeError("Ölçüm veya içerik farkı: " + ", ".join(diff))
    print(f"{len(wanted)} çıktı doğrulandı.", flush=True)


def run(work, full, workers):
    # Özgün deneyin dizinlerini yalnız geçici çalışma alanında yeniden kur.
    src = work / "deney"
    shutil.copytree(ROOT/"deney", src, ignore=shutil.ignore_patterns("__pycache__", "*.bin", "*.npz"))
    (src / "dagitim").mkdir()
    for name in ("model.py", "usage.py"):
        shutil.copyfile(ROOT / name, src / "dagitim" / name)
    out = work / "sonuc"
    main = out / RUNS[0]
    def launch(job):
        script, args, save = job
        command = [sys.executable, "-B", script+".py", *map(str, args)]
        print("•", script, save or " ".join(Path(str(v)).name for v in args), flush=True)
        proc = subprocess.run(command, cwd=src, stdout=subprocess.PIPE if save else None, check=True)
        if save:
            json.loads(proc.stdout)
            (out/save).write_bytes(proc.stdout)
    def batch(jobs):
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(launch, jobs))
    runs = RUNS if full else RUNS[:1]
    batch([("training", [out, name], None) for name in runs])
    batch([("exam", [out/name], None) for name in runs] + [("exam", [main, "sleep"], None)])
    launch(("recount", [out], None))
    if full:
        bag = main / "bag8.bin"
        tests = {
            "negative":[bag], "immediate":[main/"wake.bin"], "blind":[],
            "continuous":[out], "logcheck":[out], "weights":[bag,765301],
            "overload":[bag], "inverse_check":[out], "age_test":[bag],
            "extra_width":[out], "twinaudit":[out/"twins_765301"],
            "repeated":[main/"wake.bin", "--all"], "stabilize":[out],
            "ambiguity":[out], "delivery_check":[out],
        }
        batch([(k, args, k+".json") for k,args in tests.items()])
        if sys.platform == "linux" and hasattr(os, "sched_getaffinity"):
            launch(("speed", [bag,765301], "speed.json"))
    verify(out, full)
    if full:
        from tablolar import verify_tables
        verify_tables(out)
    if full:
        subprocess.run([sys.executable, "-B", str(ROOT/"karsilastir.py")], check=True)
    print("Ana sonuç", read(main/"scores.json")["clean"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tam", action="store_true", help="Sekiz akış ve ek sınamalar")
    parser.add_argument("--is", dest="jobs", type=int, choices=range(1,9), default=3, help="Eş zamanlı işlem sınırı")
    parser.add_argument("--cikti", type=Path, help="Yeni, tercihen depo dışı çalışma dizini")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Denetimler için Python'u -O olmadan çalıştırın.")
    if args.cikti:
        work = args.cikti.resolve()
        if work.is_relative_to(ROOT/"deney"):
            raise SystemExit("Çıktı deney kodu dizininin dışında olmalı.")
        work.mkdir(parents=True, exist_ok=False)
        run(work, args.tam, args.jobs)
    else:
        with tempfile.TemporaryDirectory() as td:
            run(Path(td), args.tam, args.jobs)
