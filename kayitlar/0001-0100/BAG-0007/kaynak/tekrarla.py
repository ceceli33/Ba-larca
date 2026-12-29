"""Tekrarlanan her çıktıyı geçici klasörde oluştur ve arşivle karşılaştır."""
from pathlib import Path
import os,tempfile,subprocess,sys,hashlib,shutil
P=Path(__file__).resolve().parent
def run():
    if not __debug__:raise RuntimeError('Python doğrulamalarını etkinleştirin.')
    env=os.environ.copy()
    for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):env[k]='1'
    if (P/'SHA256SUMS').exists():
        for row in (P/'SHA256SUMS').read_text().splitlines():
            h,path=row.split('  ',1)
            assert hashlib.sha256((P/path).read_bytes()).hexdigest()==h,path
        print('Dosya bütünlüğü doğrulandı.',flush=True)
    steps=[('karar','deney','sonuc','T01, T09–10'),('frekans','deney','sonuc','T02–04'),
           ('degisim','deney','sonuc','T05–06'),('gorme','deney','sonuc','T07–08'),
           ('karar','secim','secim','Ayrı ses okuyucusu'),('aktarim','deney','sonuc','Aktarım'),
           ('aktarim','boyut','boyut','Boyut kontrolü')]
    # İç içe BAG-0006 kopyası ortak FSDD okuyucusunu bir üst klasörden alır.
    if not (P/'fsdd.py').is_file():
        sys.path.insert(0, str(P.parent))
    from fsdd import recordings
    wav=recordings()
    with tempfile.TemporaryDirectory() as td:
        work=Path(td)/P.name
        shutil.copytree(P,work,ignore=shutil.ignore_patterns('*.bin','*.npz','yeni.csv','*.wav','__pycache__','.git'))
        from olcum import prepare
        prepare(work, wav, env)
        for folder,name,result,stage in steps:
            out=Path(td)/(folder+result+'.json')
            src=work/folder
            subprocess.run([sys.executable,'-B',str(src/(name+'.py')),'--output',str(out)],
                           env=env,cwd=src,check=True,stdout=subprocess.DEVNULL)
            expected=P/folder/(result+'.json')
            assert out.read_bytes()==expected.read_bytes(),str(expected)+' farklı'
            print(stage,'birebir eşleşti',flush=True)
if __name__=='__main__':run()
