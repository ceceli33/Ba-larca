"""Dört şekli kanıt dosyasından üretir. Python standart kitaplığı yeterlidir."""
from pathlib import Path
import json
from html import escape
K = Path(__file__).resolve().parent
V = json.loads((K/'kanit/avul.json').read_text(encoding='utf-8'))
O = V['ornek']
INK, MUT, PAPER, LINE = '#142d41', '#4c6575', '#f7f9f9', '#cad8de'
GREEN, BLUE, ORANGE, WHITE = '#007764', '#2855ac', '#ac4d1e', '#ffffff'


class Figure:
    def __init__(self, h, label, title, desc):
        self.buf = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {h}" width="1080" height="{h}" role="img" aria-labelledby="t d">',
                    f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
                    '<g font-family="DejaVu Sans, Arial, sans-serif">']
        self.box(0, 0, 1080, h, PAPER, 16)
        self.text(38, 39, 'BAĞLARCA     /     BAG-0012     •     '+label, 16, GREEN, True)
        self.text(38, 85, title, 30, INK, True)

    def text(self,x,y,v,size=18,c=INK,b=False,a='start'):
        self.buf.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{700 if b else 400}" text-anchor="{a}">{escape(str(v))}</text>')

    def box(self,x,y,w,h,c=WHITE,r=9):
        self.buf.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')

    def line(self,x,y,u,v,c=LINE,w=2,dash='none'):
        self.buf.append(f'<line x1="{x}" x2="{u}" y1="{y}" y2="{v}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')

    def dot(self,x,y,r,c,s='none'):
        self.buf.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{s}" stroke-width="1.5"/>')

    def save(self,folder,name):
        (folder/(name+'.svg')).write_text('\n'.join(self.buf+['</g></svg>','']), encoding='utf-8')


def vektor(folder):
    f=Figure(640,'01     /     TEMSİL','Bir olayı oluşturan 140 sayı',
             'B kümesinin birinci dünyasından ilk olay. Her kutuda x ve y için iki işaretli bayt var. Dört etkin hücreye aynı olay işaretli olarak yazılıyor.')
    f.text(38,121,'B kümesi  ·  1. dünya  ·  ilk geçmiş olay  ·  her kutu bir (x, y) çifti',19,MUT)
    for j in range(14):
        f.text(138+67*j,165,j+1,16,MUT,True,'middle')
    for i,(row,label) in enumerate(zip(O['olay_1'],['D','E₁','E₂','E₃','Z'])):
        y=180+i*52
        f.text(42,y+30,label,22,INK,True)
        for j in range(14):
            x=107+67*j
            pair=row[j*2:j*2+2]
            c=(GREEN,BLUE,BLUE,BLUE,ORANGE)[i] if any(pair) else '#e6edef'
            f.box(x,y,62,46,c,5)
            f.text(x+31,y+29,','.join(map(str,pair)).replace('-', '−'),16,WHITE if any(pair) else MUT,False,'middle')
    f.text(38,469,'D  eski hareket      E₁–E₃  yön ipuçları      Z  o sırada korunan hareket',18,MUT)
    f.line(38,492,1042,492)
    f.text(38,530,f"Bölge {O['bolge']}    /    32 hücreden dördü etkin",21,INK,True)
    active=dict(zip(O['hucre'],O['isaret']))
    for i in range(32):
        x=38+31.5*i
        c=GREEN if active.get(i)==1 else ORANGE if i in active else '#dce5e8'
        f.box(x,551,28,33,c,4)
        if i in active:f.text(x+14,575,'+' if active[i]==1 else '−',21,WHITE,True,'middle')
        if i in active or i in (0,31):f.text(x+14,610,i,16,MUT,True,'middle')
    f.save(folder,'vektor')


def mimari(folder):
    f=Figure(675,'02     /     BELLEK VE KARAR','Aynı yazma işlemi, iki farklı okuma',
             'Korumalı Bağlarca 9 eksik satırları çağırır. AVUL dalı geçmişin tamamını açıp yeni hareketlerle birleştirir. Alt dallar ayrı uygulamalardır.')
    f.box(36,112,1008,84,INK)
    f.text(60,148,'5 × 28 işaretli bayt    →    dört hücre    →    W, b ve G güncellemesi',23,WHITE,True)
    f.text(60,177,'Her uygulama kendi bölgesini, hücrelerini ve işaretlerini ayrı seçer.',17,'#c9dbe3')
    for x in [281,797]:
        f.line(x,196,x,221,INK)
        f.text(x,226,'▼',14,INK,True,'middle')
    for x,c,title,rows in [(36,GREEN,'Bağlarca 9  /  İpucuyla arama',[
        ('132 bölge × 32 hücre','4.000 sentetik olay ayrı ayrı yazılır.'),
        ('Sorgu  ·  bir kanal ve 28 sayı','Sıfır olan bileşenler hesaba katılmaz.'),
        ('Adayları karşılaştır','En küçük hata ve ikinci adayla fark.'),
        ('Çıktı  ·  kabul veya ret','Kabulde dört gizli satır geri çağrılır.')]),
        (552,BLUE,'AVUL M28-C  /  Karar',[
        ('8 bölge × 32 hücre','Bir dünya için sekiz olay yazılır.'),
        ('Geçmiş  ·  8 × 5 × 28 sayı','Sırayla açılır, dokuz değere özetlenir.'),
        ('Ortak ağ  ·  506 parametre','Bugünkü hareket ve ipuçları işlenir.'),
        ('Çıktı  ·  14 eylem ve 14 konum','Ek kanıt gelirse aynı ağ yeniden okur.')])]:
        f.box(x,238,492,398,WHITE)
        f.box(x,238,492,58,c)
        f.text(x+20,275,title,21,WHITE,True)
        for i,(a,b) in enumerate(rows):
            y=331+82*i
            if i:f.line(x+18,y-28,x+474,y-28,LINE,1)
            f.text(x+20,y,a,20,c,True)
            f.text(x+20,y+29,b,18,MUT)
    f.text(38,661,'İki ayrı kayıt biçimi kullanılır. Soldaki arama sağdaki motorun bir ön aşaması değildir.',17,MUT)
    f.save(folder,'mimari')


