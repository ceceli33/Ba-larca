"""Deneysel yazma izni. Ana .avb değişmez. Gözlenen ve hatırlanan ayrı kalır."""
from oran import *
def local(x,q):
    a=quant(x,4).astype(np.int32);z=quant(q,4).astype(np.int32)
    delta=(a-z)**2
    lum=delta[:,:16].reshape(-1,2,2,2,2).sum(axis=(2,4)).reshape(-1,4)
    vis=lum+delta[:,16:20]+delta[:,20:24]
    sound=delta[:,24:].reshape(-1,4,8).sum(axis=2)
    return np.column_stack([vis.max(1),sound.max(1)])
def old(seed):
    r,s,p,u,d=[np.random.default_rng(z) for z in np.random.SeedSequence(seed).spawn(5)]
    params=[draw(r) for _ in range(N)];order=r.permutation(N)
    mem=np.array([extract(*sensor(a,s)) for a in params])
    q=np.array([extract(*sensor(params[j],p)) for j in order])
    return mem,q,order,params,d
def go2(folder):
    calibration=[]
    for seed in range(711,715):
        mem,q,ix,_,_=old(seed)
        calibration.append(local(mem[ix],q))
    bound=np.quantile(np.vstack(calibration),.975,axis=0,method='higher')
    cuts=json.loads((folder/'oran_esik.json').read_text())['4']
    rows=[]
    for seed in range(1301,1309):
        mem,q,ix,params,r=old(seed)
        hard=np.array([extract(*sensor(params[j],r,True)) for j in ix])
        similar=[]
        for j in ix:
            x,y,t,w,c,rgb,e=params[j]; modified=e.copy();modified[-1]=draw(r)[-1][-1]
            similar.append(extract(*sensor((x+8,y,t,w,c,rgb,modified),r)))
        similar=np.array(similar)
        independent=np.array([extract(*sensor(draw(r),r)) for _ in range(N)])
        row={}
        for kind,test in [('same',q),('stress',hard),('new',independent),('both_different',similar),
                          ('audio_different',np.c_[q[:,:24],similar[:,24:]]),('image_different',np.c_[similar[:,:24],q[:,24:]]),
                          ('wrong_pair',np.c_[q[:,:24],np.roll(q[:,24:],1,axis=0)])]:
            v,sv=nearest(mem,test,'image',4);a,sa=nearest(mem,test,'audio',4)
            agree=(v==a)&(sv<cuts[0])&(sa<cuts[1])
            ok=agree&(local(mem[v],test)<=bound).all(axis=1)
            row[kind]=dict(agree=int(agree.sum()),permitted=int(ok.sum()),target=int((ok&(v==ix)).sum()) if kind in ['same','stress'] else 0)
        rows.append(row)
    total={k:{m:sum(z[k][m] for z in rows) for m in rows[0][k]} for k in rows[0]}
    out=dict(cuts=bound.tolist(),seeds=list(range(1301,1309)),rows=rows,n=1000,total=total)
    print(bound,total)
    (folder/'koruma.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':go2(Path(sys.argv[1]))
