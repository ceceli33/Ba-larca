# Bağlarca ile görüntüden sese ilişki aktarımı

**Mustafa Akbaş · AkbasCore AI**  
Dibekgoz · AVUL 0.004 REV2 · Ba-larca (Bağlarca) 0.001 · 30 Aralık 2026 · Geliştirme aşamasında

[Çalışan deney](https://github.com/ceceli33/Dibekgoz/tree/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004) · [Colab’da aç](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/AVUL_0004_REV2.ipynb) · [İki kararı yeniden hesapla](izle.py) · [Lisans](../../../LICENSE.md)

## Bir sorunun yanıtı niçin değişti?

Öğrenci önce resimlerle üç örnek görüyor. İlk satırda altı nesne, beş nesne ve bir nesne var. Diğer iki satır da aradaki farkı gösteriyor. Ardından öğrenci bir ses olayı ve beş ses olayı içeren iki kaydı dinliyor. Tahmini **dört sesli** kayda en yakın çıkıyor.

İkiz panoda aynı resim çiftlerinin sonuna bu kez toplamlarını gösteren resimler konuyor. Sesli soru ve dört seçenek birebir aynı. Öğrencinin tahmini artık **altı sesli** kayda en yakın. İki karar arasında eğitim yapılmıyor. Ağırlıklar aynı kalıyor. Görsel örnekler, geçici belleğin aldığı değerleri değiştiriyor.

![Gerçek soru çiftinde iki paket, geçici belleğin sıfırıncı kanalı ve dört seçeneğin kosinüs benzerlikleri](akis.svg)

[Özgün sorudaki şekilleri ve ses dalgalarını inceleyin.](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/ikiz.svg) Görseldeki sayılar okuyucu içindir. Ağ sayı adlarını, işlem işaretlerini, doğru seçeneği veya puan tablosunu girdi olarak almıyor.

## Bu çalışmada ne geliştirildi?

**Proje ve mimari fikri** Mustafa Akbaş’a aittir. **Geliştirici** AkbasCore AI. Bu kayıt, Bağlarca’nın 28 baytlık biçimini AVUL 0.004 REV2’de kullanan düzeni belgeliyor. 0.001 ortak biçimin, 0.004 REV2 onu kullanan modelin sürümüdür.

Burada tarif edilen tasarım, aynı boydaki paketleri farklı ölçeklerde topluyor. Görüntü ve ses için ayrı ölçümlerden ortak bir yön öğreniyor. Bir duyudaki örneklerin ilişkisini geçici bellekte tutup diğer duyudaki sorguya karşılık gelen yönü tahmin ediyor. İlişki eğitimi sırasında her pano tek duyudan oluşuyor. İki duyuyu bir araya getiren eğitim sinyali daha önceki eşleştirme aşamasında veriliyor.

Bu kaydın kapsamı paket düzeni, hangi alanların okunduğu, özelliklerin nasıl birleştirildiği, ağırlıkların nasıl öğrenildiği ve bu bileşimin hangi koşullarda sınandığıdır. Kanonik korelasyon analizi (CCA), evrişim, kapılı bellek, Adam ve kosinüs benzerliği yerleşik yöntemlerdir. Aşağıdaki kaynak sürümleri bu projedeki uygulamayı tanımlar.

## 1. Paketin içinde ne var?

Bir bayt, her biri 0–15 arasında iki değer taşır. İlk değer üst dört bite, ikincisi alt dört bite yazılır. Böylece **28 bayt = 224 bit = 56 adet dört bitlik alan**. İndisler sıfırdan başlar.

| Bayt | İçerik | REV2’nin fiilen kullandığı kısım |
|---|---|---|
| 0–7 | 4 × 4 bölgenin 16 göreli parlaklık değeri | Görüntüde 85 paketin hepsinde okunur |
| 8 | İki renk farkı, kırmızı−yeşil ve mavi−yeşil | Saklanır, bu deneyde okunmaz |
| 9–11 | Altı açısal şekil özeti | Saklanır, bu deneyde okunmaz |
| 12–27 | Dört zaman dilimi × sekiz frekans bandı | Seste 1–32 numaralı paketlerde okunur |

[**Görüntü kodlayıcısı**](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/gorsel.py) 80 × 80 RGB kareyi önce bütün olarak, ardından 2 × 2, 4 × 4 ve 8 × 8 bölmelerde tarif eder. Toplam 1 + 4 + 16 + 64 = **85 paket, 2.380 bayt**. Her bölmede 16 parlaklık değerinden yerel ortalama çıkarılır ve farklar 52’ye bölünür. `map32` kaba haritadan inceye ilerler, her alt bölgenin farklarını üst ölçekteki yerel ortalamaya ekler. Sonuç 32 × 32 göreli ışık haritasıdır.

[**Ses kodlayıcısı**](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/ses4.py) bir saniyelik 8 kHz sesi 16 bitlik örneklere dönüştürür. İlk paket tüm saniyeyi dört geniş dilimde özetler. Sonraki 32 paket, toplam 128 kısa dilimi taşır. Kod, her dilimin spektrumunda sıfır frekansı dışarıda bırakır, sekiz bantta ortalama gücü hesaplar ve `log(1 + güç)` uygular. Paket ortalaması çıkarılır, fark 3,5’e bölünür. Toplam **33 paket, 924 bayt**. `unpack` ilk paketi atlayarak 128 × 8 zaman–frekans tablosunu açar.

Her iki kodlayıcıda da ölçüm [−1, 1] aralığında kırpılır. Kodlama ve yaklaşık geri okuma şöyledir.

$$
q=\operatorname{rint}\big(7.5\,(\operatorname{clip}(f,-1,1)+1)\big),\qquad
\hat f=\frac{2q}{15}-1
$$

Örneğin `0x7A`, 7 ve 10 değerlerini taşır. Açıldıklarında yaklaşık −0,0667 ve +0,3333 elde edilir. Kullanılmayan duyu bölümü `0x88` ile doldurulur. Bu, yerleşim gereği boş alanı gösterir. Sayısal olarak açılırsa her yarısı +1/15 verir. Pano başındaki sıfır dolgusu ayrı bir işlemdir. Kırpma, ortalama alma ve yuvarlama yüzünden özgün görüntü veya ses bütünüyle geri üretilemez.

**A havuzundan iki gerçek paket.** Her satırda 28 bayt vardır. Dikey çizgi yalnızca 12 ve 16 baytlık bölümleri ayırır. İlk satır altı nesneli ilk görselin genel paketi `v[353,0]`, ikinci satır ilk sesli sorgunun ayrıntı paketi `a[36,3]`.

```text
77 77 78 99 79 7a 77 77 a7 8b a9 8d | 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88
88 88 88 88 88 88 88 88 88 88 88 88 | 69 f9 75 44 79 f9 54 33 79 f9 54 33 79 f9 65 43
```

## 2. Hangi ölçüme ne kadar ağırlık veriliyor?

Bir **paket** gözlemi taşır. Bir **özellik** paketlerden hesaplanan ölçümdür. Bir **ağırlık** ise bir ölçümün sonraki hesapta nasıl kullanılacağını belirleyen katsayıdır. Bu sürümde üç ayrı işlem var.

1. **Sabit ölçüm.** Duyu haritalarından doku, yerel değişim ve zaman örüntüleri çıkarılır. Bazı filtreler sabit tohumlarla üretilir. Eğitim bunları değiştirmez.
2. **Öğrenilen duyu dönüşümü.** Her özellikten kendi eğitim ortalaması çıkarılır. Her fark kendi katsayısıyla çarpılır. İşaretli katkılar toplanarak tek sayı elde edilir.
3. **Öğrenilen ilişki ağı.** Örneklerin ve sorgunun yönlerini işleyen ağırlıklar eğitimde öğrenilir. Bellekte hangi bilginin ne ölçüde yenileneceğini belirleyen kapı değeri her örnekte yeniden hesaplanır.

| Duyu | [Sabit özellik grupları, kod sırasıyla](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/oz42.py) | Toplam |
|---|---|---:|
| Görüntü | [Çok ölçekli filtreler](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/gozoz.py) 640 + [doku](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/doku4.py) 360 + [iki katmanlı yerel filtreler](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/vision42.py) 576 | 1.576 |
| Ses | [Zaman filtreleri](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/sesoz.py) 672 + [Haar saçılımı](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/tini4.py) 392 + [iki katmanlı evrişim](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/audio42.py) 588 | 1.652 |

### Görüntü ve ses nasıl aynı eksene yerleşiyor?

[Üretici](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/uret42.py) 1’den 12’ye kadar her miktar için 384 eşlenmiş çift oluşturur. 4.608 satırın her birinde iki duyunun miktarı ve üretim koşulu eşleştirilmiştir. Bu eşleştirme önemli bir eğitim sinyalidir. Geliştirme aşamasında eşler karıştırıldığında dört eşleştirme ölçümü %24,51–26,17 aralığına düşmüştür. Dört seçenekli rastgele seçimin beklenen başarısı %25’tir.

[CCA](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/cca4.py) iki özellik tablosunu ayrı ayrı merkezler, örnek standart sapmalarıyla ölçekler ve değişmeyen sütunları etkisizleştirir. Her kovaryans matrisinin etkin öz yönü için çarpan $1/\sqrt{\lambda_i+0.015}$ olur. Dönüştürülen iki tablonun çapraz kovaryansına tekil değer ayrışımı uygulanır. İlk sol ve sağ yönler özgün özellik uzaylarına taşınır. Eğitimdeki ölçekler $w_m$ içine katılır.

[Seçilen ayar](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/ortak42.py) `konf[3] = ('cca', 1, 0.015, 'raw')`. $m$ görsel veya işitsel kanalı, $x_m$ o kaydın tüm özelliklerini temsil eder. Her duyu için farklı bir ortalama ve ağırlık vektörü vardır.

$$
z_m=(x_m-\mu_m)w_m=\sum_i (x_{mi}-\mu_{mi})w_{mi},\qquad
e_m=\frac{(z_m,1)}{\sqrt{z_m^2+1}}
$$

İkinci koordinat olarak sabit 1 kullanmak, birim uzunluğa geçildiğinde büyüklük farklarının korunmasını sağlar. Tek başına bir sayıyı kendi mutlak değerine bölmek yalnızca işareti korurdu. Burada iki bileşenli yönün **bir serbest ekseni** vardır. Bir eksenin işareti eğitim ve sayısal kütüphaneye bağlıdır. Doğrudan nesne sayısı olarak okunamaz.

### Üç kaydın gerçek ağırlıklı toplamı

Aşağıdaki katkılar her gruptaki tüm merkezlenmiş özelliklerin kendi katsayılarıyla çarpımlarının toplamıdır. Her satır bir gözlemin **bütün** paketlerinden hesaplanmıştır. Yuvarlama son basamakları etkileyebilir.

| Gözlem | Grup 1 | Grup 2 | Grup 3 | Toplam $z$ | Ağın aldığı yön |
|---|---:|---:|---:|---:|---|
| Altı nesneli görsel | +0,006239 | −0,243119 | +0,065826 | −0,171054 | (−0,168605, 0,985684) |
| Bir ses olayı | −0,343493 | −1,159984 | −0,426655 | −1,930131 | (−0,887907, 0,460024) |
| Beş ses olayı | −0,104126 | −0,084856 | −0,076951 | −0,265933 | (−0,257000, 0,966411) |

İlk görselde doku grubunun katkısı negatiftir. Diğer iki grup toplamı sıfıra yaklaştırır. Bunlar bu üç kayıttaki aritmetik katkılardır. Tek başlarına bir özelliğin bütün sınav için önemini ölçmezler.

## 3. Bir ilişki geçici belleğe nasıl yazılıyor?

[Ortam](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/ortam.py) ilişki sorusu başına 17 gözlem yeri ayırır. İlk 15 yer, en çok beş adet **girdi, girdi, sonuç** üçlüsüdür. Son iki yer sorgudur. Her gözlem iki bileşenli olduğu için bir üçlü altı, sorgu dört sayı taşır. Daha az örnek varsa üçlüler sağa yaslanır. Başta kalan yerler sıfırdır.

[İlişki ağı](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/gate42.py) her panoya sıfır durumla başlar. Bir üçlü $a_t$ ortak bir katmandan geçer. İkinci katman 16 öneri ve 16 kapı girdisi üretir. Aşağıdaki denklemlerde vektörler satır biçimindedir. $\odot$ bileşen bileşen çarpmayı, $\sigma$ lojistik işlevi gösterir.

$$
u_t=\tanh(a_tW_e+b_e),\qquad [r_t,\ell_t]=u_tW_c+b_c,\qquad c_t=\tanh(r_t)
$$

$$
g_t=\sigma(\ell_t+h_{t-1}W_p),\qquad h_0=0,\qquad
h_t=h_{t-1}+g_t\odot(c_t-h_{t-1})
$$

Her kanalda kapı 0’a yakınsa önceki bilgi büyük ölçüde korunur. 1’e yakınsa yeni öneri ağır basar. $W_p$ önceki 16 kanalın her bir kapı üzerindeki etkisini öğrenir. Kapının kendisi o anki veriden hesaplanır. Ayrı bir doğru kapı etiketi yoktur.

**Aynı öğrenci, aynı kanal, aynı başlangıç.** Görseldeki iki panoda üçer örnek vardır. İlk iki adım sıfır dolgudur. Ağ bu adımları da işler. Öğrenilmiş sabit terimler yüzünden kanal 0’ın durumu ilk gerçek örnekten hemen önce 0,457887 olur.

| İlk görünen üçlü | Önceki durum | Öneri | Kapı | Yeni durum |
|---|---:|---:|---:|---:|
| 6 ve 5 → 1 | 0,457887 | +0,999890 | 0,653080 | +0,811859 |
| 6 ve 5 → 11 | 0,457887 | −0,954815 | 0,991214 | −0,942403 |

İlk satırdaki hesap yaklaşık `0,45788717 + 0,6530799 × (0,9998903 − 0,45788717) ≈ 0,811859` verir. Üçüncü gerçek örnekten sonra aynı kanal ilk panoda +0,927247, ikizinde −0,542103 olur. Yanıtı bütün kanallar birlikte üretir.

Bir önerinin **gerçekleşmiş kapılar altında** son durumdaki doğrudan çarpanı, ilgili kanalda $g_t$ ile sonraki tüm $(1-g_j)$ değerlerinin çarpımıdır. Sonraki kapılar da önceki duruma bağlıdır. Bu yüzden kanal ortalaması, tek bir örneğin kararı ne kadar değiştirdiğini veya ağın ne kadar emin olduğunu göstermez.

### Sorgudan yanıta

Sorgu $q$ iki ses yönünün yan yana yazılmasıyla oluşur. Ağ son durumu, sorgunun dönüştürülmüş halini ve ikisinin bileşen bazındaki çarpımını birlikte kullanır.

$$
v=\tanh(qW_q+b_q),\quad
f=\tanh([h_5,v,h_5\odot v]W_m+b_m),\quad y=fW_o+b_o
$$

Sınavda sıfırdan farklı $y$ birim uzunluğa getirilir. Tam sıfır vektör için kod $(1,0)$ kullanır. [Dış puanlayıcı](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/taban/ortam.py) dört adayla iç çarpımı hesaplar. Birim vektörlerde bu değer kosinüs benzerliğidir. En yüksek değer tek adayda olmalıdır. Eşitlik yanlış sayılır.

| Pano | Tahmin yönü | 4 ses | 7 ses | 6 ses | 11 ses | Seçim |
|---|---|---:|---:|---:|---:|---|
| İlk | (−0,524192, 0,851600) | **0,999896** | 0,653829 | 0,865963 | 0,152099 | 4 ses |
| İkiz | (+0,042366, 0,999102) | 0,820474 | 0,965350 | **0,997521** | 0,679321 | 6 ses |

Yalnızca 8, 11 ve 14 numaralı girişler değişmiştir. Bunlar üç örneğin sonuç yerleridir. Bu tek çift çıktının örneklere duyarlı olduğunu gösterir. Her örneğin zorunlu olduğunu veya öğrencinin simgesel aritmetik öğrendiğini göstermez.

## 4. Ne öğreniliyor ve ne kadar yer tutuyor?

| İlişki ağındaki işlem | Matris + sabit terim | Öğrenilen değer |
|---|---:|---:|
| Üçlüyü kodlama, `enc` | 6 × 32 + 32 | 224 |
| Öneri ve kapı, `cell` | 32 × 32 + 32 | 1.056 |
| Önceki durumdan kapıya, `prev` | 16 × 16 | 256 |
| Sorgu, `query` | 4 × 16 + 16 | 80 |
| Durum, sorgu ve çarpım, `mix` | 48 × 64 + 64 | 3.136 |
| Tahmin, `out` | 64 × 2 + 2 | 130 |
| **Bir ilişki ağı** | **4.736 matris katsayısı + 146 sabit terim** | **4.882** |

- 4.882 adet 32 bit kayan noktalı değer **19.528 bayt** tutar. Aynı ağırlıklar beş adımda yeniden kullanılır.
- İki duyunun dönüşümleri toplam 3.228 katsayı ve 3.228 ortalama içerir. 64 bit ile bunlar **51.648 bayt** tutar. On iki öğrenci bu dönüşümleri paylaşır.
- Tek öğrencinin bu iki gruptaki dizileri **71.176 bayt** tutar. Bu yalnızca belirtilen dizilerin veri boyutudur. Sabit filtreler, kullanılmayan yardımcı diziler, dosya başlıkları, gözlemler, ara hesaplar ve eğitim belleği ayrıca yer kaplar. 28 bayt tek bir paketin boyutudur.

### Ağırlıklar nasıl değişti?

[Öğrenci eğitimi](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/egit42.py) 12 ayrı başlangıç kullanır. Her öğrenci için [40.960 tek duyulu eğitim panosu](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/dunya42.py) oluşturulur. Bir panoda bir ila beş örnek ve iki sorgu girdisi vardır. Hedef, ortamın ürettiği **sonraki duyusal gözlemin yönüdür**. Ortam toplam ve mutlak fark ilişkilerini programla üretir. Bu görev tasarımı ve duyuların eşlenmesi araştırmacının sağladığı bilgidir.

İlişki ağı eğitimde ham çıkışını hedef yön $e$ ile karşılaştırır. $p$ tamamlanan adımın 4.200’e oranı, $s=25p^3$ olmak üzere her örneğin kaybı ve öğrenme hızı şöyledir.

$$
L=\frac{\log(1+s\lVert y-e\rVert^2)}{2s},\qquad \eta=0.004(1-0.9p^3)
$$

Her adımda 128 örnek, yerine koyma yöntemiyle seçilir. Ortalama kaybın türevi beş bellek adımının içinden geriye taşınır. Adam, 4.200 adım boyunca ilişki matrislerini ve sabit terimleri günceller. Duyu dönüşümü bu aşamada sabit kalır. [Geliştirme seçimi](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/ad42.py) en düşük baraj farkına, sonra ortalamaya ve eşitlikte önceki adaya öncelik verir. 31. adımda 29. aday seçilmiştir. [50. adımda](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/lock42.py) sınav kodu ve ağırlıklar sabitlenir. A ve B bankaları bundan sonra üretilir. Sınav sırasında kalıcı katsayılar güncellenmez.

## 5. Sonuç ne kadar güçlü?

İlk iki alan, eşit toplam alanlı görselleri veya eşit toplam süreli sesleri ortak gösterimde doğrudan eşleştirir. [3–10. alanlar](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/ad42.py) ilişki ağını kullanır. Bu ayrım, sonuçların hangi bileşeni sınadığını belirler.

| Aynı iki sınav havuzunda | Ortalama |
|---|---:|
| Önceki AVUL 0.004 | %80,87 |
| AVUL 0.004 REV2, öğrenilen kapı | %95,79 |
| [Ayrı eğitilen, kapısı 0,5’e sabitlenmiş kontrol](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/fixed42.py) | %95,90 |

REV2, A’da %95,73 ve B’de %95,84 ile her iki havuzda 10 alanın barajlarını geçti. İki havuz × 12 öğrenci × 10 alan × 256 karar = **61.440 ana karar, 58.851 doğru**. Önceki sürüme göre +14,92 yüzde puanlık artışta duyusal özellikler, ağ ve eğitim birlikte değişti. Bu artışı tek başına öğrenilen kapıya atfedemeyiz.

Öğrenilen kapı eksi sabit kapı farkı **−0,109 yüzde puan**. [10.000 eşlenmiş öğrenci örneklemesinde](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/src/ci42.py) %95 aralığı −0,181 ile −0,036 puandır. Öğrenciler ortak duyu dönüşümünü ve aynı üretici ailelerini paylaştığı için aralık bu deney koşullarıyla sınırlıdır.

Bu deney, sentetik görüntü ve seslerde iki tanımlı ilişkinin aktarımını ölçer. Sınırlı sayı aralığı, doku ve ritim gibi dolaylı ipuçları mümkündür. Altı giriş çifti öğrenci eğitiminden ayrılmıştır. Bu çiftler geliştirme sırasında 7. alanın değerlendirmesinde de kullanılmıştır. Doğal konuşma, serbest sahne algısı, genel zekâ ve uzun süreli yeni beceri edinimi bu ölçümün kapsamı dışındadır.

[On alanın sonuçları](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/ANA_SONUCLAR.csv) · [Deney planı](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/PLAN.md) · [60 adım, özellikle 31, 40, 50–56 ve 60](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/kayit/turlar.json)

## 6. Aynı iki kararı nasıl denetlerim?

[Colab defteri](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/AVUL_0004_REV2.ipynb) tam deneyi yalnızca GitHub kaynaklarıyla çalıştırır. Aşağıdaki yerel yol, ayrıca yukarıdaki iki kararın iç hesaplarını gösterir. Python 3.12, Git ve NumPy 2.3.5 ile sınanmıştır. Boş bir çalışma klasöründe başlayın. `deney004` yeni bir çıktı klasörü olmalıdır.

```bash
git clone https://github.com/ceceli33/Dibekgoz.git
git -C Dibekgoz checkout --detach 21d8cbfa63f157a67206c7a07d70fdfbf30b5321
git clone https://github.com/ceceli33/Ba-larca.git
python -m pip install -r Dibekgoz/avul/0.004/requirements.txt
python -B Dibekgoz/avul/0.004/tekrar.py --tam --cikti deney004 --birebir
python -B Ba-larca/surumler/0.001/AVUL_0004_REV2/izle.py Dibekgoz/avul/0.004 deney004
```

[İzleme programı](izle.py) kaynak listesini denetler, 3 numaralı bankanın özelliklerini paketlerden yeniden hesaplar ve aynı öğrencinin 256 yanıtını yerel sonuçlarla karşılaştırır. Ayrıca A havuzunun anahtar ve yanıt dizisini [yayımlanan SHA-256 özetiyle](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/kayit/kararlar.json) karşılaştırır. İlk iki kararın girişlerini, üç sinyalin ağırlıklı toplamlarını, kanal 0’ın beş adımını ve aday benzerliklerini gösterir. Yeni bir eğitim veya sınav sonucu eklemez.

- **Örneğin adresi** A havuzu, öğrenci 0, alan 5, tohum 499105, kararlar 0 ve 1. Yerel dosyadaki karşılığı `rev2/sonuc/A.npz` içinde `ana[0,4,0:2]`.
- **Beklenen çiftler** sıfırdan başlayan seçenek indisleriyle `[0,0]` ve `[2,2]`. Her çiftte ilk sayı anahtar, ikinci sayı öğrencinin yanıtıdır.
- **Yorum** Kayan nokta ayrıntıları donanıma ve sayısal kütüphaneye göre değişebilir. Karar özeti yalnız tamsayı kararlarını denetler. Yeniden hesaplamada bir fark çıkarsa bu fark ayrıca raporlanmalıdır.

## 7. Kaynak geçmişi ve atıf

**Önerilen atıf**  
Akbaş, Mustafa (2026). *Bağlarca ile görüntüden sese ilişki aktarımı. Dibekgoz, AVUL 0.004 REV2.* AkbasCore AI, 30 Aralık 2026. Bağlarca 0.001 mimari uygulama kaydı. Atıf yaparken kullandığınız Git sürümünü de belirtin.

| Kaynak | Kayıt |
|---|---|
| Bağlarca 0.001’in önceki açıklaması | [30 Aralık 2026, 00.38 TSİ · 7b74c868c20da9903343e60d3f51e7d2b54f7c18](https://github.com/ceceli33/Ba-larca/commit/7b74c868c20da9903343e60d3f51e7d2b54f7c18) |
| AVUL 0.004 REV2 deney kodu | [30 Aralık 2026, 07.16 TSİ · a8484c1eaddb906807ffd9e944ac91c1b52cd0d6](https://github.com/ceceli33/Dibekgoz/commit/a8484c1eaddb906807ffd9e944ac91c1b52cd0d6) |
| Colab defteriyle birlikte incelenen sürüm | [30 Aralık 2026, 07.18 TSİ · 21d8cbfa63f157a67206c7a07d70fdfbf30b5321](https://github.com/ceceli33/Dibekgoz/commit/21d8cbfa63f157a67206c7a07d70fdfbf30b5321) |
| [Deneyin dosya listesi](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/MANIFEST.sha256) | SHA-256 `e723c8cb3639996d7f33f89ad7d7584d08336f38b678a90ba0e08677e43dc19f` |

Tarihler Git kayıtlarının Türkiye saatidir. Sürüm kimlikleri belirli bir içerik ve değişiklik geçmişine işaret eder. Bir fikrin dünyada ilk kez ortaya atıldığı tarihi tek başlarına belirlemezler.

[Bağlarca lisansı](../../../LICENSE.md) · [Dibekgoz lisansı](https://github.com/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/LICENSE.md) · [Önceki mimari örneği](../README.md)
