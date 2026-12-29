"""BAG-0011. Önceki sonuçları ve yerel olarak üretilen tüm deneyleri denetle."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
STEPS = ('veri.py', 'hata.py', 'icerik.py', 'gecikme.py', 'birlesik.py', 'ek.py')
REPORTS = {'t01.json', 'hata.json', 'icerik.json', 'gecikme.json', 'birlesik.json', 'ek.json'}


def digest(path):
    """Satır sonlarını eşitle. NPZ'lerde sıkıştırma biçiminden bağımsız olarak dizileri özetle."""
    h = hashlib.sha256()
    if path.suffix == '.npz':
        with np.load(path, allow_pickle=False) as data:
            for name in sorted(data.files):
                a = data[name]
                header = json.dumps([name, a.dtype.str, a.shape], separators=(',', ':'))
                h.update(header.encode('ascii') + b'\n')
                h.update(a.tobytes(order='C'))
    else:
        binary = path.read_bytes()
        h.update(binary if path.suffix == '.bin' else binary.replace(b'\r\n', b'\n'))
    return h.hexdigest()


def check_tables(root):
    for key in ('birlesik', 'ek'):
        data = json.loads((root/'out'/(key+'.json')).read_text(encoding='utf-8'))
        groups = data['validation' if key == 'birlesik' else 'groups']
        assert len(groups) == 12
        for method, summary in data['pool'].items():
            results = [group['measures'][method] for group in groups.values()]
            for field in ('n', 'bad0', 'sound', 'fix', 'loss', 'bad1', 'actions', 'bit_reads'):
                assert sum(r[field] for r in results) == summary[field], (method, field)
            for r in results + [summary]:
                assert r['bad0'] - r['fix'] + r['loss'] == r['bad1']
                assert r['n'] == r['bad0'] + r['sound'] and r['deleted'] == 0


def audit(root):
    with (root/'out'/'ana_kayit.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    bank = (root/'out'/'ana_bellek.bin').read_bytes()
    assert len(rows) == 921 and len(bank) == 921 * 17
    fixed = lost = alarms = wrong = 0
    with np.load(root/'data'/'ana.npz', allow_pickle=False) as saved:
        a, b, target = [np.packbits(saved[k], axis=1) for k in ('a', 'b', 'truth')]
        useful = saved['useful']
    for i, row in enumerate(rows):
        assert i == int(row['id']) and int(row['effect_target']) == useful[i]
        assert a[i].tobytes().hex() == row['A'] and b[i].tobytes().hex() == row['before_B']
        assert target[i].tobytes().hex() == row['target_B']
        expected = bytes.fromhex(row['A'] + row['after_B']) + bytes([int(row['effect_after'])])
        assert expected == bank[17*i:17*i+17]
        before = row['effect_target'] == '1' and row['before_B'] == row['target_B']
        after = row['effect_target'] == row['effect_after'] and row['after_B'] == row['target_B']
        assert before == bool(int(row['correct_before'])) and after == bool(int(row['correct_after']))
        assert int(row['flagged']) == (int(row['effect_alarm']) | int(row['bit_alarm']))
        fixed += int(not before and after)
        lost += int(before and not after)
        alarms += int(before and int(row['flagged']))
        wrong += int(not after)
    assert (fixed, lost, alarms, wrong) == (58, 6, 35, 6)
    print('921 kayıt doğrulandı. 58 düzeltme, 6 kayıp, 35 yanlış alarm, 6 son hata.', flush=True)


def run():
    if not __debug__:
        raise RuntimeError('Denetimler için -O ve -OO seçeneklerini kapatın.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--hizli', action='store_true', help='Yalnız yayımlanan sonuçları denetle.')
    args = parser.parse_args()
    expected = json.loads((HERE/'beklenen.json').read_text(encoding='utf-8'))
    assert len(expected['data']) == 29 and len(expected['out']) == 9
    for name in REPORTS:
        assert digest(HERE/'out'/name) == expected['out'][name], name
    assert digest(HERE/'base'/'ani'/'sonuc.json') == expected['base']
    check_tables(HERE)
    print('Önceki bellek çıktısı, altı sonuç dosyası ve grup toplamları doğrulandı.', flush=True)
    if args.hizli:
        return
    with tempfile.TemporaryDirectory(prefix='bag0011-') as tmp:
        w = Path(tmp)
        for name in STEPS:
            shutil.copyfile(HERE/name, w/name)
        shutil.copytree(HERE/'base', w/'base', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        env = os.environ.copy()
        for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
            env[name] = '1'
        env['PYTHONUTF8'] = '1'
        env.pop('PYTHONOPTIMIZE', None)

        def launch(*command):
            print('Çalışıyor', *command, flush=True)
            subprocess.run([sys.executable, '-B', *command], cwd=w, env=env, check=True)

        launch('base/ani/deney.py', '--output', 'onceki.json')
        assert digest(w/'onceki.json') == expected['base'], 'BAG-0010 bellek sonucu'
        for file in STEPS:
            launch(file, *(['--rebuild'] if file == 'ek.py' else []))
        for folder in ('data', 'out'):
            actual = {p.name: digest(p) for p in (w/folder).iterdir() if p.is_file()}
            assert set(actual) == set(expected[folder]), (folder, set(actual) ^ set(expected[folder]))
            for name, value in actual.items():
                assert value == expected[folder][name], (folder, name)
            print(folder, len(actual), 'dosya yeniden üretildi ve doğrulandı.', flush=True)
        check_tables(w)
        audit(w)
    print('Tam tekrar geçti. Geçici çalışma dizini kaldırıldı.')


if __name__ == '__main__':
    run()
