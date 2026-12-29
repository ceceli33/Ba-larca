"""Ek T09. Öğrenilmiş eşleşme puanı yüksek de olsa orta bölgede onay istemenin etkisi."""
from ortak import *
def tune(blobs):
    thresholds=np.array([0,.001,.003,.01,.02,.03,.04,.05,.075,.10,.125,.15,.175,.20,.25,.30,.35,.40,.45,.50,.55,.60])
    _,params=g.restore(blobs[0])
    current=float(g.adjust(params[7],params[5:7]))
    ceilings=np.array([current,.65,.675,.7,.75,.8,.85,.9,.925,.95,.975,.99,.995,1.])
    levels=np.arange(-12,12.1,.25)
    low,hi=np.meshgrid(thresholds,ceilings);low=low.ravel();hi=hi.ravel()
    shape=len(low),len(levels)
    cost=np.zeros(shape,int);value=np.zeros(shape,int);bad=np.zeros(shape,int)
    feasible=np.ones(shape,bool)
    table=[]
    for rev in (False,True):
        _,rows=first(2,rev,blobs)
        for kind,extra in [('ordinary',src.oku(2)[2]),('speed',speed_pair(2))]:
            mem,order,u,idx,p,yes,y=rows[kind]
            a=extra['independent'][order].transpose(1,0,2,3).reshape(-1,4096)
            valid=k.valid(u,a,blobs[1])
            j,c,_=g.deploy(mem,a,blobs[0])
            allow=(idx==j)[:,None]&((g.softlogit(p)+g.softlogit(c))[:,None]>levels)
            req=(p[:,None]>low)&(p[:,None]<=hi)
            n=req.sum(0)[:,None]
            edit=(valid[:,None]&req).astype(int)
            # Aday sabit. İlk kabul veya ret yalnız bağımsız kanıtta değişir.
            diff=allow.astype(int)-yes[:,None].astype(int)
            gain=edit.T@(diff*(idx==y)[:,None])
            loss=edit.T@(diff*(y<0)[:,None])
            wrong=edit.T@(diff*((y>=0)&(idx!=y))[:,None])
            nf=int((yes&(y<0)).sum())+loss
            feasible&=(n<=96)&(nf<=12)
            cost+=n;value+=20*(gain-loss)-n;bad+=loss+wrong
            table.append((rev,kind,n,gain,loss,wrong))
    a,b=max(zip(*np.where(feasible)),key=lambda z:(value[z],-bad[z],-cost[z],low[z[0]],-hi[z[0]],levels[z[1]]))
    return dict(low=float(low[a]),high=float(hi[a]),accept=float(levels[b]),value=float(value[a,b])/20,
                calibration=[dict(reverse=r,case=s,asked=int(n[a,0]),delta_right=int(o[a,b]),delta_false=int(f[a,b]),
                                  delta_wrong=int(w[a,b])) for r,s,n,o,f,w in table])
def evaluate_pair(row,extras,blobs,limits):
    mem,order,u,idx,p,yes,y=row
    req=np.flatnonzero((p>limits['low'])&(p<=limits['high']))
    old=np.where(yes,idx,-1)
    def count(keep):
        selected=np.where(keep,idx,-1)
        z=g.base.counts(y,idx,keep,.5)
        z.update(g.h.m.compare(selected==y,old==y))
        z.update(add=int((keep&~yes).sum()),remove=int((yes&~keep).sum()),
                 net=round(z['delta']-.05*len(req),3))
        return z
    out={'asked':len(req),'reviewed_accept':int(yes[req].sum())}
    for key,extra in extras.items():
        v=extra[order[req%160],req//160].reshape(-1,4096)
        use=k.valid(u[req],v,blobs[1])
        # Karşılaştırma için onaylanmamış ikinci gözlemler de ayrı yolda puanlanır.
        accept=yes.copy()
        if len(req):
            j,c,_=g.deploy(mem,v,blobs[0])
            accept[req]=(idx[req]==j)&((g.softlogit(p[req])+g.softlogit(c))>limits['accept'])
        raw=count(accept)
        accept[req[~use]]=yes[req[~use]]
        out[key]=dict(guard=count(accept),raw=raw,passed=int(use.sum()))
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--output',type=Path,required=True)
    args=a.parse_args()
    z=tune(score_files());print(z)
    args.output.write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
