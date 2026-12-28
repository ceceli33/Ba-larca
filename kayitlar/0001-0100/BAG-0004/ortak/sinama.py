"""Ayrı NumPy okuyucusundan ana ölçüleri yeniden say."""
from kontrol import *
import sys
sys.path.insert(0,str(HERE.parent))
from oku import Okuyucu
def run():
    data=fresh(source()[1]);reader=Okuyucu();out={}
    labels=data['old','y'];r=rotate(labels)
    a=np.empty(K,int)
    for d in range(10):a[labels==d]=np.flatnonzero(data['new','y']==d)
    for level in ('normal','hard'):
        items=[]
        for j in range(4):
            v,s=data['old',level,j];nv,ns=data['new',level,j]
            def ask(v,s):
                return [reader.ses_ve_goruntu(x,y) for x,y in zip(v,s)]
            def count(v,s):return sum(rec['tekil_anı']!=None for rec in ask(v,s))
            replies=ask(v,s)
            items.append(dict(right=sum(rec['tekil_anı']==i for i,rec in enumerate(replies)),
              joint=sum(rec['tekil_anı']==i and rec['saklanan_kavram']==VOC[labels[i]] for i,rec in enumerate(replies)),
              wrong=sum(rec['tekil_anı'] not in (None,i) for i,rec in enumerate(replies)),
              reject=sum(rec['tekil_anı']==None for rec in replies),
              new_accept=count(nv,ns),false_pair=count(v,s[r]),new_audio=count(v,ns[a]),new_visual=count(nv[a],s)))
        out[level]=total(items)
        goal=json.loads((HERE/'kontrol.json').read_text())['16'][level]['total']['weighted']
        for name,value in out[level].items():assert value==goal[name],(name,value,goal[name])
    out['metin']=reader.metin('üç')
    out['galeri_bayt']=reader.gal.nbytes;out['isaret_tamponu_bayt']=reader.codes.nbytes
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True)
    Path(p.parse_args().output).write_text(json.dumps(run(),ensure_ascii=False,indent=2)+'\n')
