"""BAG-0003 · DK3-T05 ve T08. Eğitim ve ölçüm için küçük Türkçe dünya."""
import os
for var in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[var] = "1"
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import unicodedata

import numpy as np


# Bir dünya dışından verilen sözlük. Öğrenici bu tablolara erişmez.
DEST = ("iskeleye","parka","istasyona","okula","çarşıya","ormana","oraya")
NAMES = ("iskele","park","istasyon","okul","çarşı","orman")
SUBJ = ("ben","sen","o")
WORDS = (
    (("gittim gittin gitti", "gitmedim gitmedin gitmedi"),
     ("gidiyorum gidiyorsun gidiyor", "gitmiyorum gitmiyorsun gitmiyor"),
     ("gideceğim gideceksin gidecek", "gitmeyeceğim gitmeyeceksin gitmeyecek")),
    (("yürüdüm yürüdün yürüdü", "yürümedim yürümedin yürümedi"),
     ("yürüyorum yürüyorsun yürüyor", "yürümüyorum yürümüyorsun yürümüyor"),
     ("yürüyeceğim yürüyeceksin yürüyecek", "yürümeyeceğim yürümeyeceksin yürümeyecek")))
DIMS = (7,2,3,3,2)
ROLES = ("hedef","eylem","kişi","zaman","olumsuzluk")
DEICTIC = 6
ALL = list(product(*(range(n) for n in DIMS)))


def phrase(r, pattern=0):
    place,action,person,tense,neg = r
    dest,pron = DEST[place],SUBJ[person]
    verb = WORDS[action][tense][neg].split()[person]
    return " ".join(((dest,verb),(pron,dest,verb),(verb,dest,pron))[pattern])+"."


def heldout(r, mode):
    place,a,p,t,n=r
    if mode=="birleşim":
        return (place + 2*a + p + 2*t + 2)%3==0
    if mode=="çekim":
        return (a + p + t)%3==2
    raise ValueError(mode)


def normalize(q):
    return unicodedata.normalize("NFC",q).translate(str.maketrans("İI","iı")).lower().strip(" !.…").split()


def features(text):
    # Sözlükten çekim veya kök çözümlemesi yok. Sıra ihmal edilir.
    out=Counter()
    for word in normalize(text):
        word="^"+word+"$"
        for w in range(2,6):
            out.update(word[i:i+w] for i in range(len(word)-w+1))
    return out


def matrix(texts,vocab):
    x=np.zeros((len(texts),len(vocab)))
    for i,text in enumerate(texts):
        for key,v in features(text).items():
            if key in vocab:
                x[i,vocab[key]]=v
    return x/np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))


class Reader:
    """Karakter parçalarından bağımsız rol puanlarını örneklerden öğrenir."""
    def __init__(self,examples):
        self.lex={w for text,_ in examples for w in normalize(text)}
        self.vocab={k:i for i,k in enumerate(sorted({k for q,r in examples for k in features(q)}))}
        x=matrix([q for q,r in examples],self.vocab)
        labels=np.array([r for q,r in examples])
        y=np.hstack([np.eye(n)[labels[:,j]] for j,n in enumerate(DIMS)])
        # Doğrusal ridge, kapalı biçimde en küçük kareler, önceden sabit ceza.
        self.w=x.T @ np.linalg.solve(x@x.T+0.03*np.eye(len(x)),y)

    def predict(self,text):
        scores=(matrix([text],self.vocab)@self.w)[0]
        return tuple(int(z.argmax()) for z in np.split(scores,np.cumsum(DIMS)[:-1]))


def score(reader, test, pattern, memory):
    gold=np.array(test)
    texts=[phrase(r,pattern) for r in test]
    pred=np.array([reader.predict(q) for q in texts])
    hits=(gold==pred)
    exact=hits.all(axis=1)
    pairs=[(i,i+1) for i in range(0,len(gold),2)]
    assert all(tuple(gold[i,:4])==tuple(gold[j,:4]) and
               gold[i,4]==0 and gold[j,4]==1 for i,j in pairs)
    return dict(n=len(test), exact=int(exact.sum()),
                by_role={k:int(hits[:,i].sum()) for i,k in enumerate(ROLES)},
                literal_memory=sum(memory.get(q)==r for q,r in zip(texts,test)),
                counterfactual_pairs=len(pairs),
                both_correct=sum(bool(exact[i] and exact[j]) for i,j in pairs),
                polarity_collision=sum(bool(pred[i,4]==pred[j,4]) for i,j in pairs),
                all_words_seen=sum(all(w in reader.lex for w in normalize(q)) for q in texts),
                first_misses=[dict(text=texts[i],expected=gold[i].tolist(),got=pred[i].tolist())
                              for i in np.flatnonzero(~exact)[:4]])


