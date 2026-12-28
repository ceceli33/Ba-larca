"""Bağlarca · DK2-T02 ve DK2-T03. Kapalı Türkçe hareket sözlüğü ve yer bağlamı."""
from argparse import ArgumentParser
from dataclasses import dataclass
import csv
from html.parser import HTMLParser
from io import StringIO
from itertools import product
import json
from pathlib import Path
import re
import unicodedata


FORMS = ("düz", "html", "markdown", "json", "csv", "tablo", "mesaj")
PLACES = ("?", "park", "okul", "iskele", "istasyon")
CASES = (("oraya", "oradan"), ("parka", "parktan"), ("okula", "okuldan"),
         ("iskeleye", "iskeleden"), ("istasyona", "istasyondan"))
PRONOUN = ("ben", "sen", "o")
VERBS = (
    (("gittim gittin gitti", "gitmedim gitmedin gitmedi"),
     ("gidiyorum gidiyorsun gidiyor", "gitmiyorum gitmiyorsun gitmiyor"),
     ("gideceğim gideceksin gidecek", "gitmeyeceğim gitmeyeceksin gitmeyecek")),
    (("geldim geldin geldi", "gelmedim gelmedin gelmedi"),
     ("geliyorum geliyorsun geliyor", "gelmiyorum gelmiyorsun gelmiyor"),
     ("geleceğim geleceksin gelecek", "gelmeyeceğim gelmeyeceksin gelmeyecek")))
LEX = {word:(a,p,t,n) for a,rows in enumerate(VERBS)
       for t,pair in enumerate(rows) for n,triple in enumerate(pair)
       for p,word in enumerate(triple.split())}
LOC = {word:(place,d) for place,pair in enumerate(CASES) for d,word in enumerate(pair)}


def require(valid):
    if not valid:
        raise ValueError("Bu örnek tanımlı biçimin dışında.")


def tr_lower(s):
    return unicodedata.normalize("NFC",s).translate(str.maketrans("İI","iı")).lower()


class Field(HTMLParser):
    """Bir alanlık dar HTML şeması. Kaynak indirmez veya betik çalıştırmaz."""
    def __init__(self, field):
        super().__init__()
        self.field, self.opened, self.found = field, False, []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script","style","template"):
            self.skip += 1
        if not self.skip and tag == self.field:
            require(not self.opened and not attrs)
            self.opened = True
            self.found.append("")

    def handle_endtag(self,tag):
        if tag in ("script","style","template"):
            require(self.skip > 0)
            self.skip -= 1
        elif not self.skip and tag == self.field:
            require(self.opened)
            self.opened = False

    def handle_data(self, data):
        if self.opened and not self.skip:
            self.found[-1] += data


def unwrap(kind, raw):
    if kind in ("html","tablo"):
        view = Field("p" if kind == "html" else "td")
        view.feed(raw)
        view.close()
        require(len(view.found)==1 and not view.opened and not view.skip)
        return view.found[0]
    if kind == "json":
        def unique(pairs):
            require(len(pairs)==len(dict(pairs)))
            return dict(pairs)
        obj = json.loads(raw, object_pairs_hook=unique)
        require(type(obj) is dict and type(obj.get("metin")) is str)
        return obj["metin"]
    if kind == "csv":
        rows = list(csv.reader(StringIO(raw),strict=True))
        require(len(rows)==2 and len(rows[0])==len(rows[1]) and rows[0].count("metin")==1)
        return rows[1][rows[0].index("metin")]
    if kind == "mesaj":
        mt = re.fullmatch(r"\[\d\d:\d\d\] (.+)",raw)
        require(mt is not None)
        return mt[1]
    if kind == "markdown":
        mt = re.fullmatch(r"> \*\*([^*]+)\*\*",raw)
        require(mt is not None)
        return mt[1]
    require(kind=="düz")
    return raw


