"""Bağlarca 0.001 • AVUL 0.005 REV10 • Yayımlanan sayımları bağımsız denetle.

python -B say.py Dibekgoz
Yalnız Python 3.11+ standart kitaplığı ve iki sürümün dokuz JSON dosyası gerekir.
Dibekgoz deposundan kod çalıştırılmaz. Bu kontrol kayıtlı sayım ve özetleri
karşılaştırır. Ham kararları üretmez, sınavı veya eğitimi yeniden çalıştırmaz.
"""
import hashlib
import json
from pathlib import Path
import sys

# Dibekgoz f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a
IZ = "7f51fb29c83c35e65542dcdd6a3df24e02807da3f232ba43e147a5f967e8fa9a"
ESKI = (90, 90, 90, 90, 80, 80, 85, 80, 85, 80)
YENI = (90, 85, 80, 80, 80, 80, 85, 80, 80, 75)
GRUP = "VUTNEFK"
KOL = "main base pair rev9 readpair oldread noalt random focus uniform allnew".split()


def kontrol(kosul, mesaj):
    if not kosul:
        raise ValueError(mesaj)


def oku(kok):
    # Sırayla dokuz SHA-256 değerinin ham baytlarını birleştirip tekrar özetle.
    iz = hashlib.sha256()
    veriler = {}
    for surum, adlar in [("0.004", "kararlar sayim"), ("0.005", "A B C D ortak gecmis ozet")]:
        for ad in adlar.split():
            p = kok
            for bolum in ("avul", surum, "kayit", ad + ".json"):
                p = p / bolum
                kontrol(not p.is_symlink(), f"Simgesel bağlantı kabul edilmez • {p}")
            kontrol(p.is_file() and p.resolve().is_relative_to(kok), f"Erişilemeyen kayıt • {p}")
            ham = p.read_bytes()
            iz.update(hashlib.sha256(ham).digest())
            veriler[ad] = json.loads(ham)
    kontrol(iz.hexdigest() == IZ, "Kayıt içeriği farklı. Belirtilen Git sürümünü kullanın.")
    return veriler


def esik(yuzde, adet):
    return (yuzde * adet + 99) // 100


def gecer(satirlar, baraj):
    # Her çağrı bir öğrenciyi veya bir havuzdaki 12 kişilik bir grubu sınar.
    n = 256 * len(satirlar)
    sayilar = [sum(sutun) for sutun in zip(*satirlar, strict=True)]
    if any(sayilar[i] < esik(y, n) for i, y in enumerate(baraj)):
        return False
    if sum(sayilar[:10]) < esik(85, n * 10):
        return False
    if baraj == YENI:
        hata, onarim = sayilar[10:]
        return hata > 0 and onarim >= esik(80, hata)
    return True


def hesapla(v, havuzlar, kol):
    kalan = set()
    grup_gecti = True
    dogru = 0
    for h in havuzlar:
        veri = v[h] if h in "ABCD" else v["gecmis"][h]
        kontrol(set(veri[kol]) == set(GRUP), "Grup listesi farklı")
        for g in GRUP:
            satirlar = veri[kol][g]["rows"]
            kontrol(len(satirlar) == 12, "Grup büyüklüğü farklı")
            for i, row in enumerate(satirlar):
                kontrol(len(row) == 12 and all(type(x) is int and 0 <= x <= 256 for x in row),
                        "Öğrenci sayımları geçersiz")
                kontrol(0 <= row[8] - row[11] <= 256 - row[10] and row[11] <= row[10],
                        "19. alanın onarım sayıları tutarsız")
                dogru += sum(row[:10])
                if not gecer([row], YENI):
                    kalan.add(f"{g}{i:02d}")
            if not gecer(satirlar, YENI):
                grup_gecti = False
    sonuc = dict(n=84-len(kalan), failed=sorted(kalan), correct=dogru, passed=not kalan and grup_gecti)
    kontrol(sonuc == v["ozet"][havuzlar][kol], f"Özetle fark • {havuzlar} • {kol}")
    return sonuc


def main(kok):
    v = oku(kok)
    ortak = 0
    for h in "AB":
        # Ortak kol tüm gruplarda aynı. Her sıra ve havuz bir kez sayılır.
        kayit = v["ortak"][h]
        rows = kayit["rows"]
        kontrol(kayit["sha256"] == v["kararlar"][h]["ana"], "Eski karar özeti farklı")
        kontrol(rows == v["sayim"][h]["ana"] and len(rows) == 12, "Eski sayım farklı")
        kontrol(gecer(rows, ESKI) and all(gecer([r], ESKI) for r in rows), "İlk on alan geçmedi")
        ortak += sum(map(sum, rows))
    print(f"1–10 • ortak kol • {ortak}/61440 doğru • iki eski karar özeti eşleşti")
    for havuz, baslik in [("AB", "Ana"), ("CD", "Ek"), ("ABCD", "Birlikte"), ("efgh", "Tarihsel")]:
        sonuc = {k: hesapla(v, havuz, k) for k in (KOL if havuz != "efgh" else ["main"])}
        r = sonuc["main"]
        print(f"{baslik} {havuz} • {r['n']}/84 • 11–20 doğru {r['correct']}/{215040*len(havuz)}"
              f" • {'geçti' if r['passed'] else 'geçmedi'}", *r["failed"])
        if havuz == "AB":
            sabit = sonuc["pair"]["correct"]
            print(f"Sabit ikili {sabit} doğru • REV10 farkı {r['correct']-sabit:+d}")
    for h, g, i in [("A", "K", 7), ("B", "K", 7), ("B", "V", 8), ("e", "U", 7)]:
        veri = v[h] if h in "AB" else v["gecmis"][h]
        row = veri["main"][g]["rows"][i]
        print(f"{g}{i:02d} • {h} • alan 19 • {row[8]}/256 doğru • onarım {row[11]}/{row[10]}"
              f" • gereken {esik(80, row[10])}")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Kullanım • python -B say.py Dibekgoz")
    main(Path(sys.argv[1]).resolve(strict=True))
