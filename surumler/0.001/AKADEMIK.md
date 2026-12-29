# Bağlarca 0.001 · 01B REV10 yöntem ve sonuç eki

**Geliştirme aşamasında** · Geliştirici **AkbasCore AI** · YZ **Dibekgoz** · Model **AVUL 0.001** · Mimari **Ba-larca (Bağlarca) 0.001**

[Görsel özet](README.md) · [Etkileşimli 3B dosya](Baglarca_3B.html) · [Deney kodu ve referans sonuçlar](https://github.com/ceceli33/Dibekgoz/tree/main/avul/0.001)

## Araştırma sorusu

Bir şeklin çizimi değiştiğinde, küçük bir görsel özetle daha önce kurulan bir ilişki geri çağrılabilir mi? Örneğin öğrenci sarı zeminli bir dairenin gösterdiği ortamda yeşil zeminli bir kareden sonra kırmızı zeminli bir üçgen görüyor. Şekillerin tamamı siyah. Daha sonra daireyi ve kareyi farklı çizimlerle gösteriyoruz. Öğrencinin ürettiği yanıt dört adaydan hangisine daha yakın?

01B REV10, bu sorunun farklı yönlerini aynı görsel temsili kullanan altı deneyle inceliyor. İki son havuzda da altı ölçüt grubunun tamamı geçildi. Her grubun kendi karşılaştırmaları ve başarı koşulları var. **6/6, altı sorunun altısına doğru yanıt verildiği anlamına gelmiyor.** Örneğin sahnenin değişebildiği koşulda ilk anı hatırlama doğruluğu yaklaşık %60.

![Şekillerin yeniden çizildiği ilk sınav sorusu](ornek.png)

## Bir duyum nasıl 28 bayta sığıyor?

[Görsel kodlayıcı](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b2/kod/duyu2.py) 80 × 80 piksellik renkli karttan üç tür ölçü çıkarır.

- **16 parlaklık ölçüsü.** Görüntü 4 × 4 bölgeye ayrılır. Her bölgenin parlaklığından bölgelerin ortalaması çıkarılır ve fark 52’ye bölünür. Böylece şeklin kartın hangi kısımlarını kapladığı kabaca korunur.
- **2 renk ölçüsü.** Tüm görüntünün ortalama kırmızı ve mavi değerlerinden ayrı ayrı ortalama yeşil çıkarılır. İki fark 48’e bölünür.
- **6 biçim ölçüsü.** Kenardaki piksellerin ortanca parlaklığı arka plan için referanstır. Bu değerden farklar şeklin merkezini bulmaya yarar. Merkez çevresinde altı farklı açısal tekrar düzeni ölçülür. Her pikselin katkısı, parlaklık farkıyla merkeze uzaklığının dördüncü kuvvetinin çarpımına göre ağırlıklandırılır. Böylece dış hatların etkisi artar.

[Ölçüleri paketleyen işlev](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/bilsem/kod/bellek.py) her ölçüyü −1 ile 1 arasına sınırlar ve 16 düzeyden en yakınına yuvarlar. Tam ortadaki değerlerde çift tam sayı seçilir.

$$
q(x)=\operatorname{rint}\left(7.5\,[1+\min(1,\max(-1,x))]\right)
$$

Ardışık iki ölçünün ilki baytın üst, ikincisi alt dört bitine yazılır. Örnekteki soru kartının ilk baytı onaltılık düzende `CA`. Açıldığında 12 ve 10 elde edilir. İlk 24 ölçü 12 bayt tutar. Ses için ayrılan 32 ölçü 16 bayt daha ekler. Bu sınavda ses alanı onaltılık `88` ile doldurulur ve görme hesabına girmez.

**56 × 4 bit = 224 bit = 28 bayt.** Bu boyut bir gözlem içindir. Bir sahne çok sayıda gözlem gerektirebilir. Öğrencinin ağırlıkları, 32 boyutlu iç etkinlikleri ve çalışma belleği ayrıca yer tutar. Özetleme ve yuvarlama ayrıntı kaybettirdiği için özgün görüntü paketten tam olarak geri kurulamaz.

## Eğitimde ne biliniyor?

[Önceki eğitim basamaklarında](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/ALT_KAYNAKLAR.md) öğrencinin yaptığı seçime doğru veya yanlış anlamına gelen bir bitlik geri bildirim verildi. Bu bilgi, son sürümde sabit tutulan görme ağının geçmişini etkiledi. Dolayısıyla çalışmanın tamamını geri bildirimsiz öğrenme olarak tanımlamak yanlış olur.

Sonraki eğitimde amaç, gerçekleşen ve bazen bozuk olabilen duyumu tahmin etmektir. Sınavda öğrenciye gizli şekil kimliği, cevap anahtarı, deney türü, değişim işareti veya gelecek görüntü verilmez. Deneyci kartları üretir, olası yanıtları ve kontrolleri belirler, sonucu puanlar. Ölçülerin seçimi ve belleğin kapasitesi de insan tasarımıdır. Sınav sırasında eğitimle öğrenilmiş parametreler sabit kalır. Bir akışın içinde görülen çiftler o akışa ait belleği değiştirebilir.

## Öğrenci hangi bilgileri birleştiriyor?

[Görme bileşeni](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/kod/avul10b.py) aynı karta ait en çok yedi bakışı karşılaştırır. Her bakışın diğerlerinden ne kadar destek aldığını hesaplar. Küçük bir ağ, önceki iki yöntemin önerdiği payları hangi oranda karıştıracağını ve en güçlü bakışlara ne kadar ağırlık vereceğini öğrenir.

[Güven bileşeni](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/kod/guven10.py) dört farklı okuyucunun önerilerini birleştirir. Bunlar sabit dört kayıt seçen, sayıyı değiştirebilen, on iki kaydı birlikte kullanan ve içerik üzerinden okuyan yöntemlerdir. Öğrenci, benzer ipuçlarının benzer yanıtlara gidip gitmediğini ve her önerinin mevcut çiftlerle uyumunu ölçer. Bu karşılaştırma için on iki kayda erişim gerekir.

### Dört bölümün paylaştığı bellek

![Aynı koordinatlarda ardışık dört yazımın seçilen gözlemleri](bolumler.png)

[Seçici](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b8/kod/sec8.py) eğitimde on iki kaydın boş olmayan 4.095 alt kümesini karşılaştıran bir düzen kullanır. Hatalı tahminin ve ek kayıt tutmanın bir bedeli vardır. Bedeli belirleyen katsayı insan tasarımıdır. Sınavda her bölüm için hangi kayıtların yazılacağını öğrenilmiş seçici belirler. Hangi gözlemin seçildiği kayıtlardan, gözlemin tek başına nedensel etkisi ise ancak onu çıkaran ayrı bir deneyden anlaşılabilir.

[Ortak bellekte](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/kod/ortak10b.py) her bölümün görünen bağlamı, seçilen ipuçlarıyla birleştirilir. Sabit bir rastgele izdüşümden sonra 304 sinüs ve 304 kosinüs değeri hesaplanır. Böylece aynı kare, farklı ortamlarda farklı bir girdi üretebilir. Bu satırlar $X$, karşılıkların birim uzunluktaki etkinlikleri $Y$, önceki bellek matrisi $W$ olsun. Yazımın sıkıştırmadan önceki biçimi şöyledir.

$$
P=XW,\qquad W_{\mathrm{yeni}}=W+X^\top(XX^\top+D)^{-1}(Y-RP)
$$

$P$ eski belleğin tahminidir. Köşegen $R$ matrisi, eski tahminin gücü ve yeni gözlemle uyumuna göre her satırda eski katkının ne kadarının çıkarılacağını belirler. Benzer ipuçları çelişkili karşılıklar verdiğinde köşegen $D$ içindeki ceza büyür. Kod, güncellemeyi doğrusal denklem sistemini çözerek hesaplar.

Her yazımdan sonra en güçlü 12 yön tutulur. İki çarpanda toplam $(608+32)\times12$ adet birer baytlık sayı ve 24 adet dörder baytlık ölçek saklanır. **7.776 baytlık** bu durumun boyutu dört bölüm boyunca sabittir. Dört ayrı eski belleğin karşılığı 17.152 bayttır. Geçici hesap alanı ve ortak görme ağı bu karşılaştırmanın dışındadır.

## Sınav düzeni ve seçim

Dört zemin rengi, dört siyah şekil ve 32 çizim stili her havuzda 512 farklı paket oluşturur. Şekiller daire, kare, üçgen ve artıdır. Beş havuzdaki 2.560 paket birbirinden ve eski bankalardan bayt düzeyinde ayrılır. Aynı 16 renk ve şekil birleşimi korunur. Bu tasarım daha önce görülmemiş çizimlere aktarımı ölçer.

[Deney planına](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/PLAN.md) göre ilk iki havuz küçük geliştirme denemelerine, üçüncüsü 12 başlangıçla aday seçimine ayrıldı. Dört bileşen için 11 aday değerlendirildi. Görme ve güven seçiminde en zayıf karşılaştırmadaki başarı payı esas alındı. [Seçilen bileşenler](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/secim.json) hem 3 numaralı sınavda hem 4 numaralı teyitte sabit kaldı. Örneğin beş kaynaklı aday son havuzlarda genel doğrulukta daha yüksek sonuç verse de seçilmiş dört kaynaklı yöntem korundu.

## Altı ölçümün sonuçları

Tabloda her deneyden bir ölçümün 12 başlangıç üzerindeki ortalaması ve köşeli ayraç içinde %95 yeniden örnekleme aralığı gösteriliyor. Tüm değerler yüzde cinsindendir. [Tam karar koşulları](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b9/PROTOKOL.md) her satır için ek kontroller içerir.

| Ölçüm | Sınav · 3 | Teyit · 4 |
|---|---|---|
| Değişebilen sahnede ilk an | 60,33 [59,01–61,86] | 60,47 [59,27–61,76] |
| İki bileşenli ipucu, dört ayrı yanıt | 89,76 [88,85–90,71] | 87,89 [86,72–89,15] |
| İlk yanlışın düzeltilmesi | 86,51 [84,70–88,26] | 84,26 [83,01–85,39] |
| Dört yazımdan sonra ortak bellek | 80,88 [80,28–81,48] | 80,06 [79,32–80,70] |
| Üç grupta yeni ilişki, özgün eşleme | 84,42 [82,13–86,29] | 83,48 [81,15–85,30] |
| Geometrik okuma, tüm sorular | 86,94 [86,37–87,48] | 86,27 [85,78–86,77] |

1. **İlk an.** Havuz başına 9.216 sabit ve 9.216 değişebilir pano kullanıldı. İkinci bakıştan itibaren her adımda %10 olasılıkla bir kez değişim olabilir. Değişebilir sahnede aynı gözlemleri kullanan REV8 geçildi. Sabit sahnede doğruluk %86,98 ve %87,01 oldu.
2. **Güven.** Toplam 55.296 sorguda öğrenilen paylar eşit ve karıştırılmış payları geçti. Genel doğruluk %86,76 ve %86,36 oldu. Tablodaki zor koşul 4.608 sorguyu kapsıyor.
3. **Düzeltme.** 4.608 eşleştirilmiş akışta seçilen ipucunun ilk gruptaki üç tekrarı ya aynı yanlış yanıtı ya doğruyu destekledi. Ardından %20 bozulabilen iki kayıt grubu ve üç başka bağlam geldi. İlk doğruyu koruma %94,90 ve %94,41 oldu. Bu ölçüm yanlış bilginin fiziksel olarak silindiğini göstermez.
4. **Ortak bellek.** 12 öğrenci × 256 akış × 4 bölüm × 4 soru, toplam 49.152 sorgu verdi. Yanlış bağlamla okunduğunda başarı %26,93 ve %27,14’e düştü.
5. **İlişki.** İki grupla eğitilen öğrenci iki ve üç grupta, her koşulda 320 bölümle sınandı. Sorulan anahtar son bağlamda gösterilmedi. Üç grupta hem özgün hem eşlemesi değiştirilen örneği birlikte çözme oranı %73,49 ve %71,04 oldu.
6. **Geometri.** [Alternatif okuyucu](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/kod/serbest10.py) ipucu ve karşılık tarafında yoğun kümelerin etkisini dengeler. Güven sınavının aynı sorularında iki eski okuyucuyu geçti. REV9’a göre genel artış 0,89 ve 0,70 yüzde puan oldu. İki ortak yanıt koşulunda ise 4,17 ve 4,62 puan kaybetti.

[Karar hesabında](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b9/kod/karar9.py) öğrenciler bütün olarak, yöntemler arasındaki eşleşme korunarak 10.000 kez iadeli örneklendi. Aralık uçları %2,5 ve %97,5 yüzdelikleridir. Üstünlük için farkın alt ucu sıfırı geçmeli ve en az sekiz başlangıç olumlu olmalı. Koruma için alt uç −2 yüzde puanın altına düşmemeli. Çoklu karşılaştırma düzeltmesi uygulanmadı. Aynı öğrencilerle değerlendirilen REV9 sırasıyla beş ve dört grubu geçti.

## Beş ek araştırma sorusunda neden 4/5?

Dört ayrı yanıtı ayırma, geometrik okuma, geçmiş tahmin hatalarından yararlanma ve değişime göre hız ayarlama önceden belirlenen koşulları geçti. İlk doğruyu korumada REV9’a göre 0,35 ve 0,28 puanlık artış üstünlük koşulunu karşılamadı. Ayrıca hız ayarlama sonucunun önemli bir sınırı var.

[Zaman deneyinde](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/AKIS.md) öğrenci 26 görüntülük dizilerde geçmişi farklı hızlarla güncelleyen dört ortalamayı karıştırır. Her havuzda 12 × 640 dizinin yirmişer anı puanlanır. Gerçek değişim anında verilen hızın tek gözlemlik bozulmadaki hızdan yüksek olma eğilimi AUC ile ölçülür. Şans düzeyi 0,50’dir.

Diziler birlikte değerlendirildiğinde AUC **0,553 ve 0,546** oldu. Ancak bazı diziler zaten daha sık değişir. Öğrenci bunlarda sürekli hızlı davranarak da puan kazanabilir. Yalnızca aynı dizinin iki olayını karşılaştıran ek kontrolde AUC **0,433 ve 0,428** oldu. Bu nedenle tek bir olayın gerçek değişim mi yoksa algı hatası mı olduğunu güvenilir biçimde ayırt ettiğini söyleyemiyoruz.

Her iki olay türünün de görüldüğü dizilerde ayrı AUC hesaplandı, sonra dizi ortalamaları alındı. Öğrenci başına ortalama 471,5 ve 472,75 dizi bu koşulu sağladı. Sırasıyla %95 aralıkları 0,427–0,439 ve 0,421–0,435 idi. Bu sonradan yapılan analiz, önceden yazılan geçiş koşullarını değiştirmiyor. [Hesaplama](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/kod/ek10.py) ve [sonraki araştırma hedefi](https://github.com/ceceli33/Dibekgoz/blob/main/avul/HEDEF.md) ayrı incelenebilir.

## Yeniden üretme ve yorum sınırı

[Dibekgoz deney paketinin](https://github.com/ceceli33/Dibekgoz/tree/main/avul/0.001) temiz bir kopyasında kurulum yönergelerini izleyin. Alt ve orta katmanlar ile son adaylar yerel olarak eğitilir. [Ölçüm betiği](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/olc.py) seçim ve sınav kayıtlarını karşılaştırır. [Sınav](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/son/3_karar.json) ve [teyit](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/b10/son/4_karar.json) sonuçları ayrı incelenebilir.

[Açılıştaki örnek](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/ornek.json) ilk öğrencinin ilk akışındaki ilk sorudur. Belleğe sırasıyla 12 çiftten 6, 5, 5 ve 7 tanesi seçildi. Üçgen her okumada en yakın aday kaldı. [Üç boyutlu gösterim](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/YONTEM_3B.md) iç etkinliklerdeki değişkenliğin yaklaşık %69,78’ini yansıtır. Çizgiler seçilmiş ilişkileri gösterir. Biyolojik sinir uzaması ölçülmedi.

Bu deneyler tek bir sürekli öğrenen ağın bütün becerileri birlikte kullandığını kanıtlamıyor. İnsan hipokampüsünün işleyişi, doğal görüntü veya konuşma anlama ve eşit bütçeli bir Transformer karşısında üstünlük bu sınavda değerlendirilmedi.

## Kayıt ve atıf

AkbasCore AI (2026). *Bağlarca 0.001, Dibekgoz AVUL 0.001 için gösterim ve bellek deneyleri*. Teknik rapor, 01B REV10. Sonuçları aktarırken iki deponun Git kimliklerini belirtin. Bu metin proje ekibinin kendi deney kaydıdır. Dışarıdan hakem değerlendirmesi yapılmış bir yayın olarak sunulmamaktadır.

[Ön eğitim verileri, kaynaklar ve dönüşümler](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/ALT_KAYNAKLAR.md) · [Ara katmanlar](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/ORTA_KAYNAKLAR.md) · [Yazılım lisansı](../../LICENSE.md)