def parse(text):
    words = re.sub(r"[.!…]+$","",tr_lower(text.strip())).split()
    require(len(words) in (2,3))
    verbs = [LEX[x] for x in words if x in LEX]
    locs = [LOC[x] for x in words if x in LOC]
    require(len(verbs)==len(locs)==1)
    action,person,tense,neg = verbs[0]
    require(len(words)==2 or PRONOUN[person] in words)
    place, direction = locs[0]
    return (place,direction,action,person,tense,neg)


@dataclass(frozen=True)
class Context:
    # Söz ve işaret aynı karedeyse birlikte değerlendirilebilir.
    prior: str = ""
    pointer: str = ""
    age: int = 0
    same_session: bool = True


def resolve(context):
    if not context.same_session or not 0 <= context.age <= 2:
        return 0,0
    evidence = []
    kind = 0
    if context.prior:
        m = re.fullmatch(r"(\w+) işaretlendi[.]?",tr_lower(context.prior.strip()))
        if not m:
            return 0,0
        evidence.append(m[1])
        kind |= 1
    if context.pointer:
        evidence.append(tr_lower(context.pointer))
        kind |= 2
    if len(set(evidence))!=1 or evidence[0] not in PLACES[1:]:
        return 0,0
    return PLACES.index(evidence[0]),kind


def pack(roles,origin,fmt):
    place,direction,action,person,tense,neg = roles
    n = (place | direction<<3 | action<<4 | person<<5 | tense<<7 |
         neg<<9 | origin<<10 | fmt<<12)
    return (n | (n.bit_count() % 2)<<15).to_bytes(2,"little")


def unpack(raw):
    require(len(raw)==2)
    n = int.from_bytes(raw,"little")
    r = n&7, (n>>3)&1, (n>>4)&1, (n>>5)&3, (n>>7)&3, (n>>9)&1
    provenance,fmt = (n>>10)&3, (n>>12)&7
    require(n.bit_count()%2==0 and r[0]<5 and r[3]<3 and r[4]<3 and
            fmt<len(FORMS) and (r[0]!=0 or provenance==0))
    return r,provenance,fmt


def encode(raw, kind="düz", context=Context()):
    try:
        roles = parse(unwrap(kind,raw))
    except (ValueError,csv.Error):
        return None
    origin = 0
    if not roles[0]:
        target,origin = resolve(context)
        roles = (target,*roles[1:])
    return pack(roles,origin,FORMS.index(kind))


def render(phrase,decoy):
    return (phrase, f"<article><p>{phrase}</p></article><script>{decoy}</script>",
            f"> **{phrase}**",
            json.dumps({"metin":phrase,"örnek":decoy}),
            'metin,örnek\r\n"'+phrase+'","'+decoy+'"\r\n',
            f"<table><tr><th>Metin</th></tr><tr><td>{phrase}</td></tr></table>",
            f"[08:20] {phrase}")


