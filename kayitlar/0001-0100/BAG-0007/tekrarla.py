"""Açık ölçülerle CPU tekrarı. Üretilen ağırlıklar geçici dizinde kalır."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from gecici import prepared
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parent


def verify():
    if not __debug__:
        raise RuntimeError('Denetimleri devre dışı bırakmayın.')
    manifest = ROOT/'SHA256SUMS'
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            checksum, name = line.split('  ', 1)
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == checksum, name
        print('Paket dosyalarının özetleri doğrulandı.', flush=True)


def run(previous=False, jobs=2):
    verify()
    if jobs < 1:
        raise ValueError('İş sayısı en az 1 olmalıdır.')
    env = os.environ.copy()
    for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
        env[key] = '1'
    def command(script, *opts):
        subprocess.run([sys.executable, '-B', str(script), *map(str, opts)],
                       env=env, cwd=script.parent, check=True)
    if previous:
        command(ROOT/'kaynak/tekrarla.py')

    with prepared(env) as work:
        tmp = work.parent
        student = work/'ortak/ogrenci.bin'
        action = work/'ortak/eylem.bin'
        def step(script, result, *opts):
            dest = Path(tmp)/(result.replace('/','_')+'.json')
            cmd = [sys.executable,'-B',str(work/(script+'.py')),'--output',str(dest)]
            subprocess.run([*cmd,*map(str,opts)], env=env, cwd=work,
                           check=True, stdout=subprocess.DEVNULL)
            assert dest.read_bytes() == (ROOT/(result+'.json')).read_bytes(), result+' farklı'
            return result
        def check_weight(path, expected):
            assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, path.name
            print(path.name, 'geçici dizinde üretildi, özet eşleşti.', flush=True)
        print(step('ortak/ek', 'ortak/ek','--weights',student)+'.json aynı', flush=True)
        check_weight(student, json.loads((ROOT/'ortak/ek.json').read_text())['sha256'])
        print(step('dinle','ortak/dinle','--train-to',action)+'.json aynı', flush=True)
        check_weight(action, json.loads((ROOT/'ortak/eylem.json').read_text())['7121']['sha256'])
        parts = [('frekans/ek','frekans/ek'), ('ortak/deney','ortak/sonuc'),
                 ('degisim/deney','degisim/sonuc'), ('karar/deney','karar/sonuc'),
                 ('ortak/eylem','ortak/eylem'), ('frekans/deney','frekans/sonuc'),
                 ('karar/denetle','karar/denetim'), ('saglamlik','ortak/saglamlik')]
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            for done in as_completed([pool.submit(step, *p) for p in parts]):
                print(done.result()+'.json aynı', flush=True)
        step('dinle','ortak/dinle')
    print('10 JSON, iki ağırlık özeti ve geçici öğrenciyle yeniden okuma doğrulandı.',flush=True)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--onceki',action='store_true')
    p.add_argument('--is',type=int,default=2,dest='jobs')
    args = p.parse_args()
    run(args.onceki,args.jobs)
