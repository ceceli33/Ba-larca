"""T08–T10. Alarmı eylemle sına, yalnız kanıtı olan alanı yeniden yaz ve belleği geri oku."""
from veri import load,feedback,OUT
from hata import predict
from icerik import observe,selective,repair,_oy
import numpy as np
import json,csv

METHODS={
  'bekle':(0,0,'',''), 'tek8':(8,0,'ag',''), 'tek16':(16,0,'ag',''),
  'ag4_4':(4,4,'ag','ag'), 'ag4_8':(4,8,'ag','ag'),
  'ag8_8':(8,8,'ag','ag'), 'ort8_8':(8,8,'ort','ort'),
  'karma8_8':(8,8,'ag','ort'), 'tek8_kati':(8,0,'kati',''),
  'tek16_kati':(16,0,'kati','')}
PRIMARY='ag8_8'
def count(x):return int(np.count_nonzero(x))
def trigger(m,s,z,kind):
    if kind=='ag':return predict(m,s,z)
    b=m['kollar'][str(z.shape[1])]
    if kind=='ort':return -z.mean(1)>b['ortalama_esik']
    if kind=='kati':
        from hata import features,risk
        return risk(b['ag']['net'],features(s,z))>.5
    raise KeyError(kind)
def act(m,s,z,mode,guard='exact'):
    w,h,p,q=METHODS[mode]
    none=np.zeros(len(s),bool)
    if w==0:return none,none,none,0
    first=trigger(m,s,z[:,:w],p)
    if not h:return first,first.copy(),none,w*len(s)
    # Koşullu ikinci sorgu, açılmayan gözlemler tahminde kullanılmaz.
    ix=np.flatnonzero(first)
    x=z[ix,:w]
    y=z[ix,w:w+h]
    reject=none.copy()
    if w==h and guard!='off':
        distance=np.sqrt(np.mean((x-y)**2,axis=1))
        reject[ix]=distance<=(.2 if guard=='near' else 0.)
    chosen=ix[~reject[ix]]
    commit=none.copy()
    if len(chosen):
        commit[chosen]=trigger(m,s[chosen],z[chosen,w:w+h],q)
    return first,commit,reject,w*len(s)+h*len(ix)

def bits(b,obs):
    left=obs[:,:8]
    ask=_oy(b,np.concatenate((left,left),1))[0].any(1)
    updated=b.copy()
    if ask.any():updated[ask]=repair(b[ask],obs[ask])
    return updated,ask

def store(a,b,updated,changed):
    # İki 8 baytlık içerik ve 1 bayt etki beklentisi. 0 = yönlü yarar bekleme.
    before=np.c_[np.packbits(a,axis=1),np.packbits(b,axis=1),np.ones(len(a),np.uint8)]
    bank=before.copy()
    bank[:,8:16]=np.packbits(updated,axis=1)
    bank[changed,16]=0
    journal=np.flatnonzero(np.any(before!=bank,axis=1))
    # Kayıt diskteki biçiminden geri okunur. Önceki değere dönme sınaması.
    reread=np.frombuffer(bank.tobytes(),np.uint8).reshape(-1,17)
    assert np.array_equal(reread[:,:8],before[:,:8])
    undo=reread.copy()
    undo[journal]=before[journal]
    assert np.array_equal(before,undo) and len(before)==len(bank)
    return before,bank,journal,np.unpackbits(reread[:,8:16],axis=1).astype(bool),reread[:,16].astype(bool)

def judge(d,bb,eff,initial,bitask,after,blocked,nact,future,read=True):
    good=d['useful']
    exact=(d['b']==d['truth']).all(1)
    newexact=(bb==d['truth']).all(1)
    ok0=good&exact
    ok1=(eff==good)&newexact
    fixed=~ok0&ok1
    lost=ok0&~ok1
    flagged=initial|bitask
    total=count(~ok0)-count(fixed)+count(lost)
    assert total==count(~ok1)
    assert not np.any(fixed&~flagged)
    err0=(future-1.)**2
    err1=(future-eff[:,None])**2
    info=dict(n=len(good),bad0=count(~ok0),sound=count(ok0),bad1=total,missed=count(~ok0&~ok1),
        fix=count(fixed),loss=count(lost),net=count(fixed)-count(lost),
        noticed=count(flagged&~ok0),false_alarm=count(flagged&ok0),
        effect_alarm=count(initial&~good),effect_fp=count(initial&good),
        effect_fixed=count(after&~good),effect_loss=count(after&good),
        content_fixed=count(~exact&newexact),content_loss=count(exact&~newexact),
        bit_request=count(bitask),rejected=count(blocked),actions=int(nact),
        bit_reads=8*(len(good)+count(bitask)) if read else 0,deleted=0,
        mse_before=round(float(err0.mean()),8),mse_after=round(float(err1.mean()),8))
    return info,(ok0,flagged,ok1)

