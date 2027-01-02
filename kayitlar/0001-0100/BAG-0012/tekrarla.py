"""BAG-0012 için hızlı dosya denetimi ve iki modelin çevrimdışı tekrarı."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hizli', action='store_true', help='Yalnız dosyaları doğrula')
    args = parser.parse_args()
    liste = (ROOT/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    for line in liste:
        digest, name = line.split('  ', 1)
        src = (ROOT/name).resolve()
        if not src.is_relative_to(ROOT) or hashlib.sha256(src.read_bytes()).hexdigest() != digest:
            raise SystemExit('Dosya özeti farklı. '+name)
    print(f'{len(liste)} dosya doğrulandı.', flush=True)
    if args.hizli:
        return
    for yol, kayit in [('bg9/denetle.py','bg9'), ('bg9/ayrim.py','ayrim'), ('avul/denetle.py','avul')]:
        sonuc = subprocess.check_output([sys.executable, '-B', '-X', 'utf8', str(ROOT/yol)], cwd=ROOT)
        if json.loads(sonuc) != json.loads((ROOT/'kanit'/(kayit+'.json')).read_text(encoding='utf-8')):
            raise SystemExit(yol+' çıktısı farklı. Sürümleri, BLAS ve CPU farklarını inceleyin.')
        print(yol+' ölçümleri ve kayıtlı sonuçlar eşleşti.', flush=True)


if __name__ == '__main__':
    main()
