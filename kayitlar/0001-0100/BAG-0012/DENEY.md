# 3 · Deneyler, karşılaştırmalar ve olumsuz sonuçlar

[Özet](README.md) · [Bellek](BELLEK.md) · [Karar motoru](MOTOR.md) · [Atıf](ATIF.md)

Bu kayıtta **tekrar**, önceki kodun aynı örneklerle yeniden çalıştırılmasını anlatır. **Ek kontrol**, BAG-0012 hazırlanırken sorulan yeni bir soruyu gösterir. Bu ölçümler aynı proje içinde yürütüldü. Bağımsız laboratuvar doğrulaması veya hakem değerlendirmesi yapılmadı.

## 3.1 · Bir satır diğer dördünü geri getirebilir mi?

**Bağlarca 9 tekrarı.** [Üç ayrı tohum](bg9/denetle.py) için 4.000 olay birer kez yazıldı. Her biri 40 olaylık 100 blok bellekte işlendi. Son düzeltmeden sonra her olay sırayla beş ayrı kanaldan sorgulandı. Bir sorgunun başarılı sayılması için sistemin yanıtı kabul etmesi ve açık satır dışındaki **112 baytın hepsini** doğru üretmesi gerekir.

| Koşul | 765301 | 136102 | 802217 |
|---|---:|---:|---:|
| Temiz ipucu, doğru kabul | 20.000/20.000 | 20.000/20.000 | 20.000/20.000 |
| Gürültülü ipucu, doğru kabul | 20.000/20.000 | 20.000/20.000 | 20.000/20.000 |
| Yedi dolu bileşen silinmiş, doğru kabul | 20.000/20.000 | 20.000/20.000 | 20.000/20.000 |
| Hiç yazılmamış olay, doğru ret | 20.000/20.000 | 20.000/20.000 | 20.000/20.000 |

[Gürültü](bg9/data.py) bileşen başına sıfır ortalamalı, standart sapması 4 olan normal örneğin yuvarlanıp eklenmesiyle üretilir. Silme deneyi sıfır olmayan yedi bileşeni seçer. Her 2.000’lik blokta aynı bozulma düzeni tekrarlanır. Bilinmeyen olaylar ayrı bir sayı akışından gelir. [Sonuçlar](kanit/bg9.json) her tohumun bellek özeti, kabul, hatalı kabul, ret ve kanal sayımlarını içerir.

**Neden bu kadar yüksek?** Kanal örnekleri rastgele yönlerden üretilir ve ana kümede her kanaldaki ipuçları benzersizdir. Bir olaya ait beş sorgu birbiriyle bağlantılıdır. Bu sayıların ortak bir sesi paylaşan anılara veya doğal duyulara aktarılabileceği gösterilmedi. Tam taramanın maliyeti aday sayısıyla büyür. Ham dizi ve en yakın komşu yöntemiyle süre ya da alan üstünlüğü bu çalışmada sınanmadı.

## 3.2 · Aynı ipucu iki olayı destekliyorsa

**BAG-0012 ek kontrolü.** [Eşleştirme kodu](bg9/ayrim.py) her tohum için 200 olayı 100 çifte ayırdı. Her çiftin ilk satırı aynı yapıldı. Kalan dört satır farklıdır. İkinci ipucu olarak mekân, yani sıfır tabanlı 3 numaralı kanal kullanıldı. Ortak değerlendirme, iki koşulda da gizli kalan 1, 2 ve 4 numaralı kanalların 84 baytını karşılaştırır. İlk deneyden farklı, yeni bir bellek kurulur.

| Sorgu | Her üç tohumda ayrı ayrı gözlenen |
|---|---|
| Yalnız ortak ipucu | 200/200 ret |
| Doğru olayın mekânı eklendi | 200/200 doğru olay |
| Eşinin mekânı eklendi | 200/200 diğer olay, 0/200 asıl olay |

[Sayım](kanit/ayrim.json) bir belirsizliği ve bir güven sorununu ayırır. Tek ipucunda en iyi iki adayın puan farkı yetersizdir. Ek ipucu eşleşmeyi belirler. Sorgu sistemi ikinci ipucunun doğru kaynaktan gelip gelmediğini kendi başına doğrulayamaz. Çiftin iki üyesi ayrı sorgu sayılsa da bağımsız çift sayısı 100’dür.

## 3.3 · Geçmişin içeriği mi, sırası mı?

**M28-C tekrarı.** Her ağ 100 tur × 16 grup × 48 dünya ile aynı 76.800 örnek dizisinde eğitilir. Tohumlar 111, 222, 333’tür. İlk tercih C111’dir. Çoğunluk oyu alınmaz. Eğitim sırasında açılmış diziler kullanılır. Sınavda her geçmiş ayrı belleğe yazılır, diskten yüklenir ve bayt eşitliği aranır. İki, altı ve dokuz hareketli nokta içeren örnekler eğitimde yoktur. [Özgün kesişim kontrolü](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/meta.json) 1.024 normal ve karşıt geçmişin eğitimle tam eşleşmediğini kaydeder.

A kümesinde rastgele konum ve eksene paralel hareketler, B kümesinde elips üzerinde konumlar ve yönleri değişen 6–8 bileşenli hareketler var. İkisinde de etkin hareket uzunluğu 10 birim. Gizli tercih mantığı ortaktır. Her kümede 256 dünya var. Tam çizimde tüm eylemler doğru olmalı, her noktanın hedefe Öklid uzaklığı en çok 1 birim olmalıdır. Aşağıdaki sayılar [aynı 512 dünyanın](kanit/avul.json) her bir eğitimdeki sonuçlarıdır.