def t02():
    words,base,role_set,losses = 0,0,set(),{}
    tags = set()
    for pl,d,a,p,t,n in product(range(5),range(2),range(2),range(3),range(3),range(2)):
        goal = (pl,d,a,p,t,n)
        role_set.add(goal)
        q = CASES[pl][d]+" "+VERBS[a][t][n].split()[p]+"."
        opposite = CASES[pl][d]+" "+VERBS[a][t][1-n].split()[p]+"."
        for i,(kind,raw) in enumerate(zip(FORMS,render(q,opposite))):
            restored = unpack(encode(raw,kind))
            assert restored==(goal,0,i)
            words += 1
            plain = encode(raw)
            base += (plain is not None and unpack(plain)[0]==goal)
            for via in range(4 if pl else 1):
                b=pack(goal,via,i)
                assert unpack(b)==(goal,via,i)
                tags.add(b)
    assert len(tags)==17*72*len(FORMS)
    # Olumluyu sürekli söyleyen bir sistem dengesiz bir örneklemde yükselebilir.
    # Her yer, yön, kişi, eylem ve zamanda iki karşıt durumu eşit ağırlıkla say.
    for i,name in enumerate(["yer","yön","eylem","kişi","zaman","olumsuzluk"]):
        losses[name] = len({r[:i]+r[i+1:] for r in role_set})
    minimal_pairs = {r for r in role_set if r[-1]==0}
    dropped_neg = sum(pack(x,0,0)==pack((*x[:-1],1),0,0) for x in minimal_pairs)
    flat = len(role_set)-losses["olumsuzluk"]
    # Kural üretim döngüsünden ayrı, elle hazırlanmış karşı örnekler.
    manual = {
        "BEN İSTASYONA GİDECEĞİM!":(4,0,0,0,2,0),
        "Sen gelmedin oradan.":(0,1,1,1,0,1),
        "Okula gidiyor o.":(2,0,0,2,1,0),
        "ORAYA GİTMEYECEĞİM…":(0,0,0,0,2,1),
        "Geliyorum iskeleden":(3,1,1,0,1,0),
        "Gelmeyeceksin parka.":(1,0,1,1,2,1),
        "Oradan\n  gidiyorsun":(0,1,0,1,1,0),
        "O istasyondan gitmedi.":(4,1,0,2,0,1),
        "Oraya ben gideceğim...":(0,0,0,0,2,0),
        "Okuldan geldim":(2,1,1,0,0,0),
        "İskeleye sen gideceksin.":(3,0,0,1,2,0),
        "Gitmiyorum oraya":(0,0,0,0,1,1),
        "Yarın oraya gideceğim.":(0,0,0,0,2,0),
        "Ben de okula gideceğim.":(2,0,0,0,2,0),
        "İstasyona doğru gidiyor.":(4,0,0,2,1,0),
        "Oraya gidecem.":(0,0,0,0,2,0)}
    hit = refused = 0
    missed = []
    for phrase,expected in manual.items():
        raw = encode(phrase)
        if raw is None:
            refused += 1
            missed.append(phrase)
        else:
            hit += unpack(raw)[0]==expected
    reject = [("düz",s) for s in ("Ben oraya gideceksin.", "Oraya gideceğim mi?",
              "Oraya gideceğim demedim.", "Okula veya parka gideceğim.",
              "Oraya gideceğim, hayır gitmeyeceğim.", "O, oraya gidecekmiş.",
              "Parktan okula gideceğim.", "Oraya gidersem...")]
    reject += [("html","<p>Oraya gideceğim.</p><p>Oraya gitmeyeceğim.</p>"),
               ("json",'{"metin":"Oraya gideceğim","metin":"Oraya gitmeyeceğim"}'),
               ("csv","metin,metin\nOraya gideceğim,Oraya gitmeyeceğim"),
               ("tablo","<td>Oraya gideceğim.</td><td>Oraya gitmeyeceğim.</td>")]
    denied=sum(encode(q,f) is None for f,q in reject)
    assert denied==len(reject)
    return dict(role_count=len(role_set),format_count=len(FORMS),matched=words,plain_only=base,
                coded_states=len(tags),role_min_bits=(len(role_set)-1).bit_length(),
                with_provenance_min_bits=(len(tags)-1).bit_length(),
                unique_after_drop=losses,negation_pairs=len(minimal_pairs),
                full_collisions=dropped_neg,no_polarity_collisions=flat,
                manual=dict(cases=len(manual),correct=hit,rejected=refused,missed=missed,
                            wrong=len(manual)-hit-refused),outside_scope=len(reject),rejected=denied)


