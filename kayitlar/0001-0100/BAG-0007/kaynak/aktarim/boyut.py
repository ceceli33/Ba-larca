"""Aktarım sonuçları görüldükten sonra. Aynı sorgu, farklı kayıt boyutları."""
from deney import np,HERE,unpack,NAMES,Path,json,argparse
def score(data,bits):
    s=unpack(data[:,0])
    s=s-s.mean(axis=2,keepdims=True)
    idx=np.random.default_rng(61234).permutation(80)
    m=s[idx,0]
    if bits==4:
        raw=data[idx,0,0].tobytes()
        g=unpack(np.frombuffer(raw,'u1').reshape(80,64))
    elif bits==1:
        raw=np.packbits(m>=0,axis=-1).tobytes()
        g=np.unpackbits(np.frombuffer(raw,'u1')).reshape(m.shape).astype(float)
    else:
        assert bits==2
        v=m/np.maximum(1e-9,m.std(axis=1,keepdims=True))
        sym=np.digitize(v,[-.8,0,.8]).astype('u1').reshape(-1,4)
        raw=((sym[:,0]<<6)|(sym[:,1]<<4)|(sym[:,2]<<2)|sym[:,3]).tobytes()
        g=((np.frombuffer(raw,'u1')[:,None]>>np.array([6,4,2,0]))&3).reshape(m.shape).astype(float)
    assert len(raw)==bits*16*80
    g-=g.mean(axis=1,keepdims=True)
    # Aynı sorgu ve kanal seçimi. Sadece galerinin duyarlılığı değişir.
    mask=np.zeros((160,13,16))
    np.put_along_axis(mask,np.argsort(-(s**2).sum(2),axis=2,kind='stable')[:,:,:6],1.,axis=2)
    q=s*mask[:,:,None,:]
    den=np.sqrt((q*q).sum((2,3))[:,:,None]*(mask@(g*g).sum(1).T))
    a=np.round(np.einsum('nctf,gtf->ncg',q,g)/np.maximum(den,1e-12),9)
    top=a.max(2)
    tied=(a==top[:,:,None]).sum(2)>1
    return np.where(tied,-1,idx[a.argmax(2)]),np.where(tied,-2.,top)
def run():
    dev=np.load(HERE.parent/'frekans/olcum.npz',allow_pickle=False)['packed'][0]
    exam=np.load(HERE/'ek.npz',allow_pickle=False)['packed']
    out={}
    for bits in (1,2,4):
        _,a=score(dev,bits)
        threshold=np.sort(a[80:],axis=0)[-5].max()
        pred,b=score(exam,bits)
        ok=pred[:80]==np.arange(80)[:,None];yes=b>threshold
        summary={'cut':float(threshold)}
        for j,key in enumerate(NAMES):
            acc=yes[:80,j]
            summary[key]=dict(first=int(ok[:,j].sum()),right=int(sum(ok[:,j]&acc)),
                wrong=int(sum(~ok[:,j]&acc)),reject=int(sum(~acc)),false=int(yes[80:,j].sum()))
        out[str(bits*16)]=summary
    assert out['64']==json.loads((HERE/'sonuc.json').read_text())['time_pick6']['value']
    return out
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--output',type=Path,default=HERE/'boyut.json')
    cli.parse_args().output.write_text(json.dumps(run(),sort_keys=True,indent=2)+'\n')
