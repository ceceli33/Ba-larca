"""BAG-0004. Yedi deneyi ve dört yerel ikili dosyayı temiz bir kopyada doğrular."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
BINARIES = {
    "ag.b4": "e3d7377d5fd5ed60fff04325d0a11a1bceb596ae936d3a871c74d043f03ab451",
    "arsiv.b4": "d3a5a39fb530e526789cee7d2b5ec7a5f3ced83974ad202d0265829e1873f6ac",
    "ortak16.b4": "03d566cf29f2f1e8dc4c846d3f4ab88d1eeee738b65d0d6011cebe2fa11ff5d7",
    "olay16.b4": "5b3cd1f39bbbfd9cef4a323bafc0f87b0bc3632a086c0dbc7a0a3c2c9c7974b6",
}
CHECKS = [
    ("ortak", "deney", "sonuc", "T04–06", ("ag.b4", "arsiv.b4")),
    ("qhm", "deney", "sonuc", "T07", ()),
    ("avul", "deney", "sonuc", "T08", ()),
    ("sinir", "deney", "sonuc", "T09", ()),
    ("ortak", "kontrol", "kontrol", "T10 ayrı grup", ("ortak16.b4", "olay16.b4")),
    ("ortak", "son_kontrol", "son", "T10 duyarlılık", ()),
    ("ortak", "sinama", "sinama", "T10 bağımsız okuyucu", ()),
]


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"SHA-256 farklı çıktı. Dosya {path.name}")


def check_source():
    manifest = ROOT / "SHA256SUMS"
    if manifest.is_file():
        for row in manifest.read_text(encoding="utf-8").splitlines():
            digest, name = row.split("  ", 1)
            path = (ROOT / name).resolve()
            if not path.is_relative_to(ROOT):
                raise ValueError("Kayıt dizininin dışında dosya yolu")
            verify(path, digest)
        print("Kaydın dosya özetleri doğrulandı.", flush=True)


def run(dest):
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise RuntimeError("Doğrulama için Python optimizasyonunu kapatın.")
    if dest is not None:
        dest = dest.expanduser().resolve()
        if dest.exists() or dest.is_relative_to(ROOT) or any((p / ".git").exists() for p in dest.parents):
            raise ValueError("Depo dışında, henüz var olmayan bir yerel çalışma dizini seçin.")
    check_source()
    env = os.environ.copy()
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env[key] = "1"
    with tempfile.TemporaryDirectory(prefix="bag0004-") as tmp:
        work = Path(tmp) / "BAG-0004"
        work.mkdir()
        # Kaynak dizinde önceki bir çalışmadan model bulunsa bile onu kopyalama.
        for folder in ("ortak", "veri", "qhm", "avul", "sinir"):
            (work / folder).mkdir()
            for src in (ROOT / folder).iterdir():
                if src.is_file() and src.suffix in {".py", ".csv", ".json", ".md"}:
                    shutil.copyfile(src, work / folder / src.name)
        for name in ("oku.py", "requirements.txt", "PLAN.md", "T10_PLAN.md"):
            shutil.copyfile(ROOT / name, work / name)
        for folder, script, saved, stage, outputs in CHECKS:
            wd = work / folder
            result = wd / f"{saved}.json"
            result.unlink()  # Yeniden yazılmayan bir sonuç denetimden geçemez.
            args = [sys.executable, "-B", f"{script}.py", "--output", result.name]
            if outputs:
                args += ["--model", outputs[0], "--gallery", outputs[1]]
            subprocess.run(args, env=env, cwd=wd, check=True, stdout=subprocess.DEVNULL)
            expected = (ROOT / folder / result.name).read_text(encoding="utf-8")
            if json.loads(result.read_text(encoding="utf-8")) != json.loads(expected):
                raise ValueError(f"Sayım farklı çıktı. Aşama {stage}")
            for name in outputs:
                verify(wd / name, BINARIES[name])
            print(stage, "eşleşti.", flush=True)
        sample = subprocess.check_output(
            [sys.executable, "-B", "oku.py", "--kelime", "üç"], cwd=work, env=env
        )
        if json.loads(sample) != json.loads((work / "ortak/sinama.json").read_bytes())["metin"]:
            raise ValueError("Tek sözcükle okuma farklı çıktı.")
        if dest is not None:
            shutil.copytree(work, dest)
            print("Yerel çalışma kopyası", dest)
    print("Yedi JSON sonucu ve dört ikili dosyanın SHA-256 özeti doğrulandı.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--yerel", type=Path, metavar="DİZİN",
                        help="Doğrulanmış çalışma kopyasını depo dışında yeni bir dizinde tut.")
    run(parser.parse_args().yerel)