def t03():
    groups = {}
    mirror = []
    copy_tests = {"same":0, "inverted":0, "read_text":0}
    def observe(label, phrase, ctx, expect, truth, fixed_guess, kind):
        result = unpack(encode(phrase, context=ctx))
        role,src,fmt=result
        assert role[1:]==truth[1:] and fmt==0 and src==kind
        row = groups.setdefault(label,dict(queries=0,right_place=0,unknown=0,wrong=0,
                                           forced_park_correct=0))
        row["queries"]+=1
        row["forced_park_correct"]+=int(fixed_guess==expect)
        if not role[0]:
            row["unknown"]+=1
        elif role[0]==expect:
            row["right_place"]+=1
        else:
            row["wrong"]+=1
    for d,a,p,t,n in product(range(2),range(2),range(3),range(3),range(2)):
        phrase = CASES[0][d]+" "+VERBS[a][t][n].split()[p]+"."
        unknown = (0,d,a,p,t,n)
        observe("bağlamsız",phrase,Context(),0,unknown,1,0)
        for previous_negative in (n,1-n):
            previous = CASES[0][d]+" "+VERBS[a][t][previous_negative].split()[p]+"."
            copied = unpack(encode(previous))[0]
            copy_tests["same" if previous_negative==n else "inverted"]+=int(copied==unknown)
            copy_tests["read_text"]+=int(unpack(encode(phrase))[0]==unknown)
        for pl in range(1,5):
            truth = (pl,d,a,p,t,n)
            x,y = PLACES[pl],PLACES[1+pl%4]
            prior = x[0].replace("i","İ").upper()+x[1:]+" işaretlendi."
            explicit = CASES[pl][d]+" "+VERBS[a][t][n].split()[p]+"."
            observe("açık_yer",explicit,Context(pointer=y),pl,truth,1,0)
            observe("önceki_söz",phrase,Context(prior=prior),pl,truth,1,1)
            observe("işaret",phrase,Context(pointer=x),pl,truth,1,2)
            observe("uyum",phrase,Context(prior,x),pl,truth,1,3)
            observe("çelişki",phrase,Context(prior,y),0,unknown,1,0)
            observe("eski",phrase,Context(pointer=x,age=3),0,unknown,1,0)
            observe("başka_oturum",phrase,Context(prior=prior,same_session=False),0,unknown,1,0)
            observe("iki_aday",phrase,Context(prior=f"{x} veya {y} işaretlendi."),0,unknown,1,0)
            observe("tek_yanlış_işaret",phrase,Context(pointer=y),pl,truth,1,2)
            direct = encode(explicit)
            implied = encode(phrase,context=Context(pointer=x))
            assert unpack(direct)[0]==unpack(implied)[0] and direct!=implied
            mirror.append(implied)
    def accepted(frame):
        try:
            unpack(frame)
            return True
        except ValueError:
            return False
    flip1 = flip2 = changed = 0
    for m in mirror:
        val=int.from_bytes(m,'little')
        for i in range(16):
            alt = val^(1<<i)
            flip1+=accepted(alt.to_bytes(2,'little'))
            for j in range(i):
                frame=(alt^(1<<j)).to_bytes(2,'little')
                if accepted(frame):
                    flip2+=1
                    changed+=unpack(frame)[0]!=unpack(m)[0]
    assert flip1==0
    samples=[]
    for phrase,context in [
        ("Oraya gideceğim.",Context()),
        ("Oraya gideceğim.",Context(prior="Park işaretlendi.")),
        ("Oraya gitmeyeceğim.",Context(prior="Park işaretlendi.")),
        ("Oraya gideceğim.",Context(prior="Park işaretlendi.",pointer="okul"))]:
        b=encode(phrase,context=context)
        samples.append(dict(text=phrase,context=context.__dict__,hex=b.hex(),decoded=unpack(b)))
    return dict(groups=groups,copy_previous=copy_tests,paired_roles=len(mirror),bit_flips=dict(
        single=len(mirror)*16,accepted_single=flip1,double=len(mirror)*120,
        accepted_double=flip2,changed_role=changed),samples=samples)


def run():
    if not __debug__:
        raise RuntimeError("Denetimler açık olmalıdır.")
    return dict(DK2_T02=t02(),DK2_T03=t03(),bytes_per_record=2)


if __name__=="__main__":
    ap = ArgumentParser()
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    args.output.write_text(json.dumps(run(),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
