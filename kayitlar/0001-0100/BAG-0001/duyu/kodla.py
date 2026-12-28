"""T100 duyularında görev ve kayıt kimliği. NumPy dışında ek paket gerekmez."""
import argparse
import hashlib
import json
import struct
import sys
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = (
    ("gorme100/vision.py", "aa3d47a9f66ff7efceaaa5478b30f528159df56159fb8804ac3e7f4461da0f9d"),
    ("ses100/hearing.py", "1f5621581b945bba056919b3cf5cdc6220a82de416d955abaeddc2a39029c345"),
)
H = struct.Struct("<IHBB")   # milliseconds, stream, version, codec
FIELDS = (list(range(7,13)), [0,1,2], [3,4,5,6], [16+i for i in range(20) if i!=18])
COUNTS = (3,3,2,3)
KEYS = ("shape", "color", "size", "sound", "all_four", "image_id", "sound_id", "pair_id", "read2_image_id", "read2_sound_id", "read2_pair_id")
MODES = (64,32,8,4,2,1,0)
GROUP = 12
assert H.size==8


def load(source):
    # Sadece incelenen iki dosyanın byte karşılığı doğrulanınca içe aktarılır.
    mods=[]
    for filename,digest in SOURCE:
        code=(source/Path(filename).name).read_bytes()
        if hashlib.sha256(code).hexdigest()!=digest:
            raise ValueError("Beklenmeyen sürüm: "+filename)
        mod=types.ModuleType(Path(filename).stem)
        exec(compile(code,filename,"exec"),mod.__dict__)
        mods.append(mod)
    return mods


class SecondReader:
    """T100 üreticisinin sahne ve kaynak değişkenlerini aynı bırakıp sensör gürültüsünü tazeler."""
    def __init__(self,seed,mode):
        self.base=np.random.default_rng(seed)
        self.extra=np.random.default_rng([seed,87740655])
        self.mode=mode
    def __getattr__(self,name):
        redirect=(self.mode=="vision" and name in ("poisson","standard_normal")) or (
                    self.mode=="hearing" and name=="normal")
        return getattr(self.extra if redirect else self.base,name)


class Sensor:
    """NumPy'ı global değiştirmeden sadece incelenmiş üretecin yerel çağrılarını yönlendirir."""
    def __init__(self,mode):
        self.random=types.SimpleNamespace(default_rng=lambda seed:SecondReader(seed,mode))
    def __getattr__(self,name):
        return getattr(np,name)


def reread(mod,label,seed):
    native=mod.np
    try:
        mod.np=Sensor(mod.__name__)
        return mod.render(*label,seed,True)
    finally:
        mod.np=native


def generate(eye,ear,seed,hard):
    sensor,noise=[np.random.default_rng(s) for s in np.random.SeedSequence([seed,int(hard)]).spawn(2)]
    if hard:
        labels=np.repeat(np.array(list(np.ndindex(3,3,2,3))), GROUP, axis=0)
    else:
        visual=np.tile(np.array(list(np.ndindex(3,3,2))), (10,1))
        audio=np.repeat(np.arange(3),60)
        sensor.shuffle(visual);sensor.shuffle(audio)
        labels=np.column_stack([visual,audio])
    first=[];second=[];third=[]
    for s,c,d,a in labels:
        vseed,aseed=int(sensor.integers(2**62)),int(sensor.integers(2**62))
        rgb=eye.render(int(s),int(c),int(d),vseed,hard)
        pcm=ear.render(int(a),int(d),aseed,hard)
        assert rgb.shape==(64,64,3) and rgb.nbytes==12288
        assert pcm.shape==(4000,) and pcm.nbytes==8000
        first.append(np.r_[eye.feature(rgb),ear.feature(pcm)])
        if hard:
            # Aynı sayısal kayda ek okuma gürültüsü; farklı bir sahne üretmiyoruz.
            r2=np.rint(np.clip(rgb+noise.normal(0,3,rgb.shape),0,255)).astype(np.uint8)
            p2=np.rint(np.clip(pcm+noise.normal(0,82,pcm.shape),-32768,32767)).astype(np.int16)
            second.append(np.r_[eye.feature(r2),ear.feature(p2)])
            r3=reread(eye,(int(s),int(c),int(d)),vseed)
            p3=reread(ear,(int(a),int(d)),aseed)
            assert not np.array_equal(r3,rgb) and not np.array_equal(p3,pcm)
            third.append(np.r_[eye.feature(r3),ear.feature(p3)])
    return labels,np.array(first),np.array(second),np.array(third)


def centers(features,labels):
    return [np.stack([features[labels[:,j]==k][:,columns].mean(axis=0) for k in range(n)])
            for j,(n,columns) in enumerate(zip(COUNTS,FIELDS,strict=True))]


def predict(x,books):
    return np.stack([np.sum((x[:,None,cols]-b[None,:,:])**2,axis=2).argmin(axis=1)
                for b,cols in zip(books,FIELDS,strict=True)],axis=1)


