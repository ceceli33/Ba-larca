"""T04 ve T05. Sıralamasız tek olay kararı. Ağlar BAG-0007'den yüklenir."""
import sys, os, argparse, json, hashlib
from pathlib import Path
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[name]='1'
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent/'onceki'
sys.path.insert(0,str(ROOT))
import dinle as d
import numpy as np
COSTS=(0,10,25,50,100,200)  # Binde bir doğru
MAIN=50
N=480
def sha(x):return hashlib.sha256(x).hexdigest()
def read_models():
    b=(d.D/'ogrenci.bin').read_bytes()
    a=(d.D/'eylem.bin').read_bytes()
    assert sha(b)==json.loads((d.D/'ek.json').read_text())['sha256']
    assert sha(a)==json.loads((d.D/'eylem.json').read_text())['7121']['sha256']
    m,t=d.load_model(b)
    return m,t[1],d.load_action(a)

class Sensor:
    """İlk ve ikinci kanalın tek tek okunması. Etiket yok."""
    def __init__(self,q,mode):
        self.q=q;self.mode=mode
        self.offset=2*np.log(10)/10 if mode=='plus2' else 0
        self.opened={}
        self.swap=int(mode=='swap')
    def first(self,j):
        return self.q[j%160,1+self.swap+2*(j//160)]+self.offset
    def request(self,arm,j,u):
        assert self.mode!='absent'
        log=self.opened.setdefault(arm,set())
        assert j not in log
        log.add(j)
        if self.mode=='copy':return u.copy()
        return self.q[j%160,2-self.swap+2*(j//160)]+self.offset

def reference(m,g):
    raw=d.pack(m.store(g).astype('u1'))
    assert len(raw)==1280
    return d.unpack(raw)

def forecast(net,mem,u):
    m,t,p=net
    idx,reward=d.primary(m,mem,u[None],p)
    recall,new,again=reward[0]
    return int(idx[0]) if recall>new else -1, float(again-max(recall,new)),float(1-abs(recall-new))

def answer(net,mem,u,v):
    m,t,p=net
    return int(d.final(m,mem,d.mean_power(u[None],v[None]),t)[0])

def calibrate(net,x):
    # Geçmişte tüm olası kararların sonucu görülebilir. Sınamada bu çağrı yok.
    rows=[]
    for rev in (False,True):
        gal,q,y=d.old.split(x,2,rev)
        mem=reference(net[0],gal)
        gate=Sensor(q,'regular')
        for j in range(N):
            u=gate.first(j)
            base,gain,uncertainty=forecast(net,mem,u)
            other=answer(net,mem,u,gate.request('past',j,u))
            target=int(y[j%160])
            rows.append((gain,uncertainty,int(other==target)-int(base==target)))
    past=np.array(rows)
    cuts={}
    for cost in COSTS:
        options=cuts[str(cost)]={}
        for col,k in enumerate(('gain','doubt')):
            best=None
            for i in range(201):
                t=i/200
                take=past[:,col]>t
                count=int(take.sum())
                diff=int(past[take,2].sum())
                score=1000*diff-cost*count
                if best is None or (score,-count,t)>best:
                    best=(score,-count,t)
                    options[k]={'cut':t,'requests':count,'delta':diff,'net':score/1000}
    cuts['window']={name:float(np.quantile(past[:,i],.9)) for i,name in enumerate(('gain','doubt'))}
    return cuts

class Clock:
    """Her on olayda tek hak. Sonraki olayları görmez."""
    def __init__(self,seed):
        self.used=set()
        self.random=np.random.default_rng(seed)
    def grant(self,step,gain,doubt,cuts):
        tick=step%10
        if tick==0:
            self.used.clear()
            self.due=int(self.random.integers(10))
        ask={'window_random':tick==self.due}
        for name,val in [('gain',gain),('doubt',doubt)]:
            take=name not in self.used and (val>cuts[name] or tick==9)
            ask['window_'+name]=take
            if take:self.used.add(name)
        return ask

def stream(net,gal,q,cuts,order,mode='regular',full=False):
    """Sorgu sırası dışarıdan akar. Bu fonksiyon doğru adres veya yeni etiketini almaz."""
    mem=reference(net[0],gal)
    clock=Clock(8145)
    access=np.random.default_rng(8105).random(N)<.5
    sensors=Sensor(q,mode)
    before=np.full(N,-2)
    decisions={}
    trigger=set()
    twins=[iter(np.random.default_rng(8310+i).permutation(N)) for i in range(32)] if full else []
    def open_one(arm,j,u,base):
        v=sensors.request(arm,j,u)
        if arm=='copy_guard' and np.array_equal(u,v):
            return base
        return answer(net,mem,u,v)
    for tick,j in enumerate(order):
        j=int(j)
        u=sensors.first(j)
        base,gain,doubt=forecast(net,mem,u)
        before[j]=base
        want=gain>MAIN/1000
        if want:trigger.add(j)
        flags={}
        for price in COSTS if full else ((10,MAIN) if mode=='swap' else (MAIN,)):
            hist=cuts[str(price)]
            flags['value_'+str(price)]=gain>price/1000
            flags['past_'+str(price)]=gain>hist['gain']['cut']
            flags['doubt_'+str(price)]=doubt>hist['doubt']['cut']
        if full:flags.update(clock.grant(tick,gain,doubt,cuts['window']))
        if mode=='copy':flags['copy_guard']=want
        available=mode!='absent' and (mode!='half' or access[j])
        for arm,flag in flags.items():
            if arm not in decisions:decisions[arm]={}
            if flag and available:decisions[arm][j]=open_one(arm,j,u,base)
        # Eşzamanlı kura akışı yalnız o anki talep bitini alır.
        for i,it in enumerate(twins):
            k=int(next(it))
            arm='twin_'+str(i)
            if arm not in decisions:decisions[arm]={}
            if want:
                other=sensors.first(k)
                decisions[arm][k]=open_one(arm,k,other,None)
    assert (before>=-1).all() and tick+1==N
    for arm,events in decisions.items():
        assert sensors.opened.get(arm,set())==set(events)
        if arm.startswith('twin'):assert len(events)==len(trigger)
        if arm.startswith('window'):assert len(events)==48
    return before,decisions,trigger

def counts(y,base,events,price,mode,by=False):
    pred=base.copy()
    mask=np.zeros(N,bool)
    for j,answer_ in events.items():pred[j]=answer_;mask[j]=True
    def block(a):
        old=(y[a]>=0)
        hit=(pred[a]==y[a])
        original=(base[a]==y[a])
        n=int(mask[a].sum())
        fixed=int((hit&~original).sum());spoiled=int((~hit&original).sum())
        z={'first_total':int(original.sum()),'total':int(hit.sum()),'right':int((old&hit).sum()),
           'wrong':int((old&~hit&(pred[a]>=0)).sum()),'reject':int((old&(pred[a]<0)).sum()),
           'false':int((~old&(pred[a]>=0)).sum()),'fixed':fixed,'spoiled':spoiled,
           'delta':fixed-spoiled,'requests':n,'fresh':0 if mode=='copy' else n,
           'cost':n*price/1000,'net':(1000*(fixed-spoiled)-n*price)/1000}
        assert z['total']==z['first_total']+z['delta']==z['right']+int((~old).sum())-z['false']
        return z
    out=block(slice(None))
    if by:
        out['kinds']={k:block(slice(160*i,160*i+160)) for i,k in enumerate(d.old.KINDS)}
        out['selected']=sorted(events)
    return out

def evaluate(net,x,rev,cuts):
    gal,q,lab=d.old.split(x,3,rev)
    out={}
    for mode in ('regular','copy','plus2','absent','half'):
        order=np.random.default_rng(8051).permutation(N)
        before,allarms,trigger=stream(net,gal,q,cuts,iter(order),mode,mode=='regular')
        y=np.tile(lab,3)
        section=out[mode]={'none':counts(y,before,{},MAIN,mode,True),'wanted':len(trigger)}
        for arm in ('value','past','doubt'):
            section[arm]=counts(y,before,allarms[arm+'_50'],MAIN,mode,True)
        if mode=='copy':
            section['guard']=counts(y,before,allarms['copy_guard'],MAIN,mode)
            assert section['guard']['delta']==0
        if mode=='absent':assert section['value']['requests']==0
        if mode!='regular':continue
        z=[counts(y,before,allarms['twin_'+str(i)],MAIN,mode) for i in range(32)]
        section['paired_random']={k:round(sum(v[k] for v in z)/32,8) for k in z[0]}
        section['random_deltas']=[v['delta'] for v in z]
        for a in ('gain','doubt','random'):
            section['window_'+a]=counts(y,before,allarms['window_'+a],MAIN,mode,True)
        section['sensitivity']={str(c):{a:counts(y,before,allarms[a+'_'+str(c)],c,mode)
                               for a in ('value','past','doubt')} for c in COSTS}
        for extra in (range(N),reversed(order)):
            b,different,tr=stream(net,gal,q,cuts,extra,mode,False)
            assert np.array_equal(before,b) and tr==trigger
            assert all(different[key]==allarms[key] for key in different)
        section['order_checks']=2
        source=json.loads((d.D/'dinle.json').read_text())['reverse' if rev else 'main']['first']
        assert all(v==section['none'][k] for k,v in source.items())
    # Ek kontrol. İkinci parazit çekilişini önce göster.
    b,arms,tr=stream(net,gal,q,cuts,iter(np.random.default_rng(8051).permutation(N)),'swap')
    out['posthoc_swap']={'none':counts(y,b,{},MAIN,'swap',True)}
    for price in (10,MAIN):
        key='value_'+str(price)
        out['posthoc_swap'][key]=counts(y,b,arms[key],price,'swap',True)
    return out

def run():
    net=read_models()
    x=d.old.data()
    cuts=calibrate(net,x[:3].copy())
    return {'cuts':cuts,'cost':MAIN/1000,'main':evaluate(net,x,False,cuts),'reverse':evaluate(net,x,True,cuts)}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=HERE/'sonuc.json')
    path=p.parse_args().output
    path.write_text(json.dumps(run(),sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
