"""T10 · Önceki sonuçları değiştirmeyen ek sınama."""
from deney import (np,csv,json,Path,HERE,source,load_digits,readings,read,write,thaw,
                   one,std,sense,agree,decide,hamming,rotate,total,hashlib,argparse,K,SIZES,VOC)
def fresh(splits):
    audio={};ident={}
    with open(HERE.parent/'veri/ek.csv',encoding='utf8') as f:
        for role,tag,name,h,level,rep,*feats in csv.reader(f):
            assert role=='verify'
            key=(name,level,int(rep))
            assert key not in audio and len(feats)==130
            audio[key]=np.array(feats,float)
            assert ident.setdefault(name,(tag,h))==(tag,h)
    with open(HERE.parent/'veri/fsdd4.csv',encoding='utf8') as f:old={row[3] for row in csv.reader(f)}
    assert len(old)==480 and len(ident)==160 and len(old|{h for t,h in ident.values()})==640
    assert len(audio)==1440
    for role,t,d,n in readings(True):assert ident[n][0]==t
    x,y=load_digits(return_X_y=True)
    used=set(map(tuple,x[:1450]))
    for tag in ['old','new']:used.update(map(tuple,splits['test'][tag]['clean'][0]))
    rng=np.random.default_rng(41700)
    indices=[rng.permutation([int(j) for j in np.where(y==d)[0] if j>=1450 and tuple(x[j]) not in used])[:16] for d in range(10)]
    assert all(len(v)==16 for v in indices)
    data={}
    for side,tag in enumerate(['old','new']):
        items=[]
        for d in range(10):
            names=[n for r,t,i,n in readings(True) if t==tag and i==d]
            items.extend(zip(indices[d][side*8:side*8+8],rng.permutation(names),[d]*8))
        rng.shuffle(items)
        im=np.array([x[i] for i,n,d in items]);gold=np.array([d for i,n,d in items])
        for a in im:
            assert tuple(a) not in used
            used.add(tuple(a))
        data[tag,'y']=gold
        def wav(level,rep):return np.array([audio[n,level,rep] for i,n,d in items])
        data[tag,'clean']=(im,wav('clean',0))
        for r in range(4):
            noise=rng.normal(size=im.shape)
            for level,scale in [('normal',1),('hard',3)]:
                data[tag,level,r]=(np.clip(im+noise*scale,0,16),wav(level,r))
    return data

def weighted(nets,tr,n):
    # İlk n eksende varyans farkını kısmen azalt. İşaret yönlerini sabitle.
    mat=[]
    for i,model in enumerate(nets):
        x=tr[i][0]
        z=one(std(x,model) if i else x-model[0])
        u,e,_=np.linalg.svd(z.T@z)
        col=np.arange(min(n,u.shape[1]))
        base=u[:,col]*np.sign(u[np.abs(u[:,col]).argmax(0),col])
        # n>d ise d×n dik satırlar.
        if n<=x.shape[1]:
            rot=np.linalg.qr(model[-1][:n,:n])[0]
        else:
            rot=np.linalg.qr(model[-1][:,:n].T)[0].T
        assert rot.shape==(len(col),n)
        w=base/np.maximum(e[col],.01*e[0])**.25 @ rot
        mat.append(w.astype('<f4'))
    return mat

def compact(nets,mat):
    h=b'B4R1'+b''.join(w.encode()+b'\0' for w in VOC)
    return h+b''.join(x.astype('<f4').tobytes() for p,W in zip(nets,mat) for x in [*p[:-1],W])

def unpack(buf,dim=56):
    fields=buf[4:].split(b'\0',10)
    assert buf[:4]==b'B4R1' and [x.decode() for x in fields[:-1]]==VOC
    vec=np.frombuffer(fields[-1],'<f4').astype(float);pos=0
    nets=[]
    for d in (64,130):
        p=[]
        for shape in ((d,),(d,),(d,64),(64,),(64,10),(10,),(d,dim)):
            end=pos+int(np.prod(shape));p.append(vec[pos:end].reshape(shape));pos=end
        nets.append(p)
    assert pos==len(vec)
    return nets

def signals(nets,pair):
    src=sense(nets,pair)
    return [(s[0],s[1],one((pair[0]-nets[0][0])@nets[0][-1]) if i==0 else one(s[2]))
            for i,s in enumerate(src)]

def chart(query,signs,kind,n):
    vals=[]
    for j,z in enumerate(query):
        sec=signs[:,j*n:(j+1)*n]
        if kind=='soft':
            vals.append(np.round(one(z[2][:,:n])@one(sec).T,10))
        else:
            vals.append(-hamming(np.where(z[2][:,:n]>=0,1,-1).astype('i2'),sec))
    return vals
