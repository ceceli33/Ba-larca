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
    steps=[('merkez','deney','sonuc','T01, T08–10'),('hata','deney','sonuc','T02–03'),
           ('duyu','deney','sonuc','T04–05'),('dikkat','deney','sonuc','T06–07'),
           ('merkez','denetim','denetim','Ek kontroller'),('merkez','secim','secim','Bağımsız okuma')]
    from fsdd import recordings
    wav=recordings()
    with tempfile.TemporaryDirectory() as td:
        work=Path(td)/P.name
        shutil.copytree(P,work,ignore=shutil.ignore_patterns('*.bin','*.npz','yeni.csv','*.wav','__pycache__','.git'))
        fresh=work/'veri/yeni.csv'
        subprocess.run([sys.executable,'-B',str(work/'veri/hazirla.py'),str(fresh),str(wav),'--yeni'],
                       env=env, cwd=work,check=True)
        expected='7af6f1b474c0baee3b0eac0581d056b00ddd4ec5c4742d539182dbba331afa11'
        assert hashlib.sha256(fresh.read_bytes()).hexdigest()==expected,'Son ölçüm tablosu özeti farklı'
        print('Son ölçüm tablosu yeniden oluşturuldu ve doğrulandı.',flush=True)
        for folder,name,result,stage in steps:
            out=Path(td)/(folder+result+'.json')
            src=work/folder
            subprocess.run([sys.executable,'-B',str(src/(name+'.py')),'--output',str(out)],
                           env=env,cwd=src,check=True,stdout=subprocess.DEVNULL)
            expected=P/folder/(result+'.json')
            assert out.read_bytes()==expected.read_bytes(),str(expected)+' farklı'
            print(stage,'birebir eşleşti',flush=True)
if __name__=='__main__':run()