def language():
    t05={}
    for mode in ("birleşim","çekim"):
        train=[r for r in ALL if not heldout(r,mode)]
        test=[r for r in ALL if heldout(r,mode)]
        assert not set(train)&set(test)
        tr=[(phrase(r,u),r) for r in train for u in (0,1)]
        model=Reader(tr)
        if mode=="birleşim":
            first=model
        if mode=="çekim":
            assert not set(phrase(r).split()[-1] for r in train)&set(phrase(r).split()[-1] for r in test)
        t05[mode]=dict(train_roles=len(train),train_sentences=len(tr),trained_words=len(model.lex),
            dimensions=len(model.vocab),coefficients=model.w.size,weight_bytes=model.w.nbytes,
            train_correct=sum(model.predict(q)==r for q,r in tr),
            canonical=score(model,test,0,dict(tr)),reordered=score(model,test,2,dict(tr)))
    return t05, first


# Yalnız veri üreteci bunları bilir. Doğal görüntü, konuşma veya çevre kaydı yoktur.
RGB = np.array([[.15,.55,.83],[.55,.81,.29],[.55,.56,.6],
                [.92,.74,.41],[.84,.35,.30],[.19,.51,.27]])
POWER = np.array([[1,.9,.7,.6,.45,.28,.18,.13],[.22,.16,.15,.2,.3,.7,1,.5],
                  [.9,.7,.3,1,.5,.22,.11,.05],[.13,.2,1,.24,.48,.12,.1,.07],
                  [.31,.69,.93,.81,.53,.37,.23,.1],[.34,.61,.71,.9,1,.85,.72,.46]])
Y,X = np.mgrid[:16,:16]


def synthetic(k,g,hard=False):
    """Her sahne için farklı ışık ve doku, 0,2 saniye renklendirilmiş gürültü."""
    jitter=.28 if hard else .065
    tint=RGB[k]+g.normal(0,jitter,3)
    pattern=np.sin((X * np.cos(k)+Y * np.sin(k))*.4+g.uniform(0,6.28))
    image=tint+.11*pattern[:,:,None]+g.normal(0,.06,(16,16,3))
    image=np.rint(np.clip(image,0,1)*255).astype(np.uint8)
    scale=POWER[k]*np.exp(g.normal(0,.67 if hard else .13,8))
    spectrum=np.fft.rfft(g.normal(0,1,1600))
    spectrum[1:]*=scale.repeat(100)
    wave=np.fft.irfft(spectrum)
    audio=np.rint(np.clip(wave/wave.std()*3700,-32768,32767)).astype("<i2")
    return image,audio


def cue(image,audio):
    # Gözlemden 3 renk ve 8 bant genliği. Yer adı veya sıra verilmiyor.
    sight=image.mean(axis=(0,1))/255.
    sound=np.abs(np.fft.rfft(audio)[1:]).reshape(8,100).mean(axis=1)
    return np.r_[sight,sound/sound.max()]


def fit_senses(reader,examples):
    totals=np.zeros((6,11))
    counts=np.zeros(6,int)
    for text,image,audio in examples:
        key=reader.predict(text)[0]
        totals[key]+=cue(image,audio)
        counts[key]+=1
    assert (counts>0).all()
    return totals/counts[:,None]


def training_pairs(g):
    # Yalnız eğitim kapsamındaki olumlu geçmiş cümleler.
    for k in range(6):
        texts=[phrase(r) for r in ALL if r[0]==k and r[2:]==(0,0,0) and not heldout(r,"birleşim")]
        for i in range(16):
            yield texts[i%len(texts)],*synthetic(k,g)


def think(reader,associations,history,query):
    """Yalnız metin geçmişi ve soru. Adres, yanıt, yeni görüntü veya ses yok."""
    place,act,person,tense,neg=reader.predict(query)
    if place==DEICTIC:
        hints=set()
        # Son iki söz. İlgili olumlu sözler tek yerde uzlaşmalı.
        for line in history[-2:]:
            if not set(normalize(line)).issubset(reader.lex):
                hints.add(DEICTIC)
                continue
            k,_,speaker,_,negative=reader.predict(line)
            if person==speaker and not negative:
                hints.add(k)
        if len(hints)==1:
            place=next(iter(hints))
    known=place!=DEICTIC
    decision=bool(known and person==0 and tense==2 and not neg)
    return dict(place=place,action=act,allow=decision,negative=neg,
                sensory=associations[place].copy() if known else None)


def old_phrase(k):
    return next(phrase(r) for r in ALL if r[0]==k and r[2]==0 and r[3]<2 and
                r[-1]==0 and heldout(r,"birleşim"))


def compare(expected, proposals):
    return int(np.argmin(np.sum((proposals-expected)**2,axis=1)))


def add_score(counts,key,pred,choices,truth):
    result=counts.setdefault(key,dict(n=0,visual=0,audio=0,both=0))
    sight=compare(pred[:3],choices[:,:3])==truth
    sound=compare(pred[3:],choices[:,3:])==truth
    result["n"]+=1
    result["visual"]+=int(sight)
    result["audio"]+=int(sound)
    result["both"]+=int(sight and sound)


