"""Yalnız NumPy gerektiren, tek kayıt okuyabilen küçük BAG-0004 örneği."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import json,sys,argparse,wave
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'veri'))
from olcum import features

class Okuyucu:
    def __init__(self):
        raw=(ROOT/'ortak/ortak16.b4').read_bytes()
        assert raw[:4]==b'B4R1'
        fields=raw[4:].split(b'\0',10)
        self.terms=[x.decode() for x in fields[:10]]
        model=np.frombuffer(fields[-1],'<f4').astype(float)
        start=0
        self.nets=[]
        for d in (64,130):
            p=[]
            for dims in ((d,),(d,),(d,64),(64,),(64,10),(10,),(d,56)):
                length=int(np.prod(dims))
                p.append(model[start:start+length].reshape(dims));start+=length
            self.nets.append(p)
        assert start==len(model)
        self.gal=np.frombuffer((ROOT/'ortak/olay16.b4').read_bytes(),dtype='u1').reshape(-1,16)
        self.labels=self.gal[:,0]&15
        # Hızlı örnek için bitleri aç. Bu çalışma tamponu kalıcı kayıttan daha büyüktür.
        self.codes=np.unpackbits(self.gal[:,2:],axis=1).astype(float)*2-1
    def metin(self,w):
        w=w.strip().replace('İ','i').replace('I','ı').lower()
        if w not in self.terms:return {'durum':'sözlük dışında'}
        ids=np.flatnonzero(self.labels==self.terms.index(w)).tolist()
        return {'kavram':w,'aday_satırlar':ids,'tekil_anı':None,'durum':'duyusal ipucu gerekli'}
    def ses_ve_goruntu(self,image,sound):
        votes=[];probs=[]
        for i,(x,params) in enumerate(zip((image,sound),self.nets)):
            mu,sd,w,b,u,c,W=params
            x=np.asarray(x,dtype=float).reshape(-1)
            if x.shape!=mu.shape or not np.isfinite(x).all():raise ValueError('Geçersiz boyut veya ölçü')
            z=((x-mu)/sd).clip(-4,4)
            logits=np.tanh(z@w+b)@u+c
            e=np.exp(logits-logits.max());probs.append(e/e.sum())
            q=(x-mu if i==0 else z)@W
            q=q/max(np.linalg.norm(q),1e-10)
            scores=np.round(self.codes[:,i*56:i*56+56]@q/np.sqrt(56.),10)
            top=np.flatnonzero(scores==scores.max())
            votes.append(int(top[0]) if len(top)==1 else None)
        ix=votes[0] if votes[0]==votes[1] else None
        return {'girdi_kavramı':self.terms[int(np.argmax(probs[0]+probs[1]))],
                'görsel_aday':votes[0],'ses_adayı':votes[1],'tekil_anı':ix,
                'saklanan_kavram':None if ix is None else self.terms[self.labels[ix]]}
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--kelime',default='üç');ap.add_argument('--resim');ap.add_argument('--ses')
    args=ap.parse_args()
    if not all((ROOT/'ortak'/name).is_file() for name in ('ortak16.b4','olay16.b4')):
        ap.error('Bu yayında model yok. tekrarla.py --yerel ile bir kopya üretin ve onun içindeki oku.py dosyasını çalıştırın.')
    m=Okuyucu()
    if args.resim and args.ses:
        im=np.asarray(json.loads(Path(args.resim).read_text()),float)
        if im.size!=64 or im.min()<0 or im.max()>16:ap.error('64 parlaklık ölçüsü 0–16 arasında olmalı')
        with wave.open(args.ses) as f:
            if (f.getframerate(),f.getnchannels(),f.getsampwidth())!=(8000,1,2):ap.error('Tek kanallı 8 kHz PCM16 WAV bekleniyor')
            sound=features(np.frombuffer(f.readframes(f.getnframes()),'<i2'))
        result=m.ses_ve_goruntu(im,sound)
    elif args.resim or args.ses:ap.error('Ses ve görüntüyü birlikte verin.')
    else:result=m.metin(args.kelime)
    print(json.dumps(result,ensure_ascii=False,indent=2))