def sahne(folder):
    f=Figure(675,'03     /     KARŞIT GEÇMİŞ','Bugünkü çizim aynı. Altı karar neden değişti?',
             'B kümesi, ilk dünya, C111. Solda 1 ve 13 korunuyor. Sağda yalnız geçmiş sonuçları tersine çevrilince 2, 6, 8 ve 9 korunuyor.')
    f.text(38,121,'B kümesi  ·  1. dünya  ·  C111  ·  yalnızca geçmişte hareketle eşleşen sonuçlar değişti.',18,MUT)
    for left,key,title in [(32,'ilk','İlk geçmiş'),(550,'karsit','Karşıt geçmiş')]:
        p=O[key]
        f.box(left,147,498,435)
        f.text(left+25,185,title,22,INK,True)
        def xy(a,b):return (round(left+236+a*6.25,3),round(342-b*6.25,3))
        data=[(xy(*base),xy(base[0]+delta[0],base[1]+delta[1]),a) for base,delta,a in zip(O['taslak'],p['hareket'],p['eylem'])]
        for i,((a,b),(x,y),act) in enumerate(data):
            f.line(a,b,*data[i-1][0],LINE,2,'4 4')
        for i,((a,b),(x,y),act) in enumerate(data):
            c=[MUT,GREEN,BLUE][act]
            if act:
                f.line(a,b,x,y,c,3)
                f.dot(a,b,5,WHITE,MUT)
        for i,((a,b),(x,y),act) in enumerate(data):
            c=[MUT,GREEN,BLUE][act]
            if act==2:f.box(x-13,y-13,26,26,c,4)
            else:f.dot(x,y,13 if act else 5,c)
            if act:f.text(x,y+5,i+1,14,WHITE,True,'middle')
        ids=[str(i+1) for i,v in enumerate(p['eylem']) if v==1]
        keep=', '.join(ids[:-1])+' ve '+ids[-1]
        f.text(left+24,548,'Korunan noktalar   '+keep,17,GREEN,True)
    f.dot(54,619,10,GREEN)
    f.text(74,625,'Koru',18,INK,True)
    f.box(200,609,20,20,BLUE,3)
    f.text(232,625,'Yeniden kur',18,INK,True)
    f.dot(441,619,5,MUT)
    f.text(457,625,'Sabit',18)
    f.dot(610,619,6,WHITE,MUT)
    f.text(630,625,'Taslak konumu',18)
    f.text(38,657,'Kesikli çizgi ilk taslaktır. Renkli uçlar ağın verdiği son konumlardır. Eksenler eş ölçektedir.',17,MUT)
    f.save(folder,'gecmis')


def olcek(folder):
    f=Figure(580,'04     /     ÖLÇEK SINAVI','Hareket ve ipuçları birlikte küçülünce',
             'Tam çizim sayıları. Yarım ölçekte üç eğitim de sıfır. Ortamın kuralını kullanan karşılaştırma her ölçekte 128.')
    f.text(38,122,'Aynı 128 dünya  ·  B kümesi  ·  her kutuda 14 eylemi ve konumu birlikte doğru çizim sayısı',18,MUT)
    for j,s in enumerate(['C111','C222','C333','Kural']):
        f.text(329+203*j,175,s,19,GREEN if j==3 else BLUE,True,'middle')
    f.text(40,175,'Ölçek',19,MUT,True)
    for i,(scale,row) in enumerate(V['olcek'].items()):
        y=197+i*72
        f.text(40,y+32,scale.replace('.',',')+' ×',22,INK,True)
        for j,s in enumerate(('C111','C222','C333','kural')):
            val=row[s]['cizim']
            x=240+j*203
            f.box(x,y,178,48,'#e1e9ed',5)
            if val:f.box(x,y,178*val/128,48,'#9fd9cc' if j==3 else '#afc9f4',5)
            f.text(x+89,y+32,val,22,INK if val else ORANGE,True,'middle')
    f.line(37,490,1043,490)
    f.text(38,525,'Kural sütunu, üretici mantığını bilen ayrı bir kontroldür. Ağ bu sonucu görmez.',18,MUT)
    f.text(38,554,'Bir noktanın hedefe uzaklığı 1 birimi aşarsa çizimin tamamı başarısız sayılır.',18,MUT)
    f.save(folder,'olcek')


if __name__ == '__main__':
    folder = Path('sekiller')
    folder.mkdir(exist_ok=False)
    for draw in (vektor, mimari, sahne, olcek):
        draw(folder)
    for doc in ('README.md','BELLEK.md','MOTOR.md','DENEY.md'):
        data=(K/doc).read_text(encoding='utf-8')
        # ZIP açıldığında da çevrimdışı görselleri aynı dizinden okuyabilmek için.
        (folder/doc).write_text(data.replace('../../../gorseller/bag-0012/','').replace('](bg9/','](../bg9/').replace('](avul/','](../avul/').replace('](kanit/','](../kanit/').replace('](tekrarla.py)','](../tekrarla.py)').replace('](sekiller.py)','](../sekiller.py)').replace('](ATIF.md)','](../ATIF.md)'),encoding='utf-8')
    print('Şekiller ve çevrimdışı metinler sekiller dizininde oluşturuldu.')
