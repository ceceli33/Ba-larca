"""Jakobovski ve FSDD katkıcıları. FSDD v1.0.10 (CC BY-SA 4.0).
Kaynak https://github.com/Jakobovski/free-spoken-digit-dataset
https://creativecommons.org/licenses/by-sa/4.0/
Yalnızca sabit revizyondaki araştırma verilerini indirir, dışarıya dosya göndermez.
"""
import hashlib, os, re, tempfile, urllib.request, zipfile
from pathlib import Path
REV='d6938f9bf1545aa66d8489fc9f1385a7abd64282'
URL='https://codeload.github.com/Jakobovski/free-spoken-digit-dataset/zip/'+REV

def git_blob(data):
    return hashlib.sha1(b'blob %d\x00'%len(data)+data).hexdigest()

def manifest():
    table=Path(__file__).with_name('fsdd_kaynak.csv').read_text(encoding='utf8')
    files={}
    for row in table.splitlines()[1:]:
        name,h=row.split(',')
        if not (re.fullmatch('[0-9]_[a-z]+_[0-9]+[.]wav',name) and re.fullmatch('[0-9a-f]{40}',h)) or name in files:
            raise ValueError('Geçersiz FSDD kaynak satırı')
        files[name]=h
    if not files:raise ValueError('Kaynak listesi boş')
    return files

def fill(z,dest,missing):
    for name,h in missing.items():
        item=z.getinfo('free-spoken-digit-dataset-'+REV+'/recordings/'+name)
        if item.file_size>1048576:raise ValueError(name)
        data=z.read(item)
        if git_blob(data)!=h:raise ValueError('Git özeti eşleşmedi '+name)
        with tempfile.NamedTemporaryFile(dir=dest,delete=False) as t:
            t.write(data)
        Path(t.name).replace(dest/name)

def recordings():
    source=os.environ.get('FSDD_RECORDINGS')
    dest=(Path(source).expanduser() if source else Path.home()/'.cache'/'baglarca'/REV/'recordings').resolve()
    files=manifest()
    missing={k:v for k,v in files.items() if not (dest/k).is_file() or git_blob((dest/k).read_bytes())!=v}
    if missing:
        if source:raise ValueError(f'FSDD_RECORDINGS dizininde eksik ya da farklı kayıt sayısı {len(missing)}. İlk dosya {next(iter(missing))}')
        dest.mkdir(parents=True,exist_ok=True)
        print('FSDD v1.0.10, CC BY-SA 4.0 • Açık kaynak arşivi GitHub’dan indiriliyor.',flush=True)
        with tempfile.TemporaryFile() as f:
            with urllib.request.urlopen(URL,timeout=120) as stream:
                while block:=stream.read(1024*1024):
                    if f.tell()+len(block)>128*1024*1024:raise ValueError('Beklenmedik arşiv boyutu')
                    f.write(block)
            f.seek(0)
            with zipfile.ZipFile(f) as z:fill(z,dest,missing)
    print(f'FSDD • {len(files)} kaynak dosyanın Git özeti doğrulandı.',flush=True)
    return dest
if __name__=='__main__':recordings()
