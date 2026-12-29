"""BAG-0008 T02–03. Donmuş 0007 öğrencisinde düzey denetimi ve önden düzeltme."""
import os,sys,json,hashlib,argparse,importlib.util
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent/'onceki'
sys.path.insert(0,str(ROOT))
import dinle as d
from ek import mix
from dinle import np
DB=np.log(10)/10
CENTRES=np.array([90,290,550,875,1275,1800,2550,3500])
FREQ=2*(CENTRES-CENTRES.min())/np.ptp(CENTRES)-1
TAGS=['normal','gain','minus2','plus5','minus5','vary','tilt','fall','quarter','other']
def measure():
    spec=importlib.util.spec_from_file_location('waveform',ROOT/'kaynak'/'karar'/'hazirla.py')
    z=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(z)
    rng=np.random.default_rng(80205)
    # Yapay dalga. Tamsayıya dönüş veya kırpılma yok.
    x=rng.normal(size=4800)+np.sin(2*np.pi*440*np.arange(4800)/8000)
    rms=lambda x:x/np.sqrt(np.mean(x*x))
    def mixnoise(x):return z.corrupt(x,1,np.random.default_rng(80205))
    y=mixnoise(rms(x))
    a=10**(2/20)
    prior=z.trace(mixnoise(rms(a*x)))
    post=z.trace(a*y)
    base=z.trace(y)
    assert np.array_equal(prior,base)
    assert np.max(np.abs((post-base)/DB-2))<.001
    return {'before_max_db':float(abs(prior-base).max()/DB),
            'after_db_range':np.round([(post-base).min()/DB,(post-base).max()/DB],6).tolist()}
def total(x):
    return np.log(np.exp(x).sum((1,2)))/DB
def feat(x,tilted=False):
    # Düzey ve eğim çıkınca aynı kalacak sorgu ölçüleri.
    z=x/DB
    u=z.mean(2)
    centre=u-u.mean(1,keepdims=True)
    slope=(centre@(FREQ-FREQ.mean()))/np.sum((FREQ-FREQ.mean())**2)
    if tilted:centre=centre-slope[:,None]*(FREQ-FREQ.mean())
    return np.c_[centre,z.std(2),u-z.min(2),z.max(2)-u],slope
def sqnorm(x):return (x*x).sum(1)
def near(x,c):
    return (sqnorm(c)-2*x@c.T).argmin(1)
class Profile:
    def __init__(self,x,tilted=False):
        self.tilted=tilted
        f,s=feat(x,tilted)
        self.sd=f.std(0).clip(.01).astype('f4')
        f=f/self.sd
        # Geçmişte kök(n) kadar temsilci üret. Sınıf etiketi yok.
        rng=np.random.default_rng(80310)
        k=int(np.sqrt(len(f)))
        c=f[rng.choice(len(f),k,replace=False)]
        for i in range(30):
            a=near(f,c)
            if i and np.array_equal(a,prev):break
            prev=a
            c=np.array([f[a==j].mean(0) if np.any(a==j) else c[j] for j in range(k)])
        assert np.unique(a).size==k
        self.c=c.astype('f4')
        power=total(x)
        self.ref=np.array([[np.median(power[a==j]),np.median(s[a==j])] for j in range(k)],dtype='f4')
        self.nbytes=sum(w.nbytes for w in (self.c,self.sd,self.ref))
    def __call__(self,x):
        f,s=feat(x,self.tilted)
        j=near(f/self.sd,self.c)
        if self.tilted:
            x=x-(s-self.ref[j,1])[:,None,None]*FREQ[None,:,None]*DB
        return x+(self.ref[j,0]-total(x))[:,None,None]*DB
def transform(tag,n):
    gain={'gain':2,'minus2':-2,'plus5':5,'minus5':-5,'other':.8}.get(tag,0)
    if tag=='vary':gain=np.random.default_rng(80377).uniform(-6,6,(n,1,1))
    if tag in ('tilt','fall'):gain=(3 if tag=='tilt' else -3)*FREQ[None,:,None]
    coef={'quarter':.25,'other':-.15}.get(tag,0)
    def fn(x,ix):
        if tag=='normal':return x
        return mix(x,coef,gain[ix] if tag=='vary' else gain)
    return fn
def count(y,z,top):
    old=y>=0;yes=z>=0;first=(top==y)&old
    out={'first':int(first.sum()),'right':int(sum((z==y)&old)),
         'false':int(sum((~old)&yes)),'reject':int(sum(old&~yes)),
         'wrong':int(sum(old&yes&~first)),'good_rejected':int(sum(first&~yes)),
         'bad_rejected':int(sum(~first&old&~yes)),'total':int(sum(y==z))}
    assert out['first']==out['right']+out['good_rejected']
    assert out['wrong']+out['bad_rejected']+out['first']==old.sum()
    return out
