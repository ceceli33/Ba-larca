"""T10 ek karşı örneği. Kavram ve aynı kavramın tekil yazımını ayırma."""
from ortak.deney import np, json, load_digits, project, reload, predict, norm, encode, decode, P, sys
from pathlib import Path
def run(model_path):
    model,vocab=reload(model_path.read_bytes())
    x,y=load_digits(return_X_y=True)
    v=x[1250:];labels=y[1250:]
    gal=np.sort(np.concatenate([np.where(labels==i)[0][:50] for i in range(10)]))
    images=v[gal];gold=labels[gal]
    # Sorgu ile kayıt bağı aynı yazı örneğinde, gürültü yalnız sorguda.
    def code(raw):
        z=project(model,0,raw)
        word=predict(z,norm(model[-1]))
        tag=np.where(word<0,15,word)
        bits=lambda a:np.unpackbits(np.array(a,dtype='u1').reshape(-1,1),axis=1)[:,4:]
        signs=lambda a:(a>=0).astype('u1')
        idbits=bits(tag)
        return {'word':idbits,'embedding':np.unpackbits(np.frombuffer(encode(z,1),'u1')).reshape(-1,32),
          'word_plus_projection':np.c_[idbits,signs((raw-mu)@R[:,:28])],
          'projection':signs((raw-mu)@R)}
    def match(base,query):
        # 500 kapalı aday, eşit en kısa mesafede ret. Etiketler sıralamada kullanılmaz.
        a=base.astype('i2')*2-1;b=query.astype('i2')*2-1
        similarity=b@a.T
        chosen=similarity.argmax(1)
        ok=(similarity==similarity.max(1,keepdims=True)).sum(1)==1
        right=int(sum(ok&(chosen==np.arange(len(base)))))
        return [right,int(sum(ok))-right,int(sum(~ok))]
    mu=x[:1250].mean(0)
    data=[]
    for seed in range(501,509):
        r=np.random.default_rng(seed)
        R=r.normal(size=(64,32))
        base=code(images)
        assert all(len(np.packbits(a).tobytes())==len(a)*a.shape[1]//8 for a in base.values())
        row={}
        for scale in [1,3]:
            q=np.clip(images+r.normal(0,scale,size=images.shape),0,16)
            perm=r.permutation(len(q)); probe=code(q[perm])
            row[str(scale)]={k:match(a,probe[k][np.argsort(perm)]) for k,a in base.items()}
        data.append(row)
    return dict(n_per_round=len(gold),rounds=8,seeds=list(range(501,509)),order=['correct','wrong','reject'],
       totals={s:{k:np.sum([a[s][k] for a in data],axis=0).tolist() for k in base} for s in ['1','3']},rows=data)
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--model', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args.model), indent=2) + '\n', encoding='utf-8')