| Ölçüm | C111 | C222 | C333 |
|---|---:|---:|---:|
| Dördünü yeniden kur, ikisini koru | 512/512 | 512/512 | 512/512 |
| Aynı girdi, yalnız eski sonuç eşleşmeleri karşıt | 512/512 | 512/512 | 512/512 |
| Karşıt geçmişle altı kararın değişmesi | 512/512 | 512/512 | 512/512 |
| İlk geçmiş ters sırada, aynı 14 eylem | 512/512 | 512/512 | 512/512 |

Son satır ve şu iki karşılaştırma **ek kontroldür**. İlk sahnede açılmış geçmişi ağın girişinde ters sıraya dizince konum farkları $10^{-9}$ birimin altında kaldı. Ham geçmişle diskten çözülen geçmişin ilk sahne puanları ve kaymaları birebir eşitti. Girdiler zaten eşit olduğundan son sonuç beklenir. Karşıt eşleşmelerle karar değişimi, geçmişten gelen bilginin etkisini gösterir. Bu kontrol belleğin sıralı bir kural öğrendiğini veya bu depolama biçiminin zorunlu olduğunu göstermez.

[Özgün 26. kontrolde](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/26.json) her türün ilk olayını aynı türün diğer yuvalarına kopyalamak üç eğitimde de 128/128 tam çizim verdi. Sekiz ayrı olaya duyulan ihtiyaç bu görevde gösterilemedi. [Yanlış geçmiş deneyinde](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/23.json) tek olayın sonucunu bozmak tam çizim sayısını 84, 84 ve 87’ye indirdi.

## 3.4 · Ölçek neyi bozuyor?

![Üç ağın ve kural denetiminin dört ölçekte 128 üzerinden tam çizim sayıları](../../../gorseller/bag-0012/olcek.svg)

**Şekil 4.** [Özgün 25. ölçüm](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/25.json) ve [burada yeniden üretilen ölçümler](kanit/avul.json). B kümesinden 280125 köklü aynı 128 dünya kullanılır. Taslak ve geçmiş sabit tutulur. Bugünkü hareket ve üç ipucu aynı katsayıyla çarpılır, bileşenler en yakın tamsayıya yuvarlanır. Hedef öteleme de ölçeklenir. Kabul toleransı 1 birimde kalır.

| Ölçek | 14 eylem doğru, her ağ | Tam çizim C111 | C222 | C333 | Kural, tam çizim |
|---|---:|---:|---:|---:|---:|
| 0,5 × | 0 | 0 | 0 | 0 | 128 |
| 1 × | 128 | 128 | 128 | 128 | 128 |
| 1,5 × | 128 | 74 | 65 | 57 | 128 |
| 2 × | 128 | 79 | 56 | 55 | 128 |

**Kural sütunu yeni bir tanı kontrolüdür.** [Hakemin](avul/uzman/22.py) `tercih` işlevi hareket, ipucu ve eski sonuçtan her türün yönünü çıkarır. [Ayrı hesap](avul/denetle.py) yeni noktanın üç yön işaretini bu tercihlerle çarpar, toplamın işaretinden eylemi, korunan hareketlerin ortalamasından konumu üretir. Sınav hedefleri en son puanlama için kullanılır. Bu kontrol ortamın kuruluşunu bilir. Aynı eğitim bütçesine sahip öğrenilmiş bir rakip olarak yorumlanamaz. Kontrolün sonuçları ağın girişine, ağırlıklarına veya kararına aktarılmaz.

**Yarım ölçekte** [29. inceleme](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/29.json) her eğitimde 768 hareketli noktanın 388’inde üç ipucunun aynı yönde oy verdiğini ve kararın doğru olduğunu gösterdi. İkiye bir oy olan 380 noktanın tamamı sabit sanıldı. Burada zayıflık oy birliğinin eksikliğidir. Hareket uzunlukları aynıdır. Ölçeği yarıya indirmek uzunluğun karesini dörtte bire indirir. Yuvarlama öncesinde ipucu ile hareketin iç çarpımı da dörtte bire iner. Bu değişiklikler ağın girdisinde birlikte gerçekleşir.

**Büyük ölçekte** sınıflar doğru kalsa da sürekli konumlar 1 birimlik sınırı aşabiliyor. Gelecek deneyin sınıf kararıyla konum hatasını ayrı ölçmesi gerekir. Kural kontrolünün başarısı, çözüm için gerekli yön bilgisinin bu girdilerde hâlâ bulunduğuna işaret eder.

## 3.5 · Kapsam ve açık sorular

- Özgün M28-C’nin [12 koşulu](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/KARAR.json) kendi ön kaydına göre geçti. [Destek ve karşı kanıtla iki son çizimin birlikte doğru olması](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/) üç başlangıçta 511, 512 ve 511 dünyada sağlandı. Bu sahneler için özgün tam tekrar gerekir.
- [Kaynağın güvenilirliğinin gizlendiği sınavda](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/28.json) tüm ek kanıtlar yanıltıcı olduğunda güncelleme 0/128’e indi. Gerçeğe erişim sağlayan bağımsız bir kanal varsayılmamalıdır.
- 512 dünya, yeni işlem ailelerinden oluşan bağımsız bir veri kümesi değildir. Aynı dünyadaki sahneler ve aynı testin farklı eğitimlerle tekrarı bağımsız gözlem sayısını artırmaz.
- Yeni bir araştırma için iki soru kalıyor. Yön ve büyüklük ayrıldığında yarım ölçek kaybı giderilebilir mi? Geçmişi aynı içerikte fakat daha kısa bir gösterimle tutmak, yanlış bağlamın etkisini artırmadan mümkün mü?

**Araştırma devam ediyor.**
