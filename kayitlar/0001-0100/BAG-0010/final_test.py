"""T10. Sabit modelleri yeni kayıtlar ve ters galeri üzerinde çalıştırır."""
from cift import *
def run(i,rev):
    lock=json.loads((ROOT/'kilit.json').read_text())
    for file,sha in lock.items():assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest()==sha,file
    blobs=score_files()
    limits=json.loads((ROOT/'ayar.json').read_text())
    pair=json.loads((ROOT/'cift.json').read_text())
    stats,rows=first(i,rev,blobs)
    out={'confidence':stats,'combined':{},'additional':{},'reliability':{}}
    gallery,q,ex=src.oku(i)
    out['check']=k.test(gallery,q,ex,i,rev,blobs[1])
    for kind,extras in [('ordinary',ex),('speed',speed_pair(i)),('clean',dict(copy=src.base(i)[1][:,:1]))]:
        row=rows[kind]
        out['combined'][kind]=evaluate(row,extras,blobs,limits)
        out['additional'][kind]=evaluate_pair(row,extras,blobs,pair)
        assert out['combined'][kind]['first']['total']==stats[kind]['learned']['total']
        if kind=='clean':
            assert out['additional'][kind]['copy']['guard']['total']==stats[kind]['learned']['total']
        idx,pr,yes,y=row[3:]
        order=np.digitize(pr,[.2,.4,.6,.8])
        reliability=[]
        for j in range(5):
            use=order==j
            reliability.append(dict(n=int(use.sum()),sum_pred=round(float(pr[use].sum()),7),
                                    right=int((use&(idx==y)).sum()),accepted=int((use&yes).sum()),
                                    false=int((use&yes&(y<0)).sum())))
        out['reliability'][kind]=reliability
        print(i,rev,kind,'once',stats[kind]['learned'],'repeat',out['combined'][kind].get('independent',{}).get('guard',{}).get('right'),flush=True)
    if i==5:
        past=json.loads((ROOT/'guven/sonuc.json').read_text())['5']['reverse' if rev else 'main']
        for name in stats:
            assert all(stats[name][key]==value for key,value in past[name].items())
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('group',type=int,choices=[5,6,7]);p.add_argument('--reverse',action='store_true')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    a.output.write_text(json.dumps(run(a.group,a.reverse),sort_keys=True,indent=2,allow_nan=False)+'\n')
