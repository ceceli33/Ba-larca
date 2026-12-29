"""BAG-0007 için geçici çalışma ağacı ve doğrudan dinleme çağrıları."""
from contextlib import contextmanager
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
from kaynak.olcum import prepare

ROOT = Path(__file__).resolve().parent


@contextmanager
def prepared(env):
    from fsdd import recordings
    wav = recordings()
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)/'BAG-0007'
        shutil.copytree(ROOT,work,ignore=shutil.ignore_patterns(
            '*.bin','*.npz','*.wav','__pycache__','.git'))
        prepare(work/'kaynak',wav,env)
        yield work


def standalone(name):
    if (ROOT/'kaynak/karar/enerji.npz').is_file():
        return
    env = os.environ.copy()
    for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
        env[k]='1'
    with prepared(env) as work:
        subprocess.run([sys.executable,'-B',str(work/name),*sys.argv[1:]],
                       check=True,env=env)
    raise SystemExit(0)
