"""Ek konuşmacılar. T02–04 ile aynı ses işleme, ayrı gürültü tohumu."""
import sys, argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'frekans'))
from hazirla import np,read,measure
def make(root,out):
    rng=np.random.default_rng(63819);seen={};names=[];packed=[];background=[]
    targets=np.stack([rng.permutation(np.repeat([0,1],80)) for _ in range(3)],axis=1)
    for t in range(8):
        for p,s in enumerate(('george','nicolas')):
            for d in range(10):
                name=f'{d}_{s}_{39+t}.wav'
                other=f"{(d+1)%10}_{('lucas','yweweler')[p]}_{15+t}.wav"
                x=read(root,name,seen);bg=read(root,other,seen)
                vals,_,_=measure(x,bg,rng,targets[len(names)])
                packed.append(vals);names.append(name);background.append(other)
    assert len(set(seen.values()))==320
    np.savez_compressed(out,packed=np.array(packed),files=np.array(names+background),
                        pcm=np.array([seen[f] for f in names+background]))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path);p.add_argument('--output',type=Path,default=HERE/'ek.npz')
    args=p.parse_args();make(args.root,args.output)
