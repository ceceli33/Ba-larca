"""İki grupta aynı modelle sonradan yapılan duyarlılık ve ölçek kontrolü."""
from kontrol import *
def check():
    tr,parts=source()
    net=unpack((HERE/'ortak16.b4').read_bytes())
    data=fresh(parts)
    first={(tag,*((k,) if type(k)==str else k)):v for tag,sub in parts['test'].items() for k,v in sub.items()}
    out={}
    for tag,block in [('first',first),('last',data)]:
        clean=block['old','clean'];gold=np.arange(K);y=block['old','y']
        rec=write(signals(net,clean),16)
        if tag=='last':assert rec==(HERE/'olay16.b4').read_bytes()
        c,g=read(rec,16);rot=rotate(y)
        idx=np.empty(K,int)
        for d in range(10):idx[y==d]=np.flatnonzero(block['new','y']==d)
        out[tag]={'words':{w:int((c==i).sum()) for i,w in enumerate(VOC)},'correct_write':int((c==y).sum())}
        for level in ['normal','hard']:
            rows=[]
            for r in range(4):
                v,a=chart(signals(net,block['old',level,r]),g,'soft',56)
                nv,na=chart(signals(net,block['new',level,r]),g,'soft',56)
                def choose(q,gap):
                    top=decide(-q,np.inf)
                    order=np.partition(q,-2,axis=1)
                    return np.where((order[:,-1]-order[:,-2])>=gap,top,-1)
                each={}
                for margin in (0.,.01,.025,.05,.1):
                    def pred(left,right):
                        return agree(choose(left,margin),choose(right,margin))
                    z=pred(v,a)
                    stats=dict(right=int((z==gold).sum()),joint=int(((z==gold)&(c==y)).sum()),
                      wrong=int(((z>=0)&(z!=gold)).sum()),reject=int((z<0).sum()),
                      new=int((pred(nv,na)>=0).sum()),new_audio=int((pred(v,na[idx])>=0).sum()),
                      new_visual=int((pred(nv[idx],a)>=0).sum()),swap=int((pred(v,a[rot])>=0).sum()))
                    each[str(margin)]=stats
                rows.append(each)
            out[tag][level]=total(rows)
        # Tek bitin sınıf değişimini temsil etmesi ve aynı değişikliğin gürültü olması aynı gözlem.
        rows=[]
        for nbit in range(g.shape[1]):
            x=g.copy();x[:,nbit]*=-1
            dv=hamming(x[:,:56],g[:,:56]);da=hamming(x[:,56:],g[:,56:])
            picked=agree(decide(dv,np.inf),decide(da,np.inf))
            rows.append({'same':int((picked==gold).sum()),'any':int((picked>=0).sum()),'n':K})
        out[tag]['one_bit']=total(rows)
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);q=p.parse_args()
    Path(q.output).write_text(json.dumps(check(),ensure_ascii=False,indent=2)+'\n')
