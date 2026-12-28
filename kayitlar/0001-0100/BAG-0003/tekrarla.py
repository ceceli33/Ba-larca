"""BAG-0003 · On oturumu ve ek denetimleri geçici dizinde doğrula."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MODEL_SHA256 = "bf2ac26e152e3e4e8fe7a12eb09d975e730b79fe6b5fe1c3bf94734ceabfec9a"
STEPS = (
    ("ortak", "01 + 02"), ("duyu", "03 + 04"), ("ses_kontrol", "04 ek"),
    ("anlam", "05 + 08"), ("uyku", "06 + 07"), ("aykiri", "09"),
    ("denetim", "10 atama"), ("ifade", "10 karar"), ("olay", "10 örnek"),
)


def run():
    if not __debug__:
        raise RuntimeError("Doğrulamaları kapatmayın.")
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env[key] = "1"
    with tempfile.TemporaryDirectory(prefix="bag0003-") as td:
        dest = Path(td)
        model = dest / "ornek.bag"
        for name, stage in STEPS:
            path = ROOT / name
            portion = path.is_dir()
            exe = path / "deney.py" if portion else path.with_suffix(".py")
            saved = path / "sonuc.json" if portion else path.with_suffix(".json")
            out = dest / (name + ".json")
            args = [sys.executable, "-B", str(exe)]
            if portion:
                args.append("--output")
            args.append(str(out))
            if name in ("ortak", "denetim", "olay"):
                args.extend(("--model", str(model)))
            subprocess.run(args, cwd=exe.parent, check=True, env=env, stdout=subprocess.DEVNULL)
            if json.loads(out.read_text(encoding="utf-8")) != json.loads(saved.read_text(encoding="utf-8")):
                raise RuntimeError("Sayım farkı " + name)
            if name == "ortak":
                if sha256(model.read_bytes()).hexdigest() != MODEL_SHA256:
                    raise RuntimeError("Model özeti farklı. Sayısal kitaplık ve işlemciyi denetleyin.")
                print("Geçici modelin SHA-256 özeti eşleşti.", flush=True)
            print(stage, "eşleşti", flush=True)
    print("On oturum ve ek denetimler tamamlandı.")


if __name__ == "__main__":
    run()