def descriptors(x,bits):
    if bits in (32,64):
        d=np.dtype('<f4' if bits==32 else '<f8')
        packed=np.frombuffer(x.astype(d).tobytes(),np.uint8).reshape(len(x),-1)
        recovered=np.frombuffer(packed.tobytes(),d).reshape(x.shape).astype(float)
    else:
        limit=2**bits-1
        codes=np.rint(np.clip(x,0.,1.)*limit).astype(np.uint8)
        shifts=np.arange(bits,dtype=np.uint8)
        binary=((codes[:,:,None]>>shifts)&1).reshape(len(x),-1)
        packed=np.packbits(binary,axis=1,bitorder='little')
        recovered=np.unpackbits(packed,axis=1,count=36*bits,bitorder='little')
        recovered=(recovered.reshape(len(x),36,bits)<<shifts).sum(2)
        assert np.array_equal(recovered,codes)
        recovered=recovered/limit
    return packed,recovered


def class_only(x,books):
    # 54 olası karar aynı bayta sığar. Kayıttan ayrıntı geri gelmez.
    y=predict(x,books)
    packed=np.ravel_multi_index(y.T,COUNTS).astype(np.uint8).reshape(-1,1)
    recovered=np.stack(np.unravel_index(packed.ravel(),COUNTS),axis=1)
    assert np.array_equal(y,recovered)
    return packed,recovered


def recall(stored,query):
    # Aynı gerçek sınıfın 12 adayı. Eşit uzaklıkta rastgele cevap için beklenen hak.
    # Aynı kayıt her zaman tek adaydır; dizin ya da etiket mesafe hesabına giremez.
    s=stored.astype(float).reshape(-1,GROUP,stored.shape[1])
    q=query.astype(float).reshape(s.shape)
    dist=np.sum((q[:,:,None,:]-s[:,None,:,:])**2,axis=3)
    winners=np.isclose(dist,dist.min(axis=2,keepdims=True),rtol=0.,atol=1e-13)
    return float((np.diagonal(winners,axis1=1,axis2=2)/winners.sum(axis=2)).mean())


def run(i,eye,ear):
    seed=720300+i
    yl,train,_,_=generate(eye,ear,seed,False)
    y,x,query,fresh=generate(eye,ear,seed,True)
    original=centers(train,yl)
    scores={}
    for b in MODES:
        if b:
            books=centers(descriptors(train,b)[1],yl)
            packed,mem=descriptors(x,b)
            _,q=descriptors(query,b)
            _,f=descriptors(fresh,b)
            pred=predict(mem,books)
            v,a=mem[:,:16],mem[:,16:]
            vq,aq=q[:,:16],q[:,16:]
            vf,af=f[:,:16],f[:,16:]
        else:
            books=original
            packed,mem=class_only(x,books)
            _,q=class_only(query,books)
            _,f=class_only(fresh,books)
            pred=mem
            # One-hot, böylece farklı sınıflar arasında sıra varsayımı yoktur.
            v,a=[np.column_stack([np.eye(COUNTS[k])[mem[:,k]] for k in cols]) for cols in ((0,1,2),(3,))]
            vq,aq=[np.column_stack([np.eye(COUNTS[k])[q[:,k]] for k in cols]) for cols in ((0,1,2),(3,))]
            vf,af=[np.column_stack([np.eye(COUNTS[k])[f[:,k]] for k in cols]) for cols in ((0,1,2),(3,))]
        data=b"".join(H.pack(250*j,1,1,b)+row.tobytes() for j,row in enumerate(packed))
        assert len(data)==len(y)*(H.size+packed.shape[1])
        assert np.array_equal(np.frombuffer(data,np.uint8).reshape(len(y),-1)[:,H.size:],packed)
        hits=pred==y
        rates=[*hits.mean(0),hits.all(1).mean(),recall(v,vq),recall(a,aq),
               recall(np.column_stack([v,a]),np.column_stack([vq,aq])),
               recall(v,vf),recall(a,af),recall(np.column_stack([v,a]),np.column_stack([vf,af]))]
        scores[str(b)]={"bytes_per_event":len(data)//len(y),"payload":packed.shape[1],
                        "bytes_centers_f64":sum(t.nbytes for t in books),
                        "correct":[*map(int,hits.sum(0)),int(hits.all(1).sum())],
                        "percent":{k:float(100*z) for k,z in zip(KEYS,rates,strict=True)}}
    return dict(seed=seed,calibration=len(yl),test=len(y),results=scores)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,default=HERE/'tekrar.json')
    args=ap.parse_args()
    eye,ear=load(HERE.parent/'kaynak')
    roots=[run(i,eye,ear) for i in range(8)]
    summary={}
    for key in roots[0]['results']:
        rows=[r['results'][key] for r in roots]
        means={k:round(float(np.mean([r['percent'][k] for r in rows])),5) for k in KEYS}
        spans={k:[round(float(fn([r['percent'][k] for r in rows])),5) for fn in (min,max)] for k in KEYS}
        summary[key]=dict(bytes=rows[0]["bytes_per_event"],f64_centers=rows[0]["bytes_centers_f64"],
                          correct=np.sum([r['correct'] for r in rows],axis=0).tolist(),
                          percent=means,range_across_seeds_pct=spans)
        print(key,summary[key]['bytes'],means,flush=True)
    report=dict(source=dict(SOURCE),python=sys.version.split()[0],numpy=np.__version__,
                header="<IHBB",raw_bytes=20288,group_size=GROUP,roots=roots,summary=summary)
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
