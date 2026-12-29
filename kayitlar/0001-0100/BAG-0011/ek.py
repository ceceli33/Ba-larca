"""T10 ek doğrulama. İlk iki karşılaştırma kümesinden ayrı 12 ortam."""
from veri import OUT,load,feedback,build,OFF
from birlesik import bits,store,judge,trigger,evaluate,observe,count,pool
import numpy as np
import json
GROUPS={f'ek{i:02}':[23000+100*i] for i in range(1,13)}
OFF.update(GROUPS)

def decide(model,score,z,w):
    # İlk erişim herkese. Geri kalanlar yalnız alarm durumunda.
    first=trigger(model,score,z[:,:w],'ag')
    picked=np.flatnonzero(first)
    checked=z[picked]
    denied=np.zeros(len(score),bool)
    # Tekrar koşulunda, ilk paketin çok benzer kopyasını bağımsız sayma.
    dup=np.stack([np.sqrt(np.mean((checked[:,:w]-checked[:,i:i+w])**2,1))<=.2
                  for i in range(w,16,w)]).any(0)
    denied[picked]=dup
    commit=np.zeros(len(score),bool)
    valid=picked[~dup]
    if len(valid):commit[valid]=trigger(model,score[valid],z[valid],'kati')
    return first,commit,denied,len(z)*w+len(picked)*(16-w)
def scenario(m,d,z,obs,fut,way):
    if way=='ortalama':
        alarm=change=z.mean(1)<.5
        denied=np.zeros(len(z),bool)
        cost=z.size
    else:
        w=int(way)
        alarm,change,denied,cost=decide(m,d['score'],z,w)
        masked=z.copy()
        masked[~alarm,w:]=np.nan
        assert np.array_equal(decide(m,d['score'],masked,w)[1],change)
    b,ask=bits(d['b'],obs)
    _,_,journal,b,u=store(d['a'],d['b'],b,change)
    r,_=judge(d,b,u,alarm,ask,change,denied,cost,fut)
    r['rewritten']=len(journal)
    return r
def run(rebuild=False):
    m=json.loads((OUT/'hata_model.json').read_text())
    result={}
    for i,name in enumerate(GROUPS,1):
        d=build(name) if rebuild else load(name)
        z=feedback(d,321000+i,16)
        fut=feedback(d,4821000+i,32)
        obs=observe(d['truth'],322000+i,d['a'])[0]['ayri_05']
        r=result[name]={'measures':{}}
        for key in ['bekle','ag8_8','tek8_kati','tek16_kati']:
            r['measures'][key]=evaluate(m,d,z,obs,fut,key)
        for k in ['4','8','ortalama']:
            r['measures'][k]=scenario(m,d,z,obs,fut,k)
        q=np.random.default_rng(323000+i)
        jitter=z.copy()
        jitter[:,8:]=z[:,:8]+q.normal(0,.06,z[:,:8].shape)
        biased=z.copy()
        biased[q.random(len(z))<.10]-=1
        for key,x in [('yakin',jitter),('ortak',biased)]:
            r['measures'][key]=scenario(m,d,x,obs,fut,'8')
    total=pool(result.values(),keys=list(r['measures']))
    (OUT/'ek.json').write_text(json.dumps(dict(groups=result,pool=total),sort_keys=True,indent=2)+'\n')
    return total
if __name__=='__main__':
    import sys
    run('--rebuild' in sys.argv)