def test(m,t,p,raw,q,lab,tag,fix):
    mem=d.unpack(raw)
    perturb=transform(tag,640)
    u=fix(perturb(d.reads(q),np.arange(640)))
    y=np.tile(lab,3)
    log=[];record=[]
    def ask(i):
        log.extend(i.tolist())
        record.append(fix(perturb(d.repeat(q,i),i)))
        return record[-1]
    first,take,final=d.decide(m,t,p,raw,u[:480],ask,120)
    assert log==take.tolist() and len(log)==len(set(log))<=120
    clean,none,_=d.decide(m,t,p,raw,u[480:],ask,0)
    assert len(none)==0
    idx,_=m.inspect(u,mem)
    last=idx[:480].copy()
    if len(take):
        # Yalnız seçilmiş gözlemleri bellekteki kopyadan oku.
        extra=record[0]
        last[take]=m.inspect(d.mean_power(u[take],extra),mem)[0]
    assert np.all((last==final)|(final<0))
    result={'before':count(y,first,idx[:480]),'after':count(y,final,last),
            'requests':len(take),'clean':count(lab,clean,idx[480:]),
            'by_kind':{k:count(y[i:i+160],final[i:i+160],last[i:i+160])
                       for k,i in zip(d.old.KINDS,(0,160,320))}}
    result['after'].update(fixed=int(sum((first!=y)&(final==y))),spoiled=int(sum((first==y)&(final!=y))))
    return result, final, last
def run():
    x=d.old.data()
    model=(d.D/'ogrenci.bin').read_bytes();action=(d.D/'eylem.bin').read_bytes()
    m,t=d.load_model(model);p=d.load_action(action)
    old=json.loads((d.D/'saglamlik.json').read_text())
    output={'source_hashes':[hashlib.sha256(a).hexdigest() for a in (model,action)],'wave':measure()}
    train=x[:2].reshape(-1,8,8)
    median=float(np.median(total(train)))
    level=Profile(train);tilt=Profile(train,True)
    methods={'raw':lambda x:x,'median':lambda x:x+(median-total(x))[:,None,None]*DB,
             'level':level,'slope':tilt}
    output['aligner_bytes']=level.nbytes
    output['past_power']=np.round(np.quantile(total(train),[.05,.5,.95]),4).tolist()
    for name,rev in [('main',False),('reverse',True)]:
        gal,q,lab=d.old.split(x,3,rev)
        raw=d.pack(m.store(gal).astype('u1'))
        y=np.tile(lab,3)
        out=output[name]={}
        for key,fix in methods.items():
            table=out[key]={}
            for tag in TAGS:
                row,end,idx=test(m,t[1],p,raw,q,lab,tag,fix)
                table[tag]=row
                if tag=='normal':base=end;top=idx
                fell=(base==y)&(y>=0)&(end!=y)
                row['old_lost_vs_normal']={'right_address_rejected':int(sum(fell&(idx==y))),
                     'wrong_address':int(sum(fell&(idx!=y))),'recovered':int(sum((base!=y)&(y>=0)&(end==y)))}
                if key=='raw' and tag in old[name]:
                    baseline=old[name][tag]
                    for a,b in [('0','before'),('120','after'),('clean','clean')]:
                        assert all(row[b][k]==baseline[a][k] for k in ('right','false'))
                        if a!='clean':assert all(row[b][k]==baseline[a][k] for k in ('wrong','reject','total'))
                    assert row['requests']==baseline['120']['requests']
                if key in ('median','level','slope') and tag in ('gain','minus2','plus5','minus5','vary'):
                    assert np.array_equal(base,end) and np.array_equal(top,idx)
                if key=='slope' and tag in ('tilt','fall'):
                    assert np.array_equal(base,end) and np.array_equal(top,idx)
        # Ek inceleme. İkinci ölçüm fiziksel olarak bir kez istenir.
        extent=float(feat(train)[1].std())
        output['scan_width']=round(extent,6)
        def scan(v):
            best=np.full(len(v),-np.inf);chosen=np.empty_like(v)
            for h in np.linspace(-extent,extent,11):
                a=level(v+h*FREQ[None,:,None]*DB)
                score=m.inspect(a,d.unpack(raw))[1][:,0]
                good=score>best
                chosen[good]=a[good]; best[good]=score[good]
            return chosen
        out['scan']={tag:test(m,t[1],p,raw,q,lab,tag,scan)[0] for tag in ['normal','tilt','fall']}
    return output
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    parser.parse_args().output.write_text(json.dumps(run(),indent=2,sort_keys=True)+'\n',encoding='utf8')
