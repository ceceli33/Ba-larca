"""Bağlarca BAG-0002 · Kaynakları veya sonuçları değiştirmeden kayıtlı dört ölçüm grubunu denetle."""
import subprocess,tempfile,sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError("Python -O kullanmayın.")
with tempfile.TemporaryDirectory() as td:
    for name,labels in [('dil','02 03'),('odak','04 05'),('bellek','08 09'),('ortak','01 06 07 10')]:
        p=HERE/name
        out=Path(td)/(name+'.json')
        subprocess.run([sys.executable,'-B','deney.py','--output',out],cwd=p,check=True,stdout=subprocess.DEVNULL)
        if json.loads(out.read_text(encoding="utf8"))!=json.loads((p/'sonuc.json').read_text(encoding="utf8")):
            raise RuntimeError('Sonuçlarda fark oluştu. Sayısal kütüphaneleri ve biçim desteğini kontrol edin. '+name)
        print('Eşleşti',name,labels,flush=True)
print('On turdaki denetimler tamamlandı.')
