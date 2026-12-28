"""T10. Tam eşleşme öğretmenini kaldırma, tekrar ve yeni ses denetimi."""
from ortak.deney import (P, grouped, norm,scaled,score,predict,project,reload,encode,
                          decode,WORDS,samples,NEW,np,json,sys)
from duyu import ses
from itertools import permutations
from pathlib import Path
import csv
ROOT=P.parent
PERM=np.array(list(permutations(range(3))))
def center(x,assignment):
    return norm(assignment.T@x)
def assign(x,sets,details=False):
    # Her eğitim sahnesinde üç görsel ve üç sözcük, her birinden bir tane var.
    # Bir sonraki eşleme puanlanırken o sahnenin eski katkısını çıkar.
    ids=np.where(sets[::3]>0)[1].reshape(-1,3)
    old=sets.copy()
    blocks=x.reshape(-1,3,x.shape[1])
    for _ in range(8):
        contributions=old.reshape(-1,3,10)
        indexes=ids[:,None,:].repeat(3,1)
        part=np.take_along_axis(contributions,indexes,axis=2)
        sources=(old.T@x)[ids]-part.transpose(0,2,1)@blocks
        sources/=np.maximum(np.linalg.norm(sources,axis=-1,keepdims=True),1e-10)
        matrix=blocks@sources.transpose(0,2,1)
        options=np.round(matrix[:,np.arange(3)[None,:],PERM].sum(axis=2),10)
        best=(options==options.max(1,keepdims=True)).astype(float)
        best/=best.sum(1,keepdims=True)
        frac=np.einsum('np,pij->nij',best,np.eye(3)[PERM])
        old=(frac@np.eye(10)[ids]).reshape(-1,10)
        assert np.allclose(old.sum(1),1) and not (old[sets==0]>0).any()
    return (center(x,old),old) if details else center(x,old)
def packet(scores):
    lo=scores.min(1,keepdims=True);hi=scores.max(1,keepdims=True)
    q=np.rint((scores-lo)*7/np.maximum(hi-lo,1e-10)).astype('u1')
    stream=np.packbits(((q[:,:,None]>>np.arange(2,-1,-1))&1).reshape(len(q),30),axis=1)
    assert stream.nbytes==4*len(scores)
    restored=(np.unpackbits(stream,axis=1)[:,:30].reshape(-1,10,3)@np.array([4,2,1]))
    assert (restored==q).all()
    return restored
def leakage(x,targets):
    uniq,groups,counts=np.unique(x,axis=0,return_inverse=True,return_counts=True)
    steps={}
    for n in (1,2,3,5,10):
        if min(counts)<n: break
        keep=[np.flatnonzero(groups==j)[:n] for j in range(len(uniq))]
        remain=(targets[keep]>0).all(axis=1).sum(axis=1)
        steps[n]=dict(single=int(sum(remain==1)),empty=int(sum(remain==0)),mean=float(remain.mean()))
    return dict(unique=len(uniq),exposures=[int(min(counts)),int(max(counts))],after=steps)
def subset():
    with open(ROOT/'veri/son.csv') as fp: rows=list(csv.reader(fp))
    old=set()
    for name in ('ek','fsdd'):
        with open(ROOT/'veri'/(name+'.csv')) as fp:old.update(r[1] for r in csv.reader(fp))
    assert len(old)==480 and len(rows)==80 and len(old|{r[1] for r in rows})==560
    assert {r[0] for r in rows}=={f'{i}_{s}_{j}.wav' for i in range(10) for s in NEW for j in range(11,15)}
    return np.array([r[2:] for r in rows],float),np.array([int(r[0][0]) for r in rows]),np.array([r[0].split('_')[1] for r in rows])
def run(model_path):
    data,targets,tests,vocab=grouped(3101)
    x,y,people=subset()
    yword=np.array([list(vocab).index(WORDS[i]) for i in y])
    tests['final']=(1,x,yword)
    training,_=samples()
    baselines=ses.apply(*training,x)
    model,terms=reload(model_path.read_bytes())
    assert terms==list(vocab)
    results={};out={}
    for i,d in enumerate(['image','audio']):
        tr=data[i];sets=targets['triple'][i]
        out[d]=leakage(tr,sets)
        mu=tr.mean(0);sd=np.maximum(tr.std(0),.05*tr.std(0).max())
        z=norm(scaled(tr,mu,sd))
        learnt,memberships=assign(z,sets,True)
        # Burada etiket yalnızca atama dondurulduktan sonra başarı ölçmek içindir.
        out[d]['inferred_train_correct_rows']=int((memberships==targets['single'][i]).all(axis=1).sum())
        ref={'centroid':center(z,sets),'assign':learnt,
             'shuffled':assign(z,targets['shuffled'][i])}
        # Tek bir aday kümesine sabitleme. Ses tekrarları birden çok bağlam taşımasın.
        if i==1:
            _,idx,inv=np.unique(tr,axis=0,return_index=True,return_inverse=True)
            ref['fixed_scene_centroid']=center(z,sets[idx][inv])
        for key,(which,q,labels) in tests.items():
            if which!=i:continue
            inp=norm(scaled(q,mu,sd))
            pred={}
            for name,w in ref.items():
                pred[name]=predict(inp,w)
                if name in ['assign','centroid']:
                    points=packet(inp@w.T)
                    pred[name+'_4B']=predict(points,np.eye(10))
            pred['mlp']=predict(decode(encode(project(model,i,q),4),4),norm(model[-1]))
            row={k:score(labels,p) for k,p in pred.items()}
            if key=='final':
                row.update({k:score(y,p) for k,p in baselines.items()})
                remap=np.array([list(WORDS).index(t) for t in vocab])
                recovered=np.where(pred['assign']<0,-1,remap[pred['assign']])
                row['joint_audit']={k:dict(same=int(sum(recovered==p)),same_error=int(sum((recovered==p)&(p!=y))),
                    candidate_only=int(sum((p==y)&(recovered!=y))),assignment_only=int(sum((p!=y)&(recovered==y)))) for k,p in baselines.items()}
                row['per_speaker']={s:dict({k:score(y[people==s],p[people==s]) for k,p in baselines.items()},
                    **{k:score(labels[people==s],p[people==s]) for k,p in pred.items()}) for s in NEW}
            else:
                first=json.loads((P/'sonuc.json').read_text())[0]['triple'][key]
                assert row['mlp']==first['4'] and row['centroid']==first['centroid']
            results[key]=row
    return dict(exposure=out,results=results)
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--model', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args.model), indent=2) + '\n', encoding='utf-8')
