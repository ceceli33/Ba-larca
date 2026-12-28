"""Bağlarca DK4-T09 · Yanlış bağlama ve gecikme deneyi. Yalnız NumPy ve standart Python."""
import argparse
import json
from pathlib import Path
import numpy as np

SEEDS=range(49001,49009)
K,D,N=16,32,512
CASES=("uzak","benzer","eşzamanlı_çeldirici","eşzamanlı_hedef",
       "zaman_aynı","bağlam_ters","eş_yok_uzak","eş_yok_benzer")
METHODS=("anlık","tek_gecikme","bağlam","içerik","toplam","uzlaşma","bağlar_karışık")
# Mutlak hata için 60 zaman birimi, içerik için 7/32 işaret.
# Birlikte puanlamada 30 zaman birimi bir işaret farkına denktir.
LAG=np.array([-80,80])


def signatures(rng):
    # Sekiz görsel veya işitsel aile. Her ailede dört işaretle ayrılan iki üye.
    even=rng.integers(0,2,(K//2,D))
    code=np.repeat(even,2,axis=0)
    for i in range(1,K,2):
        code[i,rng.choice(D,4,replace=False)]^=1
    return code


def corrupt(x,noise):
    return x ^ (noise < .10)


def learn(x,y,badge,times):
    # Tek kaynaklı örneklerde gruplama ve görüntü-ses çifti verilmiş.
    # Boyutlar 16 grup × 16 tekrar × 32 işaret. Etiket adı verilmez.
    def centre(a):
        return (2*a.sum(axis=1)>a.shape[1]).astype(int)
    return centre(x),centre(y),float(times.mean()),np.array([
        times[badge==b].mean() for b in (0,1)])


def nearest(d):
    best=d.min(axis=-1)
    unique=(d==best[...,None]).sum(axis=-1)==1
    return np.where(unique,d.argmin(axis=-1),-1)


def choose(d,cut):
    return np.where(d.min(1)<=cut,nearest(d),-1)


def classify(x,book):
    return nearest((x[...,None,:]!=book).sum(-1))


def decide(model,picture,sounds,when,badge,extra=False):
    # Girdiler görülen ipucu ve rastgele sıralı iki sestir. Doğru sıra verilmez.
    visuals,acoustics,global_time,times=model
    label=classify(picture,visuals)
    # Sorgulanan görselde eşitlik varsa içerik yöntemleri yanıt vermez.
    gap=np.abs(when-times[badge,None])
    by_time=choose(gap,60)
    distance=(sounds!=acoustics[label.clip(0),None,:]).sum(-1)
    distance[label<0]=D+1
    by_cue=choose(distance,7)
    answers={
        "anlık":choose(np.abs(when),60),
        "tek_gecikme":choose(np.abs(when-global_time),60),
        "bağlam":by_time,
        "içerik":by_cue,
        "toplam":choose(distance+gap/30.,8),
        "uzlaşma":np.where(by_time==by_cue,by_time,-1),
    }

    if extra:
        # İlk sonuçtan sonra eklenen denetim. Tek bir ses de bağımsız olarak
        # doğru görselin beklediği adrese gitmeli. Gerçek sınıf bilgisi yok.
        audio_label=classify(sounds,acoustics)
        same=(audio_label==label[:,None])&(label[:,None]>=0)&(distance<=7)
        response=np.where(same.sum(1)==1,same.argmax(1),-1)
        answers["iki_kimlik"]=response
        answers["iki_kimlik_ve_zaman"]=np.where(response==by_time,response,-1)
    return answers


def summarize(pred,true):
    yes=pred>=0
    return dict(n=len(pred),correct=int(((pred==true)&yes).sum()),
                wrong=int(((pred!=true)&yes).sum()),reject=int((~yes).sum()))


def world(seed,extra=False):
    methods=METHODS+("iki_kimlik","iki_kimlik_ve_zaman") if extra else METHODS
    r=np.random.default_rng(seed)
    vis,aud=signatures(r),signatures(r)
    # Adres dizilimi ve ailelerin komşuluğu puanlama kolaylığı sağlamasın.
    permutation=r.permutation(K)
    badges=np.tile([0,1],(K,8))
    learner=learn(corrupt(vis[permutation,None],r.random((K,16,D))),
                  corrupt(aud[permutation,None],r.random((K,16,D))),
                  badges,LAG[badges]+r.integers(-20,21,(K,16)))
    inverse=np.argsort(permutation)
    damaged=(learner[0],np.roll(learner[1],1,axis=0),*learner[2:])
    # Tablo değişirken tekil ses örnekleri ve aday kümesi korunur.
    anchor=r.integers(K,size=N)
    sibling=anchor^1
    far=(anchor+2*r.integers(1,K//2,size=N))%K
    foil=far^1
    c=r.integers(2,size=N)
    swap=r.integers(2,size=N)
    order=np.stack([swap,1-swap],axis=1)
    noise_x,noise_y=[r.random((N,2,D)) for _ in range(2)]
    jitter=r.integers(-24,25,(N,2))
    out={}
    for case in CASES:
        absent=case.startswith("eş_yok")
        x2=far if case in ("uzak","eş_yok_uzak") else sibling
        ix=np.stack([anchor,x2],axis=1)
        iy=ix.copy()
        if absent:
            # Yanlış ses doğru zamana gelir, diğeri öteki zamana.
            iy[:,0]=sibling if case=="eş_yok_benzer" else far
            iy[:,1]=foil
            assert not np.any(iy==anchor[:,None])
        x=corrupt(vis[ix],noise_x)
        y=corrupt(aud[iy],noise_y)
        when=np.stack([LAG[c],LAG[1-c]],axis=1)+jitter
        if case=="eşzamanlı_çeldirici":
            when[:,1]=0
        if case=="eşzamanlı_hedef":
            when[:,0]=0
        if case=="zaman_aynı":
            when[:]=0
        seen_c=1-c if case=="bağlam_ters" else c
        rows=np.arange(N)[:,None]
        # İki görsel aynı anda. Soru daima ilk görsele aittir.
        pred=decide(learner,x[:,0],y[rows,order],when[rows,order],seen_c,extra)
        pred["bağlar_karışık"]=decide(damaged,x[:,0],y[rows,order],when[rows,order],seen_c)["içerik"]
        true=np.full(N,-1) if absent else swap
        cells={m:summarize(pred[m],true) for m in methods}
        recognized_x=classify(x,learner[0])==inverse[ix]
        recognized_y=classify(y,learner[1])==inverse[iy]
        all_seen=recognized_x.all(1)&recognized_y.all(1)
        # İki görüntü ve iki sesi tek tek hatasız tanımak, bağı doğru yapacak mı?
        out[case]=dict(visual_hits=int(recognized_x.sum()),audio_hits=int(recognized_y.sum()),
            all_items=int(all_seen.sum()),n=N,absent=absent,methods=cells,
            recognized_only={m:summarize(pred[m][all_seen],true[all_seen]) for m in methods})
    for m in ("içerik","bağlar_karışık"):
        assert out["benzer"]["methods"][m]==out["bağlam_ters"]["methods"][m]
    return dict(seed=seed,global_lag=learner[2],lag=learner[3].tolist(),cases=out)


def group(seeds,extra=False):
    if not __debug__:
        raise RuntimeError("Python denetimleri açık olmalı.")
    trials=[world(s,extra) for s in seeds]
    summary={}
    for case in CASES:
        rows=[t["cases"][case] for t in trials]
        total={k:sum(r[k] for r in rows) for k in ("n","visual_hits","audio_hits","all_items")}
        total["absent"]=rows[0]["absent"]
        for name in ("methods","recognized_only"):
            total[name]={}
            for m in rows[0][name]:
                scores={k:sum(r[name][m][k] for r in rows) for k in ("n","correct","wrong","reject")}
                assert scores["n"]==scores["correct"]+scores["wrong"]+scores["reject"]
                total[name][m]=scores
        summary[case]=total
    return dict(roles=K,bits=D,per_seed=N,summary=summary,rows=trials)


def run():
    main=group(SEEDS)
    main["confirmation"]=group(range(49101,49109),True)
    return main


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    args.output.write_text(json.dumps(run(),ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
