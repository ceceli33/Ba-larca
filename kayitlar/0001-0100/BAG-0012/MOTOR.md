# 2 · Sekiz olaydan tek karara

[Özet](README.md) · [Vektör ve bellek](BELLEK.md) · [Ölçümler](DENEY.md) · [AVUL motoru](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/kod/motor/ag.py)

## 2.1 · Geçmişte hangi ilişki aranıyor?

Her sentetik dünyada üç ipucu türü vardır. Bir tür için hareketle aynı yöndeki ipucu, başka bir tür için ters yöndeki ipucu geçmişte koruma ile ilişkilendirilebilir. Üç işaretin sekiz birleşimi bulunur. İlişki dünya içinde sabittir. [Üreteç](avul/sinav_veri.py) bu tercihleri bilir. Karar ağına yalnız hareketler, ipuçları ve eski sonuçlar ulaşır.

Her eski olayda yedi hareket örneğinin her biri iki kez görünür. Eşlerden birinde ipucu yaklaşık paralel, diğerinde karşıttır. Eski sonuç $Z$ tercih edilen konumda $D$, diğerinde sıfırdır. Bir olayda tek ipucu türü etkindir. Üç tür sekiz olayda 3, 3, 2 kez görülür. Hangi türün iki kez göründüğü değişebilir. Karşıt geçmişi oluşturmak için $Z'=D-Z$ alınır. Diğer satırlar ve sonuçların çokluğu korunur. Böylece aynı hareketin hangi ipucuyla birlikte korunduğu değiştirilir.

## 2.2 · Dokuz sayılık özet

Aşağıdaki hesapta eski $D,E,Z$ vektörleri 10’a bölünmüştür. Olay indisi $t$, nokta indisi $i$, ipucu türü $c$ olsun. [ilk_ozellik](avul/motor/ag.py) iki iç çarpım hesaplar.

$$
g_{tic}=\langle E_{tic},D_{ti}\rangle,\qquad z_{tic}=\langle E_{tic},Z_{ti}\rangle .
$$

Her tür için etkin olmayan sıfırlar dahil 8 × 14 terim üzerinden ortalama alınır. Üç türün her birinden üç sayı gelir.

$$
T_c=3\left(\overline{g_c},\overline{z_c},\overline{|g_c|}\right),\qquad
B=\tanh\big(\tanh(TH+h)M+m\big).
$$

$T$ boyutu 3 × 3, $B$ boyutu 3 × 8’dir. $H,h,M,m$ öğrenilir. İlk olayın ilk noktasındaki $(7,9)$ ve $(6,8)$, $(7\cdot6+9\cdot8)/100=1{,}14$ katkısını verir. Bu noktada sonuç korunmuş olduğu için ikinci iç çarpım da 1,14’tür. Karşıt geçmişte ikinci çarpım sıfıra iner.

Ortalamalar olay sırasını matematiksel olarak eler. Aynı olayı tekrar etmek ortalamadaki payını değiştirir. Bağlarca yüklenirken sıra doğrulanıyor olsa da bu motor yakın geçmişe otomatik olarak daha fazla ağırlık vermiyor.

## 2.3 · Bugünkü hareket ve yeni kanıt

Başlangıç konumu $R_i$ ve önerilen konum $X_i$ özgün birimlerle verilsin. $d_i=(X_i-R_i)/10$ ve $e_{ic}=\langle E_{ic}/10,d_i\rangle$ olsun. Güncel ipuçları bu satırda ham ölçektedir. Üç iç çarpım bağlamla birleştirilir. Sonradan $F$ gelirse ikinci bakışta aşağıdaki toplama yapılır.

$$
k_i=e_iB,\qquad k'_i=k_i+(f_iB)\odot\gamma,\qquad f_{ic}=\langle F_{ic}/10,d_i\rangle .
$$

Sekiz elemanlı $\gamma$ kodda `p['G']` adını taşır. Bu öğrenilen katsayılar bellek matrisindeki $G$’den ayrıdır. İkinci bakışta ilk iç durum korunur, eğitim ağırlıkları değişmez. Ek gözlemi ortam verir. Hangi anda yeniden bakılacağına dair öğrenilmiş bir talep politikası bu deneyde yoktur.

## 2.4 · Sınıf ve koordinat nasıl ayrılıyor?

Her nokta için hareket uzunluğunun karesi ve sekiz bağlam değeri birleştirilir. Aynı ağırlıklar tüm noktalarda ve her iki bakışta kullanılır.

$$
v_i=\tanh\big([\|d_i\|^2,k_i]L+\ell\big)P+p .
$$

İlk üç değer sınıf puanıdır. En büyük puanın indisi 0 ise sabit, 1 ise koru, 2 ise yeniden kur seçilir. Dördüncü değer $r_i$ noktanın ortak harekete katkısını belirler. Hiçbir hareketi seçmeden kalabilmek için sıfır puanlı bir boş seçenek eklenir.

