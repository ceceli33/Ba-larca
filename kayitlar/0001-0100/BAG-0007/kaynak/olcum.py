"""Geçici çalışma dizininde açık seslerden ölçü tablolarını kur."""
from pathlib import Path
import hashlib, subprocess, sys, zipfile

EXPECTED = {
    "aktarim/ek.npz": "7d4d8a6021e5166ead75b002f962d7267fc890752f3598137df1bf7d848d5b78",
    "frekans/olcum.npz": "5a89de2f7664171597bef20923b6d530e1d2b3f6a5cddb4443e9532308adbe57",
    "karar/enerji.npz": "6dc93a570586c9fe0f5d49e801dcf8d2c8e457469ac8094373cefa148cf2208d",
}


def digest(path):
    # Sıkıştırma ve ZIP zaman damgası yerine sıralı NPY içeriklerini doğrula.
    h = hashlib.sha256()
    with zipfile.ZipFile(path) as f:
        for name in sorted(f.namelist()):
            h.update(name.encode() + b'\0' + f.read(name))
    return h.hexdigest()


def prepare(work, wav, env):
    def call(script, *args):
        subprocess.run([sys.executable, '-B', str(work/script), *map(str,args)],
                       check=True, env=env, cwd=work)
    expected = (work/'karar/kaynak.csv').read_bytes()
    call('karar/hazirla.py', wav, work/'karar')
    if (work/'karar/kaynak.csv').read_bytes() != expected:
        raise ValueError('Kaynak kayıt listesi veya PCM özetleri değişmiş.')
    call('frekans/hazirla.py', wav, '--output', work/'frekans/olcum.npz')
    call('aktarim/hazirla_ek.py', wav, '--output', work/'aktarim/ek.npz')
    for relative, value in EXPECTED.items():
        if digest(work/relative) != value:
            raise ValueError(f'{relative} ölçü dizilerinin özeti farklı.')
    call('veri/kontrol.py')
    print('Üç ölçüm tablosu yeniden oluşturuldu ve doğrulandı.', flush=True)