def evaluate(m,d,z,obs,future,mode,guard='exact',save=False):
    before_action,zchange,block,nact=act(m,d['score'],z,mode,guard)
    if mode=='bekle': update,ask=d['b'],np.zeros(len(z),bool)
    else:update,ask=bits(d['b'],obs)
    old,new,journal,bb,eff=store(d['a'],d['b'],update,zchange)
    info,states=judge(d,bb,eff,before_action,ask,zchange,block,nact,future,mode!='bekle')
    info['rewritten']=len(journal)
    if save:
        (OUT/'ana_bellek.bin').write_bytes(new.tobytes())
        with open(OUT/'ana_kayit.csv','w',newline='',encoding='utf8') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['id','world','stream','A','before_B','after_B','target_B','effect_target','effect_after',
                        'effect_alarm','bit_alarm','correct_before','flagged','correct_after'])
            def hx(x):return x.tobytes().hex()
            for i in range(len(z)):
                w.writerow([i,int(d['world'][i]),int(d['idx'][i]),hx(old[i,:8]),hx(old[i,8:16]),hx(new[i,8:16]),
                            hx(np.packbits(d['truth'][i])),int(d['useful'][i]),int(eff[i]),int(before_action[i]),
                            int(ask[i]),*[int(x[i]) for x in states]])
    return info

def test_group(m,name,seed,bitseed,stress=False):
    d=load(name)
    z=feedback(d,seed,16)
    # İleriki 32 sonucun tahmininde hata. Karar işlevleri bunları alamaz.
    fut=feedback(d,seed+4500000,32)
    scenario,_=observe(d['truth'],bitseed,d['a'])
    obs=scenario['ayri_05']
    out=dict(seed=seed,bitseed=bitseed,measures={})
    for key in METHODS:
        info=evaluate(m,d,z,obs,fut,key,save=(name=='ana' and key==PRIMARY))
        out['measures'][key]=info
    # Kullanılmayan ikinci paketlere erişimin gerekmediğini kontrol et.
    entry,commit,reject,cost=act(m,d['score'],z,PRIMARY)
    masked=z.copy()
    masked[~entry,8:]=np.nan
    assert np.array_equal(act(m,d['score'],masked,PRIMARY)[1],commit)
    b,ask=bits(d['b'],obs)
    ref,ask0=selective(d['b'],obs)
    assert np.array_equal(b,ref) and np.array_equal(ask,ask0)
    maskedbits=obs.copy()
    maskedbits[~ask,8:]=~maskedbits[~ask,8:]
    assert np.array_equal(bits(d['b'],maskedbits)[0],b)
    assert count(~d['useful'])+count(d['useful'] & (d['truth']!=d['b']).any(1))==out['measures'][PRIMARY]['bad0']
    if stress:
        r=np.random.default_rng(seed+1900000)
        duplicate=np.tile(z[:,:8],(1,2))
        jitter=duplicate.copy()
        jitter[:,8:]+=r.normal(0,.06,jitter[:,8:].shape)
        # Bağımsız eylemler, fakat her iki ölçümde aynı yönde yanılgı.
        biased=z.copy()
        glitch=r.random(len(z))<.10
        biased[glitch]-=1.
        fake=feedback({**d,'useful':np.ones(len(z),bool)},seed,16)
        scenarios={
          'ayri':(z,'exact',obs),'kopya_korumasiz':(duplicate,'off',obs),
          'kopya':(duplicate,'exact',obs),'yakin':(jitter,'exact',obs),
          'yakin_korumali':(jitter,'near',obs),'ayri_korumali':(z,'near',obs),
          'ortak_eksi':(biased,'near',obs),'sahte_basari':(fake,'near',obs),
          'bit_sapma':(z,'exact',scenario['iki_yari_tek_bit_sapma'])}
        out['biased_n']=count(glitch)
        out['stress']={k:evaluate(m,d,x,u,fut,PRIMARY,guard=g) for k,(x,g,u) in scenarios.items()}
        assert out['stress']['ayri']==out['measures'][PRIMARY]
    return out
def pool(rows,keys=METHODS):
    results={}
    for k in keys:
        a=[r['measures'][k] for r in rows]
        summary={key:sum(s[key] for s in a) for key in a[0] if not key.startswith('mse_')}
        for key in ('mse_before','mse_after'):
            summary[key]=round(sum(s[key]*s['n'] for s in a)/summary['n'],7)
        for field,denom in [('fix','bad0'),('loss','sound'),('bad1','n')]:
            rates=[s[field]/s[denom] for s in a]
            summary[field+'_range']=[round(min(rates),7),round(max(rates),7)]
        summary['positive_groups']=sum(s['net']>0 for s in a)
        results[k]=summary
    return results
def run():
    if not __debug__:raise RuntimeError('Denetimler açık olmalı')
    m=json.loads((OUT/'hata_model.json').read_text())
    sets={key:test_group(m,key,110121+100*i,1114071+i,True) for i,key in enumerate(['ana','yeni','kor'])}
    more={f'test{i:02}':test_group(m,f'test{i:02}',120000+i,121000+i) for i in range(1,13)}
    out={'primary':PRIMARY,'group':sets,'validation':more,'pool':pool(more.values())}
    (OUT/'birlesik.json').write_text(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
    return out
if __name__=='__main__':run()