$$
\pi_i=\mathrm{softmax}(v_{i,1:3}),\quad
\alpha=\mathrm{softmax}(r_1,\ldots,r_{14},0),\quad
u=\sum_{j=1}^{14}\alpha_jd_j .
$$

Burada $1{:}3$ matematiksel olarak ilk üç bileşeni kapsar. Öğrenilen 3 × 2 matris $C$, sınıf olasılıklarını iki sürekli katsayıya çevirir.

$$
(a_i,b_i)=\pi_i C,\qquad \widehat X_i=R_i+10(a_i d_i+b_i u).
$$

**Sınıfın doğru olması konumu garanti etmez.** Konumu üretirken en yüksek sınıfa göre bir dal seçilmez. Üç olasılığın tamamı katkıda bulunur. Katsayılar toplamı bire zorlanmaz. Mutlak taslak koordinatları ilk farkı alırken elenir, son adımda eklenir. Ortak öteleme dışında serbest eğrilik, perspektif veya şekil üretimi sınanmamıştır.

## 2.5 · Bir noktanın sayısal izi

[Şekil 1’in verileri](kanit/avul.json) B kümesinin ilk dünyasından gelir. Taslakta 1 numaralı nokta $(15,-14)$, önerilen konum $(7,-20)$ olduğundan $d_1=(-0{,}8,-0{,}6)$ çıkar. İki koşulda güncel ipuçlarının hareketle iç çarpımları aynıdır. Yalnız geçmişten gelen bağlam farklıdır.

| Birinci nokta veya ortak özet | İlk geçmiş | Karşıt geçmiş |
|---|---:|---:|
| Üç türde $3\overline{z_c}$ | 0,393 / −0,565 / 0,537 | −0,384 / 0,579 / −0,575 |
| Güncel $e_1$ | 0,92 / −0,86 / 1,06 | 0,92 / −0,86 / 1,06 |
| Sabit puanı | −0,682 | −1,059 |
| Koru puanı | **9,030** | −7,354 |
| Yeniden kur puanı | −6,854 | **8,712** |
| Ortak hareket $10u$ | (−0,966, −7,004) | (7,506, −3,458) |
| Tahmin edilen son konum | (7,000, −20,000) | (22,506, −17,458) |

İlk durumda 1 ve 13 numaralı hareketlerin havuzdaki payları yaklaşık %49,75 ve %50,23’tür. Aynı ağırlıklar karşıt geçmişte 2, 6, 8 ve 9’a yaklaşık dörtte birer pay verir. Konumlar ve puanlar gösterim için yuvarlandı.

## 2.6 · Neyi tasarladık, neyi ağ öğrendi?

| Bileşen | Kaynak | Parametre |
|---|---|---:|
| Adresleme, dört hücre, işaretler, yazım ve çözüm | Sabit bellek algoritması | 0 |
| Fark, 10’a bölme, iç çarpım ve ortalama | Sabit girdi işlemleri | 0 |
| Geçmiş özeti 3 → 12 → 8 | $H,h,M,m$ | 152 |
| Ek gözlemin boyut başına etkisi | $\gamma$ | 8 |
| Nokta başına 9 → 24 → 4 | $L,\ell,P,p$ | 340 |
| Yerel ve ortak hareket katsayıları | $C$ | 6 |
| **Tek eğitimde toplam** | | **506** |

[Öğretmen](avul/egitim_veri.py) eylemleri üretir. Üç ipucunun tercihle uyuşan yönüne +1, ters yönüne −1 değer verir. Hareket yoksa sınıf sabittir. Hareket varsa toplamın işareti koruma veya yeniden kurmayı belirler. Sonraki kanıt bir tür üzerinden ±2 ekler. Korunan konum hedefi $X$, sabit hedef $R$, yeniden kurma hedefi ise $R$ artı korunmuş hareketlerin aritmetik ortalamasıdır. Korunacak hareket yoksa ortak hedef kayma sıfırdır.

[Eğitim](avul/EGIT.py) sınıf çapraz entropisini, ölçeklenmiş konum karesel hatasını ve katkı dağılımı için 0,20 katsayılı KL terimini birlikte kullanır. Katkı hedefi korunacak noktalara eşit pay, hiçbiri yoksa boş seçeneğe tam pay verir. Dolayısıyla hangi noktaların ortak harekete katılacağı eğitimde doğrudan öğretilir. Çıkarımda [ağ](avul/motor/ag.py) bu hedefleri almaz. Öğrenilen kararlar, elle tasarlanmış bir temsil ve eğitim görevi içinde değerlendirilmelidir.

**Araştırma devam ediyor.**
