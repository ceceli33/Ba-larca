"""Bağlarca kayıt dizinlerini oluşturur, doğrular ve tek kayıtlık ZIP üretir.
Yalnızca Python 3.12 standart kütüphanesi gerekir. Ağ erişimi yoktur.
"""
import argparse
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "kayitlar"
URL = "https://github.com/ceceli33/Ba-larca/releases/tag/"
FORM = re.compile(r"BAG-([0-9]{4})")
EXCLUDE = re.compile(r"(?i)drive\.google\.com|docs\.google\.com|googleusercontent\.com|/content/drive|/workspace/|/mnt/data/|libfile_|gh[pousr]_[a-z0-9]{20}|github_pat_|BEGIN [A-Z ]*PRIVATE KEY|\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b(?!\()")
EXT = {".md", ".py", ".json", ".c", ".h", ".txt", ".csv", ".avb"}


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def folder(key):
    m = FORM.fullmatch(key)
    need(m and int(m[1]) > 0, f"Geçersiz kayıt kimliği {key}")
    first = ((int(m[1]) - 1) // 100) * 100 + 1
    return D / f"{first:04d}-{min(9999, first + 99):04d}" / key


def tag(row):
    return f"{row['id'].lower()}-r{row['revizyon']:02d}"


def read(p):
    r = json.loads((p / "kayit.json").read_text(encoding="utf-8"))
    need(p == folder(r["id"]), f"Kayıt dizini hatalı {p.name}")
    need(type(r["revizyon"]) is int and 1 <= r["revizyon"] <= 99, p.name)
    date.fromisoformat(r["tarih"])
    for field in ("baslik", "hat", "durum"):
        need(bool(re.fullmatch(r"[^=+@|\r\n-][^|\r\n]{0,119}", r[field])), field)
    for doc in ["README.md", "SURUM.md", *r["kanit"]]:
        need((p/doc).is_file() and (p/doc).resolve().is_relative_to(p), doc)
    return r


def scan(p):
    files = {}
    for src in sorted(p.rglob("*")):
        rel = src.relative_to(p).as_posix()
        need(not src.is_symlink(), rel)
        if src.is_dir() or rel == "SHA256SUMS":
            continue
        need(src.suffix in EXT and all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", n)
             for n in Path(rel).parts), f"Dosya inceleme gerektiriyor {rel}")
        need(not re.search(r"(?i)credential|secret|token|private|ozel", rel), rel)
        b = src.read_bytes()
        if src.suffix == ".avb":
            need(b.startswith(b"DKA1") and len(b) in (3189,4096), rel)
        else:
            need(not EXCLUDE.search(b.decode("utf-8")), f"Özel bilgi olasılığı {rel}")
        files[rel] = sha256(b).hexdigest()
    return "".join(f"{value}  {name}\n" for name,value in files.items())


def sync(path, content, write):
    raw = content.encode("utf-8")
    if write:
        path.write_bytes(raw)
    else:
        need(path.is_file() and path.read_bytes() == raw, f"Fark bulundu {path.name}")


def catalog(write=False):
    groups = {}
    data = {}
    paths = sorted(p for p in D.glob("*/*") if p.is_dir())
    need(paths, "Kayıt bulunamadı")
    for p in paths:
        r = read(p)
        key = r["id"]
        need(key not in data, f"Yinelenen kayıt {key}")
        for old in r["onceki"]:
            need(old in data and old < key, f"Önceki kaydı doğrulayın {old}")
        data[key] = r
        groups.setdefault(p.parent, []).append(r)
        # Bir kayıt güncellenirken diğer kayıtların özetleri yenilenmez.
        sync(p/"SHA256SUMS", scan(p), False)
    index = ["# Bağlarca kayıt dizini", "",
             f"**{len(data)} kayıt** · [CSV'de ara](katalog.csv) · [Dosyalama düzeni](../ARSIV.md)", "",
             "| Numara aralığı | Kayıt sayısı | Son kayıt |", "|---|---:|---|"]
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(["id","revizyon","tarih","hat","baslik","durum","oturum","onceki","dizin","surum"])
    for group, rows in groups.items():
        index.append(f"| [{group.name}]({group.name}/) | {len(rows)} | {rows[-1]['id']} |")
        lines = [f"# Bağlarca · {group.name}", "", "[Tüm gruplar](../) · [CSV](../katalog.csv)", "",
                 "| Kayıt | Tarih | Araştırma | Durum | Sürüm |", "|---|---|---|---|---|"]
        for r in rows:
            key = r["id"]
            url = URL+tag(r)
            lines.append(f"| [{key}]({key}/) | {r['tarih']} | {r['baslik']} | {r['durum']} | [R{r['revizyon']:02d}]({url}) |")
            out.writerow([key,r["revizyon"],r["tarih"],r["hat"],r["baslik"],r["durum"],len(r["oturumlar"]),
                          " ".join(r["onceki"]),str(folder(key).relative_to(ROOT)),url])
        sync(group/"README.md", "\n".join(lines)+"\n", write)
    sync(D/"README.md","\n".join(index)+"\n",write)
    sync(D/"katalog.csv",buf.getvalue(),write)
    print(f"{len(data)} kayıt ve {len(groups)} grup doğrulandı.")


def pack():
    ref = (ROOT/"YAYIN").read_text().strip()
    m = re.fullmatch(r"(bag-[0-9]{4})-r[0-9]{2}",ref)
    need(m, "Sürüm etiketi hatalı")
    p = folder(m[1].upper())
    r = read(p)
    need(tag(r) == ref, "Revizyon ve etiket farklı")
    sync(p/"SHA256SUMS",scan(p),False)
    dest = ROOT/"dist"
    dest.mkdir(exist_ok=True)
    archive = dest/f"Baglarca-{ref}.zip"
    # Yalnızca denetlenmiş listedeki dosyalar ve lisans arşive girer.
    members = {line.split("  ",1)[1] for line in (p/"SHA256SUMS").read_text().splitlines()}
    need("LICENSE.md" not in members, "Lisans kökten eklenir")
    with zipfile.ZipFile(archive,"w") as z:
        for n in sorted(members | {"SHA256SUMS","LICENSE.md"}):
            src = (ROOT if n=="LICENSE.md" else p) / n
            info = zipfile.ZipInfo(f"{r['id']}/{n}",date.fromisoformat(r['tarih']).timetuple()[:3]+(0,0,0))
            info.external_attr = 0o100644 << 16
            info.create_system = 3
            z.writestr(info,src.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    digest = sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n")
    print(f"{archive.name}  {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("komut",choices=["yol","ozet","dizin","kontrol","paket"])
    parser.add_argument("kimlik",nargs="?")
    args = parser.parse_args()
    if args.komut in ("yol","ozet"):
        p = folder(args.kimlik or "")
        if args.komut == "ozet":
            read(p)
            sync(p/"SHA256SUMS",scan(p),True)
        print(p.relative_to(ROOT))
    elif args.komut == "paket":
        pack()
    else:
        catalog(args.komut == "dizin")
