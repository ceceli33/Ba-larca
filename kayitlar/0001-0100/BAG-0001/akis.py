"""Her olay anında işlenir. Yalnız betimleyiciler ve ölçüm sayıları tutulur."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[key]='1'
import numpy as np
from pathlib import Path
from bellek import Ring,extract,quant,dequant,encode,file_size
import json, time, tempfile, sys, resource, platform
N=125
Y,X=np.mgrid[:80,:100].astype('f')
def draw(r):
    x,y=r.uniform([19,17],[81,63])
    theta=r.uniform(0,np.pi)
    c=r.uniform(48,210,3)
    rgb=r.uniform(-120,120,3)
    rgb[r.integers(3)]=r.choice([-105,105])
    freq=r.integers(8,size=4)
    env=r.uniform(-.95,.95,(4,8))
    env[np.arange(4),freq]+=r.uniform(1.2,2.1,4)
    return (x,y,theta,r.uniform(4,13),c,rgb,env)
def sensor(p,r,stress=False):
    # Geometri ve sesin enerji profili aynı kalabilir. Taşıyıcı gürültü ve sensör her okumada yeni.
    x,y,theta,width,c,rgb,env=p
    x,y=np.array([x,y])+r.normal(0,4.2 if stress else .60,2)
    t=theta+r.normal(0,.12 if stress else .018)
    u=(X-x)*np.cos(t)+(Y-y)*np.sin(t)
    v=-(X-x)*np.sin(t)+(Y-y)*np.cos(t)
    patch=np.exp(-.5*((u/width)**2+(v/22)**2))
    light=c+r.normal(0,11 if stress else 1.8,3)+r.normal(0,15 if stress else 4)
    low=np.clip(light+patch[...,None]*rgb*r.uniform(.93,1.07),0,255).astype(np.int16)
    frame=low.repeat(4,0).repeat(4,1)
    frame+=r.integers(-10,11,frame.shape,dtype=np.int8)
    image=frame.clip(0,255).astype(np.uint8)
    spectral=(r.normal(size=(4,1000))+1j*r.normal(size=(4,1000)))*np.exp(env.repeat(125,axis=1))
    a=np.fft.irfft(np.pad(spectral,((0,0),(1,0))),n=2000).ravel()
    a=a/std(a)*r.uniform(2100,3600)
    shift=int(r.integers(-760 if stress else -90,761 if stress else 91))
    a=np.roll(a,shift)
    if shift>0:a[:shift]=0
    elif shift<0:a[shift:]=0
    wave=np.rint(a+r.normal(0,1450 if stress else 380,8000)).clip(-32768,32767).astype('<i2')
    return image,wave
def std(a):return max(np.std(a),1.e-6)
def build(seed,dev=False):
    r,stream,probe,unknown,hard=[np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(5)]
    params=[draw(r) for _ in range(N)]
    def read(events,rng,stress=False):
        out=[]; size=0; cpu=0; times=[]
        for p in events:
            v,a=sensor(p,rng,stress)
            size+=v.nbytes+a.nbytes
            st=time.process_time_ns();out.append(extract(v,a))
            elapsed=time.process_time_ns()-st;cpu+=elapsed; times.append(elapsed)
        assert size==50_000_000
        return np.array(out),cpu/1e6,float(np.quantile(times,.95)/1e6)
    base,ms,p95=read(params,stream)
    novel=read([draw(unknown) for _ in range(N)],unknown)[0]
    if dev:return base,novel
    order=r.permutation(N)
    same=read([params[i] for i in order],probe)[0]
    difficult=read([params[i] for i in order],hard,True)[0]
    return dict(x=base,q=same,new=novel,stress=difficult,order=order,ms=ms,p95=p95)
def select(x,m):
    if m=='image':return x[:,:24]
    if m=='audio':return x[:,24:]
    if m=='gray':return x[:,:16]
    if m=='color':return x[:,16:24]
    if m=='bands':return x[:,24:].reshape(-1,4,8).mean(axis=1)
    raise ValueError(m)
def scores(bank,q,m):
    a=select(bank,m); b=select(q,m)
    d=((b[:,None,:]-a[None,:,:])**2).mean(axis=2)
    k=d.argmin(axis=1);z=d.min(axis=1)
    return k,z,(d==z[:,None]).sum(axis=1)>1
def tests(b):
    return ['image','audio']+(['gray','color','bands'] if b==4 else [])
def conv(x,b):return dequant(quant(x,b),b)
BITS=(1,2,3,4,8,32)
def develop():
    dev=[build(s,True) for s in range(701,705)]
    # Bir kez kalibre edilir. Eşit en yakın iki adayda ret.
    return {str(b):{m:float(np.float32(np.quantile(np.concatenate([scores(conv(x,b),conv(n,b),m)[1] for x,n in dev]),.025,method='lower'))) for m in tests(b)} for b in BITS}
def count(bank,case,b,m,threshold):
    out={}
    order=case['order']
    for t in ['q','stress','new']:
        y=conv(case[t],b)
        k,z,tied=scores(bank,y,m); ok=(z<threshold)&~tied
        if t=='new':
            out['new_false']=int(ok.sum());continue
        hit=k==order
        out[t+'_hit']=int((ok&hit).sum())
        out[t+'_wrong']=int((ok&~hit).sum())
        out[t+'_reject']=int((~ok).sum())
        out[t+'_top1']=int(hit.sum())
        out[t+'_tie']=int(tied.sum())
        if t=='q':
            out['shuffled_pair_hit']=int((ok&(((k+1)%N)==order)).sum())
    return out
def run_one(seed,cuts,folder):
    dd=build(seed); label=str(seed)
    row={'seed':seed,'n':N,'bytes':50_000_000,'read_cpu_ms':dd['ms'],'frame_cpu_ms_p95':dd['p95'],'tests':{}}
    for b in BITS:
        ck=cuts[str(b)]
        ring=Ring(b,126 if b==4 else N,(ck['image'],ck['audio']))
        ti=time.process_time_ns()
        for j,vec in enumerate(dd['x']):ring.put(vec,j)
        data=ring.dump()
        if b==4:row['pack_ms']=(time.process_time_ns()-ti)/1e6
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'hafiza.avb'
            path.write_bytes(data)
            obj=Ring.load(path.read_bytes())
            assert path.stat().st_size==file_size(ring.cap,b) and obj.dump()==data
        st,flags,bank=obj.rows()
        assert np.array_equal(st,np.arange(N)) and (flags==3).all() and np.allclose(bank,conv(dd['x'],b))
        row['tests'][str(b)]={m:count(bank,dd,b,m,ck[m]) for m in tests(b)}
        if b==4:
            if seed==801:
                (folder/'ornek_4096.avb').write_bytes(data)
                stress_and_cap(obj,dd,folder)
            # Bağımsız, tek tek geri okuma kontrolü.
            ti=time.process_time_ns();tot=[]
            for i,mod in enumerate(['image','audio']):
                got=[obj.recall(xx,mod) for xx in select(dd['q'],mod)]
                n=sum(g is not None and g[0]==key and np.array_equal(g[1],select(bank,'audio' if i==0 else 'image')[key]) for g,key in zip(got,dd['order']))
                assert n==row['tests']['4'][mod]['q_hit']
                tot.append(n)
            row['direct_ms_250']=(time.process_time_ns()-ti)/1e6
    return row
def stress_and_cap(obj,d,folder):
    buf=obj.dump(); bad=0
    for k in range(len(buf)):
        t=bytearray(buf);t[k]^=1
        try:Ring.load(t)
        except ValueError: bad+=1
    assert bad==4096
    assert obj.recall(None,'image') is None and obj.recall(None,'audio') is None
    partial=Ring(4,126,obj.thresholds)
    partial.put(d['x'][0],0,1);partial.put(d['x'][1],1,2)
    assert partial.recall(d['x'][0,:24],'image') is None and partial.recall(d['x'][1,24:],'audio') is None
    # Aynı iki ipucu farklı satırlara aitse, iki eşik ve iki indeksin uyuşması gerekir.
    def on_both(v,a):
        iv=obj.recall(v,'image');ia=obj.recall(a,'audio')
        return iv is not None and ia is not None and iv[0]==ia[0]
    paired=sum(on_both(x[:24],x[24:]) for x in d['q'])
    mixed=sum(on_both(v[:24],a[24:]) for v,a in zip(d['q'],np.roll(d['q'],1,axis=0)))
    # Kayıt süresi deneyi: bir gün, her yarım saniyede bir hazır imza. 24 saat canlı sensör sınaması yok.
    codes=[encode(x,4) for x in d['x']];disk=Ring(4,126,obj.thresholds)
    for tick in range(172800):disk.raw_put(codes[tick%N],tick)
    times,_,_=Ring.load(disk.dump()).rows()
    assert np.array_equal(times,np.arange(172800-126,172800))
    # 125 olayın art arda sekizer kez tekrarı. Fark eşiği seçilmeden önce her yeni olayı işaretliyoruz.
    # Yazma kararı doğruluk etiketlerini görmez. Gözlemler kayıt ve tekrar çifti arasında dönüşümlüdür.
    replay=d['q'][np.argsort(d['order'])]
    xx=np.stack([d['x'],replay]*4,axis=1).reshape(-1,56)
    def gate(z):
        last=None; hit=extra=0
        for j,vt in enumerate(z):
            if last is not None and ((vt-last)**2).mean()<.015:continue
            last=vt
            if j%8==0:hit+=1
            else:extra+=1
        return dict(first_hit=hit,miss=125-hit,repeats_written=extra,writes=hit+extra)
    hard=d['stress'][np.argsort(d['order'])]
    hh=np.stack([d['x'],hard]*4,axis=1).reshape(-1,56)
    out=dict(bad_bytes_caught=bad,none_rejected=2,partial_rejected=2,paired=paired,mismatched=mixed,
        loop=dict(n=172800,bytes=len(disk.dump()),first_tick=int(times[0]),last_tick=int(times[-1]),evicted=172800-126),
        gate=dict(standard=gate(xx),hard=gate(hh),presented=1000,distinct=125,rule='mean square difference vs last write >= 0.015'))
    (folder/'kontrol.json').write_text(json.dumps(out,indent=2))
def summarize(rows):
    out={'n':sum(r['n'] for r in rows),'methods':{}}
    for b in BITS:
        item={}
        for m in tests(b):
            data=[q['tests'][str(b)][m] for q in rows]
            item[m]={k:sum(d[k] for d in data) for k in data[0]}
            item[m]['range_q']=[min(d['q_hit'] for d in data),max(d['q_hit'] for d in data)]
        item['file_bytes']=file_size(126 if b==4 else N,b)
        out['methods'][str(b)]=item
    out['timing_medians']={n:float(np.median([r[n] for r in rows])) for n in ('read_cpu_ms','frame_cpu_ms_p95','pack_ms','direct_ms_250')}
    for k in ['q','stress']:
        out['gate_'+k]=all(out['methods']['4'][m][k+'_hit']>=out['n']*.8 and out['methods']['4'][m]['new_false']<=out['n']*.05 for m in ('image','audio')) and out['methods']['4']['file_bytes']<=5000
    return out
def go(folder,mode):
    folder.mkdir(exist_ok=True,parents=True)
    file=folder/'esik.json'
    if mode=='test':
        cuts=develop();file.write_text(json.dumps(cuts,indent=2));seeds=range(801,809)
    elif mode=='tekrar':
        cuts=json.loads(file.read_text());seeds=range(901,909)
    else:raise ValueError('test/tekrar')
    rows=[]
    for seed in seeds:
        row=run_one(seed,cuts,folder);rows.append(row);print(seed,row['tests']['4']['image']['q_hit'],row['tests']['4']['audio']['q_hit'],flush=True)
    totals=summarize(rows)
    out=dict(summary=totals,rows=rows,python=platform.python_version(),numpy=np.__version__,machine=platform.machine(),os=platform.system(),process_maxrss_linux_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (folder/(mode+'.json')).write_text(json.dumps(out,indent=2,allow_nan=False))
    print(totals['methods']['4'],totals['timing_medians'])
if __name__=='__main__':go(Path(sys.argv[1]),sys.argv[2])
