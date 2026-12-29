"""Bağlarca 0007 • Geçici öğrenciyle veya açık ölçülerden öğrenerek yeniden dinleme."""
if __name__ == '__main__':
    from gecici import standalone
    standalone('dinle.py')
import os,sys,hashlib,json,argparse
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
ROOT=Path(__file__).resolve().parent
D=ROOT/'ortak'
sys.path.insert(0,str(D))
from ek import load_model,student_bytes
from eylem import primary,final,fit_actions
from deney import Net,old,reads,repeat,mean_power,select,np,digest,pack,unpack

def load_action(raw):
    sizes=[(10,),(10,),(10,12),(12,),(12,6),(6,)]
    assert len(raw)==920
    p=Net.__new__(Net);p.par=[];offset=0
    for shape in sizes:
        n=int(np.prod(shape))
        p.par.append(np.frombuffer(raw,dtype='<f4',count=n,offset=offset).reshape(shape))
        offset+=n*4
    assert offset==len(raw)
    return p

def decide(m,t,p,raw,u,ask,budget):
    """Her sorguda önce sadece ilk ölçüm. İkinci ölçüm işlevini seçili satırlarla çağır."""
    mem=unpack(raw)
    idx,g=primary(m,mem,u,p)
    initial=np.where(g[:,0]>g[:,1],idx,-1)
    delta=g[:,2]-g[:,:2].max(1)
    take=select(delta,min(budget,int(sum(delta>0))))
    decision=initial.copy()
    if len(take):
        new=ask(take)
        decision[take]=final(m,mem,mean_power(u[take],new),t)
    return initial,take,decision

def check(ref,x,m,t,p,rev,budget,show):
    gallery,q,lab=old.split(x,3,rev)
    raw=pack(m.store(gallery).astype('u1'))
    assert len(raw)==1280
    u=reads(q)[:480]
    requested=[]
    def request(ids):
        requested.extend(ids.tolist())
        return repeat(q,ids)
    first,take,after=decide(m,t,p,raw,u,request,budget)
    assert requested==take.tolist() and len(set(requested))==len(requested)<=budget
    # Etiketlere yalnız değerlendirme sırasında bakılır.
    y=np.tile(lab,3)
    def count(z):return dict(right=int(sum((z==y)&(y>=0))),false=int(sum((z>=0)&(y<0))),
           wrong=int(sum((z>=0)&(y>=0)&(z!=y))),reject=int(sum((z<0)&(y>=0))),total=int(sum(z==y)))
    if budget==120:
        assert sorted(requested)==ref['selected']
        for key,z in [('none',first),('learned',after)]:
            assert all(ref[key][k]==v for k,v in count(z).items())
    by={name:dict(correct_old=int(sum((a==b)&(b>=0))),false_new=int(sum((a>=0)&(b<0))),
            wrong_old=int(sum((a>=0)&(b>=0)&(a!=b))),reject_old=int(sum((a<0)&(b>=0))),
            total=int(sum(a==b)),requests=int(sum(take//160==i)))
        for i,(name,a,b) in enumerate(zip(old.KINDS,np.split(after,3),np.split(y,3)))}
    label=lambda k:'yeni' if k<0 else 'adres '+str(int(k)+1)
    if show:
        print('Ters roller' if rev else 'Ana arşiv','· 80 × 16 bayt')
        for tag,z in [('İlk karar',first),('Son karar',after)]:
            c=count(z)
            print(f"{tag} • {c['total']}/480 doğru • eski {c['right']}/240 • yanlış yeni {c['false']}/240 • yanlış adres {c['wrong']}")
        print('Ek ölçüm',len(requested),'• Değişen kararlar')
        for i in np.flatnonzero(first!=after):
            env=('uçlar','orta','beyaz')[i//160]
            print(f"  {int(i)+1:3}  {env:6}  {label(first[i]):10} → {label(after[i]):10}  gerçek {label(y[i])}")
    return {'first':count(first),'last':count(after),'kinds':by,'bytes':len(raw),
            'changed':int(sum(first!=after)),'requests':len(requested)}
def networks(train=False):
    m,t=load_model(student_bytes())
    x=old.data()
    if train or not (D/'eylem.bin').exists():
        net=fit_actions(x,m,t[1],7121)
        b=b''.join(w.tobytes() for w in net.par)
    else:b=(D/'eylem.bin').read_bytes()
    a=load_action(b)
    ref=json.loads((D/'eylem.json').read_text())['7121']
    assert digest(a.par)==ref['sha256']
    return m,t,a,b,x,ref

def run(budget,train=False,show=False):
    m,t,a,b,x,ref=networks(train)
    out={k:check(ref[k],x,m,t[1],a,rev,budget,show) for k,rev in [('main',False),('reverse',True)]}
    return out,b
if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--butce',default=120,type=int)
    cmd.add_argument('--output',type=Path)
    cmd.add_argument('--train-to',type=Path)
    args=cmd.parse_args()
    if not 0<=args.butce<=480:cmd.error('Bütçe 0–480 olmalı.')
    out,b=run(args.butce,bool(args.train_to),True)
    if args.train_to:args.train_to.write_bytes(b)
    if args.output:args.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