def evaluate_memory(reader):
    contexts={}
    senses={}
    demo={}
    seeds=[]
    yes,no,walk="Oraya gideceğim.","Oraya gitmeyeceğim.","Oraya yürüyeceğim."
    known_texts={phrase(r,u) for r in ALL if not heldout(r,"birleşim") for u in (0,1)}
    assert yes.lower() not in known_texts and no.lower() not in known_texts
    for seed in range(831,839):
        rng=np.random.default_rng(seed)
        model=fit_senses(reader,training_pairs(rng))
        rows={}
        for k in range(6):
            old=old_phrase(k)
            bad=old_phrase((k+1)%6)
            assert old not in known_texts
            # Bellek her tohumda değişir, dil ve bağlam aynı. Anlamı bir kez say.
            pos=think(reader,model,[old],yes)
            neg=think(reader,model,[old],no)
            alt=think(reader,model,[old],walk)
            if seed==831:
                for case,history in [
                    ("tek", [old]),("çelişki", [old,bad]),("yanlış_tek",[bad]),
                    ("karşıt_söz",[old,DEST[(k+1)%6]+" gitmedim."]),
                    ("başka_kişi",[old,DEST[(k+1)%6]+" gittin."]),
                    ("eskimiş",[old,"Oraya gitmedim.","Oraya gitmedim."]),
                    ("sözlük_dışı",["Müzeye gittim."])]:
                    row=contexts.setdefault(case,dict(n=0,right=0,wrong=0,unknown=0))
                    r=think(reader,model,history,yes)
                    row["n"]+=1
                    row["unknown" if r["place"]==DEICTIC else "right" if r["place"]==k else "wrong"]+=1
                for mode,r in [("negation",neg),("verb_change",alt)]:
                    row=demo.setdefault(mode,dict(n=0,target_same=0,features_same=0,
                        command_correct=0))
                    row["n"]+=1
                    row["target_same"]+=int(r["place"]==pos["place"]==k)
                    row["features_same"]+=int(r["sensory"] is not None and
                                              np.array_equal(pos["sensory"],r["sensory"]))
                    row["command_correct"]+=int(pos["action"]==0 and pos["allow"] and
                        ((mode=="negation" and r["action"]==0 and r["negative"] and not r["allow"]) or
                         (mode=="verb_change" and r["action"]==1 and r["allow"])))
                if k==0:
                    example=dict(history=old,question=yes,answer=NAMES[pos["place"]],
                                 allow=pos["allow"],negative_allow=neg["allow"],
                                 cue=np.round(pos["sensory"],4).tolist())
            # Adaylar yalnızca daha önce üretilen tahmini puanlar.
            for hard in (False,True):
                for rep in range(6):
                    order=rng.permutation(6)
                    bank=np.array([cue(*synthetic(i,rng,hard)) for i in order])
                    target=int(np.argmax(order==k))
                    condition="zor" if hard else "olağan"
                    for suffix,estimate in [("",pos["sensory"]),
                            ("_kaydırılmış",model[(pos["place"]+1)%6]),
                            ("_ortalama",model.mean(axis=0))]:
                        add_score(senses,condition+suffix,estimate,bank,target)
                        add_score(rows,condition+suffix,estimate,bank,target)
        seeds.append(dict(seed=seed,scores=rows))
    empty=think(reader,model,[],yes)
    assert empty["place"]==DEICTIC and empty["sensory"] is None and not empty["allow"]
    return dict(contexts=contexts,no_context_unknown=True,contrasts=demo,example=example,
                pair_training_per_seed=96,sensory_parameters=model.size,sensory_bytes=model.nbytes,
                aggregate=senses,seeds=seeds)


def endpoint(matrix,start,steps):
    state=np.eye(len(matrix),dtype=int)[start]
    for _ in range(steps):
        state=state@matrix
    candidates=np.flatnonzero(state>0)
    return int(candidates[0]) if len(candidates)==1 else None


def paths(reader):
    # Yalnız ardışık iki sözden tek adımlık ilişki öğrenilir.
    out=Counter()
    for seed in range(900,920):
        order=np.random.default_rng(seed).permutation(6).tolist()
        edges=list(zip(order,order[1:]+order[:1]))
        pairs=[(old_phrase(x),old_phrase(y)) for x,y in edges]
        matrix=np.zeros((6,6),int)
        for first,second in pairs:
            matrix[reader.predict(first)[0],reader.predict(second)[0]]+=1
        for i in range(6):
            q=old_phrase(order[i])
            start=reader.predict(q)[0]
            expected=order[(i+2)%6]
            assert (order[i],expected) not in edges
            out["tests"]+=1
            out["one_step"]+=int(endpoint(matrix,start,1)==expected)
            out["two_step"]+=int(endpoint(matrix,start,2)==expected)
            missing=matrix.copy()
            missing[matrix[start].argmax()]=0
            out["no_second_hop_unknown"]+=int(endpoint(missing,start,2) is None)
    return dict(out)


def run():
    if not __debug__:
        raise RuntimeError("Python doğrulamaları açık olmalı")
    t5,reader=language()
    return dict(DK3_T05=t5,DK3_T08=evaluate_memory(reader),two_step=paths(reader))


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    args.output.write_text(json.dumps(run(),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
