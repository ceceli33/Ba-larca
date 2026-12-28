"""T10 · Kapsam dışı sözlere hareket izni vermeme denemesi. Ana deney korunur."""
from anlam.deney import language,normalize,phrase,ALL,heldout,think,fit_senses,training_pairs,np,json,Path
import sys

def check():
    _,reader=language()
    model=fit_senses(reader,training_pairs(np.random.default_rng(324)))
    def guarded(q):
        # Test yanıtı yerine eğitim sözlüğü ve iki basit cümle kalıbı.
        if any(c in q for c in '?？') or '\n' in q:return False
        words=normalize(q)
        if not set(words)<=reader.lex or len(words) not in (2,3):return False
        if len(words)==3:
            if words[0] not in ('ben','sen','o'):return False
            words=words[1:]
        pairs=[normalize(phrase(r)) for r in ALL if not heldout(r,'birleşim')]
        return all(words[i] in {p[i] for p in pairs} for i in (0,1))
    invalid=['Müzeye gideceğim.','Nereye gideceğim?','Oraya gideceğim demedim.',
             'Asla oraya gideceğim demedim.','Oraya gideceğim?','Ya oraya gideceğim ya eve.',
             'Oraya gideceğim sözü yanlıştı.','Oraya gideceğim sanma.','Oraya gideceğim diye bir şey yok.',
             'Oraya gideceğim, değil mi?','Sahile gideceğim.','Oraya gideceğim mi?']
    valid=['Oraya gideceğim.','Ben oraya gideceğim.','Oraya yürüyeceğim.','İskeleye gideceğim.',
           'Yarın oraya gideceğim.','Gideceğim oraya.','Oraya kesin gideceğim.','İskeleye de gideceğim.']
    out={}
    for name,phrases in [('no_permission',invalid),('affirmative',valid)]:
        rows=[]
        for q in phrases:
            hist=['Parka gittim.'] if 'oraya' in q.lower() else []
            s=think(reader,model,hist,q)
            rows.append([q,s['allow'],bool(guarded(q) and s['allow'])])
        out[name]=dict(n=len(rows),original_allow=sum(r[1] for r in rows),
                       guarded_allow=sum(r[2] for r in rows),examples=rows)
    out['in_scope']={}
    for mode in (0,1,2):
        test=[phrase(r,mode) for r in ALL if heldout(r,'birleşim')]
        out['in_scope'][str(mode)]=dict(n=len(test),passes_form=sum(guarded(q) for q in test))
    return out
if __name__=='__main__':Path(sys.argv[1]).write_text(json.dumps(check(),ensure_ascii=False,indent=2)+'\n')
