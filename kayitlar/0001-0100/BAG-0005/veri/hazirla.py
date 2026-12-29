"""FSDD v1.0.10 dosyalarını kaynak dizin(ler)inden oku. Çıktı yalnız sayısal ölçüler."""
from olcum import features,KNOWN,NEW
import numpy as np, csv,hashlib,wave,sys
from pathlib import Path

def readings(extra=False,fresh=False):
    for role,people,takes in [('train',KNOWN,(5,6,7,10)),('dev',KNOWN,(0,1,8,9)),('test',NEW,tuple(range(15,23)))]:
        if extra:
            if role!='test':continue
            role='last' if fresh else 'verify';takes=tuple(range(31,39) if fresh else range(23,31))
        for digit in range(10):
            for person in people:
                for j,index in enumerate(takes):
                    tag='train' if role=='train' else ('old' if j<len(takes)//2 else 'new')
                    yield role,tag,digit,f'{digit}_{person}_{index}.wav'

def make(path,dirs,extra=False,fresh=False):
    hashes=set()
    with open(path,'w',encoding='utf-8',newline='') as o:
        w=csv.writer(o,lineterminator='\n')
        for i,(role,tag,d,name) in enumerate(readings(extra,fresh)):
            p=next(x/name for x in dirs if (x/name).is_file())
            with wave.open(str(p)) as f:
                assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(8000,1,2)
                raw=f.readframes(f.getnframes())
            h=hashlib.sha256(raw).hexdigest()
            assert h not in hashes
            hashes.add(h)
            x=np.frombuffer(raw,'<i2').astype(float)
            w.writerow([role,tag,name,h,'clean',0,*features(x)])
            if role=='train':continue
            for rep in range(1 if role=='dev' else 4):
                g=np.random.default_rng((9500123 if fresh else 8412345 if extra else 412345)+1000*rep+i)
                n=g.normal(size=x.shape)
                n*=np.linalg.norm(x)/np.linalg.norm(n)
                for level,snr in [('normal',30),('hard',15)]:
                    q=np.clip(np.rint(x+n*10**(-snr/20)),-32768,32767)
                    w.writerow([role,tag,name,h,level,rep,*features(q)])
    assert len(hashes)==(160 if extra else 480)

if __name__=='__main__':
    extra='--ek' in sys.argv or '--yeni' in sys.argv
    make(sys.argv[1],[Path(x) for x in sys.argv[2:] if x not in ('--ek','--yeni')],extra,'--yeni' in sys.argv)