def pick(scores,rule):
    if rule=='sum':return decide(-(scores[0]+scores[1]),np.inf)
    if rule=='strict':return agree(decide(-scores[0],7),decide(-scores[1],4))
    return agree(*[decide(-s,np.inf) for s in scores])

def run(args):
    tr,splits=source();data=fresh(splits)
    nets=thaw((HERE/'ag.b4').read_bytes())
    y=data['old','y'];newy=data['new','y'];rot=rotate(y);gold=np.arange(K)
    # Aynı rakamdan saklanmamış bir karşılık bul. Eşleme sadece denetim için.
    nt=np.empty(K,int)
    for d in range(10):nt[y==d]=np.flatnonzero(newy==d)
    assert np.all(y==newy[nt])
    out={}
    for B in SIZES:
        n=(B-2)*4
        raw=compact(nets,weighted(nets,tr,n))
        net=unpack(raw,n)
        assert compact(net,[p[-1] for p in net])==raw
        saved=write(signals(net,data['old','clean']),B)
        c,g=read(saved,B)
        c0,g0=read(write(sense(nets,data['old','clean']),B),B)
        assert (c==c0).all()
        if B==16:
            if args.model:Path(args.model).write_bytes(raw)
            if args.gallery:Path(args.gallery).write_bytes(saved)
        rules={'weighted':('soft','agree'),'weighted_sign':('sign','agree'),'soft_sum':('soft','sum'),
               'original_sign':('old','agree')}
        if B==16:rules['original_strict']=('old','strict')
        result={'gallery_bytes':len(saved),'model_bytes':len(raw),'model_sha256':hashlib.sha256(raw).hexdigest(),
                'gallery_sha256':hashlib.sha256(saved).hexdigest(),'correct_concept_write':int((c==y).sum())}
        for level in ('normal','hard'):
            rows=[]
            for r in range(4):
                groups={}
                for tag in ('old','new'):
                    a=data[tag,level,r];q=signals(net,a)
                    groups[tag]={'soft':chart(q,g,'soft',n),'sign':chart(q,g,'sign',n),
                                 'old':chart(sense(nets,a),g0,'sign',n)}
                    if tag=='old':concept=read(write(q,B),B)[0]
                item={}
                for name,(kind,rule) in rules.items():
                    v,a=groups['old'][kind];nv,na=groups['new'][kind]
                    z=pick((v,a),rule)
                    ok=z==gold
                    counter=np.random.default_rng(340+r).permutation(K)
                    shuffled=pick((v[:,counter],a[:,counter]),rule)
                    assert (z==np.where(shuffled>=0,counter[shuffled],-1)).all()
                    assert (pick((v[counter],a[counter]),rule)==z[counter]).all()
                    score=lambda *x:int((pick(x,rule)>=0).sum())
                    row=dict(right=int(ok.sum()),wrong=int(((z>=0)&~ok).sum()),reject=int((z<0).sum()),
                             joint=int((ok&(c[z]==y)).sum()),query_concept=int((concept==y).sum()),
                             joint_query=int((ok&(concept==y)).sum()),new_accept=score(nv,na),
                             false_pair=score(v,a[rot]),new_audio=score(v,na[nt]),new_visual=score(nv[nt],a),
                             visual_top=int((decide(-v,np.inf)==gold).sum()),audio_top=int((decide(-a,np.inf)==gold).sum()))
                    assert row['right']+row['wrong']+row['reject']==K
                    item[name]=row
                    if name=='weighted' and B==16:
                        # Gerçek eşe erişimi ölç. Karşı duyuya ait 80 geçici sorgunun sırası değişik.
                        for key,left,right in [('v_to_a',v,a),('a_to_v',a,v)]:
                            first=decide(-left,np.inf)
                            back=decide(-right[counter].T,np.inf)
                            for tag2,link in [('intact',gold),('swapped',rot)]:
                                idx=back[link[first]]
                                row[key+'_'+tag2]=int(((first>=0)&(idx>=0)&(counter[idx]==gold)).sum())
                item['by_event']={'joint':((pick(groups['old']['soft'],'agree')==gold)&(c==y)).astype(int).tolist(),
                                  'new_accept':(pick(groups['new']['soft'],'agree')>=0).astype(int).tolist(),
                                  'swap_accept':(pick((groups['old']['soft'][0],groups['old']['soft'][1][rot]),'agree')>=0).astype(int).tolist()}
                rows.append(item)
            counts=total([{k:v for k,v in row.items() if k!='by_event'} for row in rows])
            rates={}
            for key in rows[0]['by_event']:
                freq=np.sum([r['by_event'][key] for r in rows],axis=0)
                rates[key]=np.bincount(freq,minlength=5).tolist()
            result[level]={'total':counts,'runs':rows,'histograms':rates}
        out[str(B)]=result
    Path(args.output).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',required=True);p.add_argument('--model');p.add_argument('--gallery')
    run(p.parse_args())
