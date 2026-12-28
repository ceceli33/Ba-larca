"""Stand-alone NumPy experiment. Per-event payload: 16 B audio + 16 B vision.
This program persists only counts and settings. Run python3 -B izler.py
"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
from pathlib import Path
import json, argparse

N=128
MODES=('int8','brief','fly','haar16','haar_sign','haar_raw')
SENSES=('audio','image','both')
FIT=range(53100,53108)
CAL=range(53200,53216)
TEST=range(53300,53332)

def events(r):
    # Four classes of 32 lines and noise bands. Fresh event-specific details.
    ids=r.permutation(np.repeat(np.arange(4), N//4))
    a=(ids*np.pi/4+r.normal(0,.105,N))[:,None,None]
    y,x=np.mgrid[-5.5:6:1,-5.5:6:1]
    z=x*np.cos(a)+y*np.sin(a)-r.uniform(-2.1,2.1,(N,1,1))
    contrast=r.choice([-1.,1.],(N,1,1))*r.uniform(45,101,(N,1,1))
    line=r.uniform(101,155,(N,1,1))+contrast*np.exp(-.5*(z/r.uniform(.65,1.45,(N,1,1)))**2)
    # Keep a fixed texture for repeated events, later remove it as a stress test.
    tex=r.normal(0,14,line.shape)
    center=(np.array([850,2200,3900,6100])[ids]+r.normal(0,180,N))[:,None]
    return line,tex,center

def waveform(r,center):
    f=np.fft.rfftfreq(1024,1/16000)
    s=np.fft.irfft(np.fft.rfft(r.normal(size=(N,1024)))*np.exp(-.5*((f-center)/310)**2))
    return r.uniform(2200,5800,(N,1))*(s/s.std(1,keepdims=True)+r.normal(0,.72,s.shape))

def capture(r,im,w):
    im=np.rint(im+r.normal(0,8,im.shape)).clip(0,255).astype(np.uint8)
    w=np.rint(w+r.normal(0,1100,w.shape)).clip(-32768,32767).astype('<i2')
    return im,w

def trial(seed):
    r=np.random.default_rng(seed)
    line,tex,center=events(r)
    w=waveform(r,center)
    fresh,noise,c=events(r)
    shifted=np.pad((line+tex)[:,:,:-1],((0,0),(0,0),(1,0)),mode='edge')
    delayed=np.pad(w[:,:-32],((0,0),(32,0))) # 2 ms
    captures=[capture(r,line+tex,w),capture(r,line+tex,w),capture(r,fresh+noise,waveform(r,c)),
              capture(r,shifted,delayed),capture(r,line+r.normal(0,14,line.shape),waveform(r,center))]
    # Shuffle query order independently of memory position.
    perm=r.permutation(N)
    return [captures[0]]+[(im[perm],s[perm]) for im,s in captures[1:]],perm

def scale(x):
    return (x-x.mean(1,keepdims=True))/np.maximum(x.std(1,keepdims=True),1e-7)

def haar(n):
    if n==1: return np.ones((1,1))
    return np.vstack((np.kron(haar(n//2),[1,1]),np.kron(np.eye(n//2),[1,-1])))/np.sqrt(2)

# Area-averaging 12x12 -> 8x8. No zero padding.
P=np.eye(12).repeat(2,axis=1).reshape(12,8,3).mean(2).T
H8,H16=haar(8),haar(16)
def features(raw):
    im,s=raw
    im=im.astype(float)
    s=s.astype(float)
    img4=im.reshape(N,4,3,4,3).mean((2,4)).reshape(N,16)
    audio16=np.log1p((abs(np.fft.rfft(s)[:,1:])**2).reshape(N,16,32).mean(2))
    spec=np.log1p((abs(np.fft.rfft(s.reshape(N,8,128))[:,:,1:])**2).reshape(N,8,16,4).mean(3))
    img8=P@im@P.T
    out=[]
    for old,v,h in ((audio16,spec,H16),(img4,img8,H8)):
        flat=scale(v.reshape(N,-1))
        co=(H8@flat.reshape(v.shape)@h.T).reshape(N,-1)
        co[:,0]=0.
        out.append((scale(old),flat,co))
    return out

def calibration():
    sets=[features(trial(seed)[0][0]) for seed in FIT]
    stats=[]
    for d in [0,1]:
        v=np.vstack([a[d][2] for a in sets])
        stats.append((v.mean(0).astype('f4'),np.maximum(v.std(0),1e-4).astype('f4')))
    return stats

def mappings(dim):
    r=np.random.default_rng(53373+dim)
    return tuple(np.array([r.choice(dim,size=k,replace=False) for i in range(n)],dtype=np.uint8) for k,n in ((2,128),(6,256)))

MAP=[mappings(128),mappings(64)]
def encode(data,stat,d):
    old,f,co=data
    pair,fly=MAP[d]
    out={}
    out['int8']=np.rint(old*36).clip(-127,127).astype('i1').view('u1')
    out['brief']=np.packbits(f[:,pair[:,0]]>f[:,pair[:,1]],axis=1)
    out['fly']=np.argsort(-f[:,fly].sum(2),axis=1,kind='stable')[:,:16].astype('u1')
    z=(co-stat[0])/stat[1]
    ix=np.argsort(-abs(z),axis=1,kind='stable')[:,:16]
    out['haar16']=(ix+128*(np.take_along_axis(z,ix,1)<0)).astype('u1')
    # Audio has 128 transforms and vision has 64. In vision, add a bit for |z| >= 1.
    mask=z>0 if d==0 else np.hstack((z>0,abs(z)>=1))
    out['haar_sign']=np.packbits(mask,axis=1)
    raw_mask=co>0 if d==0 else np.hstack((co>0,abs(co)>=1))
    out['haar_raw']=np.packbits(raw_mask,axis=1)
    return out

def decode(buf,k):
    if k=='int8':
        x=buf.view('i1').astype(float)
        return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
    if k in ('brief','haar_sign','haar_raw'):
        return (np.unpackbits(buf,axis=1).astype(float)*2-1)/np.sqrt(128)
    x=np.zeros((N,256))
    x[np.arange(N)[:,None],buf]=.25
    return x

def evaluate(seed,stats,dev):
    raws,gold=trial(seed)
    enc=[[encode(q,stats[d],d) for d,q in enumerate(features(raw))] for raw in raws]
    for mode in MODES:
        packed=[np.hstack([e[d][mode] for d in [0,1]]).tobytes() for e in enc]
        assert all(len(b)==4096 for b in packed)
        emb=[[decode(np.frombuffer(b,dtype='u1').reshape(N,32)[:,d*16:(d+1)*16],mode) for d in [0,1]] for b in packed]
        for i,label in enumerate(('replay','new','shift','regenerated'),1):
            if dev and label!='new': continue
            audio,img=[np.round(emb[i][d]@emb[0][d].T,10) for d in [0,1]]
            scores=[audio,img,(audio+img)/2]
            for cue,s in zip(SENSES,scores):
                yield mode,cue,label,s.max(1),s.argmax(1)==gold
            if not dev:
                yield mode,'agree',label,(audio,img),gold
            if label=='replay':
                cross=(audio+np.roll(img,1,axis=0))/2
                yield mode,'both','mismatch',cross.max(1),np.zeros(N,dtype=bool)
                yield mode,'agree','mismatch',(audio,np.roll(img,1,axis=0)),gold

def run():
    stats=calibration()
    cuts={(m,d):[] for m in MODES for d in SENSES}
    for seed in CAL:
        for m,d,_,scores,_ in evaluate(seed,stats,True):
            cuts[m,d].extend(scores.tolist())
    # Reject ties, target at most 5% false acceptance on calibration.
    cuts={k:sorted(a)[-1-int(len(a)*.05)] for k,a in cuts.items()}
    result={m:{d:{'threshold':cuts[m,d]} for d in SENSES} for m in MODES}
    for seed in TEST:
        for m,d,label,score,ok in evaluate(seed,stats,False):
            if d=='agree':
                result[m].setdefault(d,{})
                sa,si=score
                passed=(sa.max(1)>cuts[m,'audio'])&(si.max(1)>cuts[m,'image'])&(sa.argmax(1)==si.argmax(1))
                ok=sa.argmax(1)==ok
            else:
                passed=score>cuts[m,d]
            counts={'n':N,'accept':int(passed.sum())}
            if label not in ('new','mismatch'):
                counts.update(hit=int((passed & ok).sum()))
                if d!='agree': counts.update(forced=int(ok.sum()))
            dest=result[m][d].setdefault(label,{})
            for key,n in counts.items(): dest[key]=dest.get(key,0)+n
    return dict(conditions={'fit_seed':list(FIT),'cal_seed':list(CAL),'test_seed':list(TEST),
                   'slots':N,'per_event_bytes':32,'payload_bytes':N*32,
                   'shared_arrays_bytes':{'int8':0,'brief':sum(m[0].nbytes for m in MAP),
                    'fly':sum(m[1].nbytes for m in MAP),'haar16':sum(a.nbytes+b.nbytes for a,b in stats),
                    'haar_sign':sum(a.nbytes+b.nbytes for a,b in stats), 'haar_raw':0}},results=result)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--save',type=Path)
    args=ap.parse_args()
    doc=run()
    if args.save: args.save.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
    for m,v in doc['results'].items():
        for d,a in v.items():
            print(m,d,*[round(100*a[label][key]/a[label]['n'],2) for label,key in 
                       [('replay','hit'),('new','accept'),('shift','hit'),('regenerated','hit'),('mismatch','accept')] if label in a])
