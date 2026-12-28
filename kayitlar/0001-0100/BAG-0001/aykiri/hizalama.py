"""Exploratory follow-up. No retuning per test case. Only stored state is serialized for verification."""
from izler import np, N, trial, features, json, argparse, Path
import struct

def code(im,w):
    (a,v)=features((im,w))
    a=a[2]>0
    v=np.hstack((v[2]>0,abs(v[2])>=1))
    return np.packbits(np.hstack((a,v)),axis=1)

def offset(x,d,axis):
    if not d: return x
    q=np.roll(x,d,axis=axis)
    if axis==1:
        if d<0: q[:,d:]=0
        else: q[:,:d]=0
    else:
        if d<0: q[:,:,d:]=x[:,:,-1:]
        else: q[:,:,:d]=x[:,:,:1]
    return q

def similarity(z,mem):
    def unpack(p):
        return (np.unpackbits(p,axis=1).astype('f4')*2-1).reshape(N,2,128)
    z,m=unpack(z),unpack(mem)
    return np.stack([z[:,d,:]@m[:,d,:].T for d in (0,1)]).astype('i2')

def pairs(seed,dev,cuts=None):
    raws,gold=trial(seed)
    memory=code(*raws[0])
    if not dev:
        # Three short integers for two single-cue and one joint threshold. Scores are exact integers.
        head=struct.pack('<4sHHhhhH',b'DKS1',1,N,*cuts,32)
        buf=head+memory.tobytes()
        assert len(buf)==4112
        memory=np.frombuffer(buf,dtype='u1',offset=16).reshape(N,32)
        assert struct.unpack('<4sHHhhhH',buf[:16])[3:6]==tuple(cuts)
    for label,(im,w) in zip(('replay','new','shift','regenerated'),raws[1:]):
        if dev and label!='new': continue
        if label=='regenerated': continue
        cases=[(label,im,w)]
        if label=='replay':
            cases.append(('unmodeled',np.pad(im[:,:-1,:],((0,0),(1,0),(0,0)),mode='edge'),offset(w,16,1)))
        for name,img,wave in cases:
            base=similarity(code(img,wave),memory)
            best=base.copy()
            for j in (-1,1):
                pair=code(offset(img,j,2),offset(wave,32*j,1))
                best=np.maximum(best,similarity(pair,memory))
            yield name,base,best,gold
            if name=='replay':
                def swap(scores): return np.stack([scores[0],np.roll(scores[1],1,axis=0)])
                yield 'mismatch',swap(base),swap(best),gold

def stats():
    dev=range(53400,53416)
    test=range(53500,53532)
    thresholds={}
    pools=[[],[]]
    for seed in dev:
        for name,b,p,_ in pairs(seed,True):
            assert name=='new'
            for j,s in enumerate((b,p)):
                pools[j].append(np.stack([s[0].max(1),s[1].max(1),(s[0]+s[1]).max(1)]))
    for label,arr in zip(('base','shift3'),pools):
        a=np.concatenate(arr,axis=1)
        thresholds[label]=np.sort(a,axis=1)[:,-1-int(a.shape[1]*.05)].tolist()
    res={'base':{},'shift3':{}}
    for seed in test:
        for name,b,p,gold in pairs(seed,False,thresholds['shift3']):
            for lbl,(sa,si) in zip(('base','shift3'),(b,p)):
                ca,ci,cj=thresholds[lbl]
                agree=(sa.max(1)>ca)&(si.max(1)>ci)&(sa.argmax(1)==si.argmax(1))
                mean=(sa+si).max(1)>cj
                for mode,selected,choice in [('agree',agree,sa.argmax(1)),('mean',mean,(sa+si).argmax(1))]:
                    row=res[lbl].setdefault(mode,{}).setdefault(name,{})
                    row['n']=row.get('n',0)+N
                    row['accepted']=row.get('accepted',0)+int(selected.sum())
                    if name not in ('mismatch','new'):
                        row['hit']=row.get('hit',0)+int((selected&(choice==gold)).sum())
    return dict(conditions=dict(calibration=list(dev),test=list(test),thresholds=thresholds,bytes=4112),results=res)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--save',type=Path)
    args=ap.parse_args()
    doc=stats()
    if args.save: args.save.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
    print(doc['conditions']['thresholds'])
    for label,r in doc['results'].items():
        for m,rows in r.items():
            print(label,m,{k:round(100*v.get('hit',v['accepted'])/v['n'],2) for k,v in rows.items()})
