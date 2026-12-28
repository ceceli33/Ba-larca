"""FSDD konuşma dalgalarını sabit zaman dilimli mel spektrumu özetlerine dönüştür."""
from pathlib import Path
import csv, wave, hashlib
import numpy as np
from argparse import ArgumentParser

KNOWN=('jackson','nicolas','theo','george')
NEW=('lucas','yweweler')

def features(x):
    x=x.astype(np.float64)
    x=x/max(abs(x).max(),1)
    x=np.r_[x[0],x[1:]-.96*x[:-1]]
    if len(x)<200: x=np.pad(x,(0,200-len(x)))
    frames=np.lib.stride_tricks.sliding_window_view(x,200)[::80]
    spec=abs(np.fft.rfft(frames*np.hanning(200),256))**2
    freq=np.fft.rfftfreq(256,1/8000)
    edges=700*(np.exp(np.linspace(0,np.log(1+4000/700),26))-1)
    filters=np.maximum(0,np.minimum((freq-edges[:-2,None])/np.diff(edges)[:-1,None],
                          (edges[2:,None]-freq)/np.diff(edges)[1:,None]))
    logmel=np.log(spec@filters.T+1e-7)
    valid=spec.sum(1)>spec.sum(1).max()*.006
    if valid.any():
        idx=np.where(valid)[0]; logmel=logmel[idx[0]:idx[-1]+1]
    c=np.cos(np.pi/24*(np.arange(24)+.5)*np.arange(1,14)[:,None])
    cep=logmel@c.T
    steps=np.arange(len(cep))+.5
    centers=(np.arange(8)+.5)*len(cep)/8
    w=np.exp(-.5*((steps-centers[:,None])/max(.55,len(cep)/12))**2)
    a=w@cep/w.sum(axis=1,keepdims=True)
    v=np.r_[a.ravel(),cep.mean(axis=0),cep.std(axis=0)]
    return np.round(v,5)

def convert(root,out):
    seen=set()
    with open(out,'w',encoding='utf8',newline='') as outfp:
        writer=csv.writer(outfp,lineterminator='\n')
        for s in KNOWN+NEW:
            for label in range(10):
                for take in ((0,1,5,6,7) if s in KNOWN else (0,1,2,3,4)):
                    name=f'{label}_{s}_{take}.wav'
                    with wave.open(str(root/name)) as f:
                        assert (f.getnchannels(),f.getsampwidth(),f.getframerate())==(1,2,8000)
                        pcm=f.readframes(f.getnframes())
                    sha=hashlib.sha256(pcm).hexdigest()
                    assert sha not in seen
                    seen.add(sha)
                    writer.writerow([name,sha,*features(np.frombuffer(pcm,'<i2'))])
        assert len(seen)==300

def read(path):
    rows={'train':[],'known':[],'new':[]}
    with open(path,encoding='utf8') as fp:
        for name,sha,*values in csv.reader(fp):
            y,s,i=name[:-4].split('_')
            part='new' if s in NEW else ('train' if int(i)>=5 else 'known')
            rows[part].append((values,int(y),s))
    return {k:(np.array([v[0] for v in rr],float),np.array([v[1] for v in rr]),np.array([v[2] for v in rr])) for k,rr in rows.items()}

if __name__=='__main__':
    p=ArgumentParser();p.add_argument('wav',type=Path);p.add_argument('csv')
    a=p.parse_args();convert(a.wav,a.csv)
