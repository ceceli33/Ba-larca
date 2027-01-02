# 1 · Bağlarca vektörü ve olay belleği

[Özet](README.md) · [Karar motoru](MOTOR.md) · [Ölçümler](DENEY.md) · [Kaynaklar](ATIF.md)

## 1.1 · Bir vektör neyi temsil eder?

Depoda üç farklı numara kullanılıyor. **BAG-0012** bu araştırmanın arşiv kimliği, **Bağlarca 9** bellek tasarımı, **M28-C** ise karar deneyinin adıdır. Aynı 28 baytlık genişlik farklı deneylerde farklı fiziksel anlam taşır.

| Uygulama | Bir satırın içeriği | Okumadan beklenen |
|---|---|---|
| [Bağlarca 5](https://github.com/ceceli33/Ba-larca/tree/17f213f613d47b18064e3e083fe4aa4a006e4217/surumler/0.001/Baglarca_5) | Açıklamalardan eğitilen kavram satırı | Kavramlar ve duyu örnekleri arasında bağ |
| [Bağlarca 8](https://github.com/ceceli33/Ba-larca/tree/17f213f613d47b18064e3e083fe4aa4a006e4217/surumler/0.001/Baglarca_8) ve [9](bg9/model.py) | Ses, görüntü, metin, mekân veya duygu adı verilen sentetik bir kanal | Tek satırla diğer dört satırı bulma |
| [M28-C](avul/motor/ag.py) | Eşleşmiş 14 noktanın 2B konumu, hareketi ya da ipucu | Önceki sonuçların yeni harekete etkisini hesaplama |

Her bileşen ikiye tümleyenli işaretli 8 bit tamsayıdır. Bir satırın değer kümesi $V=\{-128,\ldots,127\}^{28}$, bir olayın biçimi $V^5$ olur. Dizinin satırları arka arkaya açılınca $x\in\mathbb{Z}^{140}$ elde edilir. **28 bayt bir satır, 140 bayt bir olay, 1.120 bayt sekiz ham olaydır.** Bu sayılara bellek yapıları, ağ parametreleri veya bir Python nesnesinin yönetim giderleri dahil değildir.

Bağlarca 9’un [sentetik üreteci](bg9/data.py) standart normal dağılımdan 28 sayı örnekler, vektörün Öklid normunu 120’ye getirir ve bileşenleri en yakın tam sayıya yuvarlar. Ses ve görüntü adları bu deneyde kanal etiketi olarak kullanılır. M28-C’de ise satır `[x₁,y₁,…,x₁₄,y₁₄]` sırasındadır. Birinci ve ikinci bileşen ilk noktayı birlikte tarif eder. Üç boyutlu bir görselleştirme, bu depolama boyutunu veya bileşenlerin anlamını değiştirmez.

![B kümesi birinci dünya ilk olayın tam baytları ve bölge 3 içinde kullanılan dört hücre](../../../gorseller/bag-0012/vektor.svg)

**Şekil 3.** Kutudaki iki tamsayı bir vektörün x ve y bileşenleridir. Noktalar 1’den, kodun bölge ve hücre indisleri 0’dan başlar. [Kayıt](kanit/avul.json) içinde `ornek.olay_1` alanına bakın.

| Veri | Satırların sırası | Biçim |
|---|---|---|
| Geçmişteki bir olay | Hareket $D$, üç ipucu $E_1,E_2,E_3$, sonuç $Z$ | `int8[5,28]` |
| Bugünkü çizim | Taslak $R$, önerilen konum $X$, üç ipucu $E_1,E_2,E_3$ | `int8[5,28]` |
| Sonradan verilen kanıt | $F_1,F_2,F_3$ | `int8[3,28]` |

Bu geçmiş olayın ilk noktasında $D=(6,8)$, $E_1=(7,9)$ ve $Z=(6,8)$. Hareket korunmuş. İkinci noktada $D=(-8,-6)$, $E_1=(9,5)$ ve $Z=(0,0)$. Hareket korunmamış. İkinci ve üçüncü ipucu türleri bu olayda etkin değil. M28-C geçmişinde bir sıfır hem gerçek bir koordinat bileşeni hem de yapı gereği boş bir giriş olabilir. Bağımsız arayıcıdaki sıfır maskesi bu veriye uygulanmaz.

## 1.2 · Hangi hücrelere yazılır?

Tek bir bölge 32 hücre içerir. Bölge sayısı $m$, bağımsız bellekte 132, M28-C’de 8’dir. Sabit 808112 tohumundan normal dağılımlı $A\in\mathbb{R}^{140\times(m+64)}$ matrisi üretilir. Aynı tohumla farklı boyutlu matrisler elde edilir. Geçmişi yazan [bağımsız kod](bg9/model.py) ile [AVUL kodu](avul/motor/bag.py) şu işlemleri paylaşır.

1. $a=A^\top x/270$ hesaplanır. İlk $m$ değer bölgeleri, sonraki 32 değer hücreleri, son 32 değer işaretleri belirlemede kullanılır.
2. Bölge yükü $L_u=\mathrm{tr}(G_u)/4$ olur. Bölgeler $a_u-3L_u$ büyükten küçüğe denenir. 31 yazıma ulaşmış bölge atlanır.
3. Hücre puanından kullanım sayısının dört katı çıkarılır. Yedi kullanım dolmuşsa veya seçilen hücreyle aynı kenar daha önce kullanılmışsa hücre elenir. Sırayla dört hücre seçilir. Son 32 bileşenin ilgili işaretleri $s\in\{-1,0,1\}^{32}$ vektörünü verir.
4. Önerilen güncellemede $G_u$ matrisinin büyükten küçüğe $(L_u+1)$’inci özdeğeri en az $10^{-5}$ olmalıdır. Uygun bölge kalmazsa yazma hata ile durur. Dolayısıyla $31m$ yalnızca yapısal üst sınırdır.

## 1.3 · Ortak yazma ve geri açma

Bölge indisini düşürelim. Başlangıçta sıfır olan üç diziye her olay için şu değerler eklenir.

$$
W\leftarrow W+s x^\top,\qquad b\leftarrow b+s,\qquad G\leftarrow G+s s^\top .
$$

$W$ boyutu 32 × 140 olan işaretli toplamlar, $b$ boyutu 32 olan yön toplamı, $G$ boyutu 32 × 32 olan simetrik ortak etkinlik matrisidir. Şekil 3’te bölge 3 içindeki 1, 9, 18 ve 19 indisli hücrelerin işaretleri sırasıyla +1, +1, −1, +1. İlk iki bayt (6,8) olduğundan 18 numaralı hücrenin ilk iki değerine (−6,−8) eklenir. 1 ve 18 arasındaki kenara −1 yazılır. Her yazım dört hücreyi ve altı ayrı hücre çiftini etkiler.

**Toplamdan geri dönüş hangi koşulda mümkün?** Bir bölgedeki $n$ yazım için işaretleri sütunlara, olayları satırlara yerleştirelim. $S=[s_1,\ldots,s_n]$ boyutu 32 × $n$, $U$ boyutu $n$ × 140 olan matris olsun. O zaman $W=SU$, $G=SS^\top$ ve $b=S\mathbf 1$ olur. $S$ tam sütun dereceliyse ve doğru sütunlar biliniyorsa Moore–Penrose sözde tersi şu özdeşliği verir.

$$
S^\top G^+ S=I_n,\qquad S^\top G^+ W=U .
$$

İnce tekil değer ayrışımında $S=Q\Sigma V^\top$ yazılırsa $G^+=Q\Sigma^{-2}Q^\top$ olur. İlk çarpımda tekil değerler birbirini götürür. Bu sonuç doğru işaret örüntülerinin bulunmasına bağlıdır. Tek başına bütün girdilerde sahte bir dörtlü çıkmayacağını ya da bozuk bir kayıtla baş edilebileceğini kanıtlamaz.

**Kodda sütunlar nasıl bulunuyor?** Her bölgede sıfır olmayan kenarlarla bağlı, işaretleri tutarlı dörtlüler aranır. Adayın $GG^+s\approx s$ ve $s^\top G^+s\approx1$ koşullarını $10^{-6}$ toleransla sağlaması beklenir. $G$ tek başına $s$ ile $-s$ arasında ayrım yapamaz. Bu yüzden $W$ yanına $100b$ sütunu eklenir. Çözülen son koordinatın mutlak değeri 100’e en fazla 5 uzaklıktaysa yön bu koordinatın işaretinden bulunur.

M28-C’de $B=G^+$ alınır. $T=[W\mid100b]$ için $Y=BT$ hesabından sonra $Y\leftarrow Y+B(T-GY)$ iki kez uygulanır. Altı kenardaki aynı yazım numarası doğrulanır. İz sayısı, sırası, tamsayıya yakınlığı ve aralığı sınanır. Uyuşmazlıkta okuma durur. [Bölge bölge okuyucu](avul/motor/hafiza.py) aynı işlemi dolu bölgelerde sırayla yapar. [Toplu sınav](avul/bellek.py) yazıp diskten geri açtığı her geçmişi girdiyle birebir karşılaştırır.

## 1.4 · İki farklı okuma yolu

**Bağlarca 9.** [Korumalı sürüm](bg9/koruma.py) yazılan bölgede tam düzeltmeyi açar. `sleep()` sırasında bazı zayıf yan bağlantılar elenebilir. Düzeltilmiş değerler tam çözümden hücre başına 0,05’ten fazla uzaklaşırsa ilgili bölgedeki budama geri alınır. Yukarıdaki özdeşlik tam sözde ters için geçerlidir. Budama yaklaşık bir işlemdir.

Bir sorguda kanal numarası ve 28 bileşenli $q$ verilir. Aday $j$ için görünür kanaldaki değerler $\hat x_{jc}$ olsun. Hata

$$
d_j=\sum_{k:q_k\ne0}(q_k-\hat x_{jck})^2
$$

olarak hesaplanır. İkinci bir mekân ipucu kullanıldığında iki kanalın hataları toplanır. Adaylar 256’lık dilimlerde taranır. Her kanalda en az 12 görünür bileşen, en iyi hatanın toplam görünür sayının 42 katını aşmaması, ikinci adayla farkın 48’den büyük olması ve en büyük yuvarlama artığının 0,25’ten küçük olması gerekir. Bunlar `recall` için sabit kabul kurallarıdır. Ret halinde korumalı sürüm çıktı dizisini sıfırlar. Olası gerçek sıfırların da maskelenmesi bir sınırlamadır.

**M28-C.** Tek ipucundan arama yerine `rows()` sekiz tam olayı yazıldığı sırayla açar. Kod, `depth` alanını burada kenarların yazım sırası için kullanır. Bağımsız sürümde aynı alan yan bağlantıların zayıflatılmasını izler. M28-C’nin geçmişi [nasıl özetlediği](MOTOR.md) ile dosya sırasının korunması ayrı işlemlerdir.

## 1.5 · Bayt hesabı

Her hücre en çok yedi kez kullanılır. İşaretle çarpılmış bir bileşenin mutlak değeri en fazla 128 olur. Dolayısıyla $|W_{ij}|\le896$. Bu toplam bellekte `int16` olarak tutulur, dosyada işaretli 11 bite kayıpsız sığar.

| Serileştirilmiş alan | Bağlarca 9 | AVUL içindeki uyarlama |
|---|---:|---:|
| Biçim imzası | 6 | 7 |
| $W$ · 32 × 140 × 11 bit / bölge | 813.120 | 49.280 |
| $b$ · 32 bayt / bölge | 4.224 | 256 |
| $G$ · köşegen dahil 528 bayt / bölge | 69.696 | 4.224 |
| `depth` · 496 bayt / bölge | 65.472 | 3.968 |
| `age` ve `mode` · 33 bayt / bölge | 4.356 | 264 |
| SHA-256 | 32 | 32 |
| **Sabit durum dosyası** | **956.906** | **58.031** |
| Aynı olayların ham boyutu | 560.000 (4.000 olay) | 1.120 (8 olay) |

Dosya boyutu yazılan olay sayısıyla küçülmez. Bağlarca 9’da iki kaynak dosyasıyla birlikte 968.669 bayt hesaplanır. M28-C’de 58.031 bayta 10.189 bayt motor kodu ve 6.410 bayt tek ağırlık dosyası eklenince **74.630 bayt** elde edilir. Bu toplama yeniden üretilen izdüşüm, Python, NumPy, geçici diziler ve işlem belleği girmez. Dolu kayıtlar olayların geri alınmasına izin verir. Gerçek kişisel veri kullanılırsa bellek dosyası da kaynak veri kadar korunmalıdır.

**Araştırma devam ediyor.**
