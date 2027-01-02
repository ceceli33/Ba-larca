# BAG-0012 · Bağlarca 9 ve AVUL M28-C

**Bir hareketi korumaya değer kılan nedir?**  
Mustafa Akbaş · AkbasCore AI · 2 Ocak 2027 · R01 · Deneysel araştırma

[1 · Vektör ve bellek](BELLEK.md) · [2 · Karar motoru](MOTOR.md) · [3 · Deneyler ve sınırlar](DENEY.md) · [Atıf ve kaynaklar](ATIF.md) · [AVUL M28-C’nin sabit sürümü](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/) · [Sürüm paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0012-r01)

Bir ressam on dört noktadan oluşan bir taslakta altı noktayı oynatıyor. İlk iki hareketten memnun kalmışsa diğer dört noktayı bu ikisine göre düzeltebilir. Peki aynı çizime bakan başka bir ressam, geçmişte farklı hareketleri koruduysa ne olacak?

![Aynı taslakta ilk geçmişle 1 ve 13, karşıt geçmişle 2, 6, 8 ve 9 numaralı hareketler korunuyor.](../../../gorseller/bag-0012/gecmis.svg)

**Şekil 1.** Ağın gerçek çıktısı, B kümesinin ilk dünyası, C111. İki tarafta taslak, önerilen yeni konumlar, üç ipucu ve öğrenilmiş ağırlıklar birebir aynı. Geçmişte hangi hareketin hangi sonuçla eşleştiğini değiştirdik. Birinci noktada ilk öneri (−8, −6) korunurken diğer geçmişte ağ yaklaşık (+7,51, −3,46) öteleme üretti. Kesikli çizgi noktaları izlemeye yardımcı olur. Ağ bu bağlantıları görmez. [Sayısal kayıt](kanit/avul.json) ve [hesabın adımları](MOTOR.md).

## Özet

**Soru.** Küçük bir olay belleği, sabit ağırlıklı bir karar ağına değişen bir görevin bağlamını taşıyabilir mi? İki uygulamayı aynı temsil üzerinden inceliyoruz. Bağlarca 9 tek ipucundan bir olayı tamamlıyor. AVUL M28-C ise sekiz eski olayı okuyarak yeni hareketleri değerlendiriyor.

**Yöntem.** Bir satır 28 işaretli bayt, bir olay beş satırdır. Bir bölgedeki dört hücreye işaretli toplamlar yazılır. M28-C’de çözülen olaylar dokuz sayıya özetlenir. Tek bir ağ, 14 noktanın her biri için sabit kalma, hareketi koruma veya yeniden kurma puanları ile sürekli konum tahmini üretir. Yeniden kurmanın hedefi, taslak noktasına korunan hareketlerin ortalamasını eklemektir.

**Sonuç.** Aynı 512 sentetik dünyada üç ayrı eğitim de dört hareketi yeniden kurup ikisini koruma görevini 512/512 tamamladı. Bellekten okunan sekiz olayın sırasını ağ girişinde ters çevirmek hiçbir eylemi değiştirmedi. Geçmişin sonuç eşleşmelerini tersine çevirmek her dünyada altı eylemi değiştirdi. Hareket ve yön ipuçları yarıya indirildiğinde üç eğitim de 0/128 tam çizime düştü. Üretecin mantığını kullanan ayrı kontrol aynı ölçekte 128/128 yaptı.

**Yorum.** Ağ, eski hareketlerle sonuçları arasındaki ilişkiden yararlanıyor. Bellekten çıkarılan dizinin yerine aynı diziyi doğrudan vermek puanları değiştirmedi. Bu sınama Bağlarca kayıt biçiminin doğrudan dizi saklamaya göre doğruluk üstünlüğünü göstermiyor. Deneyde gerçek resimler, doğal dil, estetik beğeni veya biyolojik hipokampüs işlevi ölçülmedi.

## Vektör ile kararın sınırı

![Bağlarca 9 tek bir olayı ipucundan arar. M28-C sekiz olayı birlikte kullanır.](../../../gorseller/bag-0012/mimari.svg)

**Şekil 2.** Aynı yazma fikri iki uygulamaya ayrılıyor. M28-C çalışırken 4.000 olaylık arama motoru belleğe yüklenmez. İki dosya biçimi birbirine dönüştürülmeden kullanılamaz.

| Akademik soru | Nereden başlanır? |
|---|---|
| 28 sayının anlamı nereden geliyor? | [Bir olayın 140 değeri ve dört etkin hücresi](BELLEK.md) |
| Ortak hücrelere yazılan kayıtlar hangi şartta ayrılabilir? | [Sözde ters, bağımsızlık ve hata denetimleri](BELLEK.md) |
| Ağ neyi öğreniyor, hangi işlemler tasarım gereği sabit? | [506 parametre, eğitim hedefi ve iki ayrı çıktı](MOTOR.md) |
| Yeni kanıt gelince ağırlıklar mı, iç durum mu değişiyor? | [İkinci bakışın denklemi](MOTOR.md) |
| Başarı hangi koşullarda kayboluyor? | [Aynı ipucu, yanlış bağlam, ölçek ve kural kontrolü](DENEY.md) |

## CPU’da tekrar

[ZIP dosyasını](https://github.com/ceceli33/Ba-larca/releases/download/bag-0012-r01/Baglarca-bag-0012-r01.zip) açıp `BAG-0012` klasörüne geçin. Depoyu indirdiyseniz aynı dizin `kayitlar/0001-0100/BAG-0012` yolunda bulunur. Başvuru ortamı Linux x86-64, Python 3.12.16 ve NumPy 2.3.5. İlk denetim ve şekiller için yalnızca Python gerekir.

```sh
python3 -B tekrarla.py --hizli
python3 -B sekiller.py
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Şekil kodu](sekiller.py) kayıtlı sayılardan dört SVG ve metinlerin çevrimdışı kopyasını yeni `sekiller` klasörüne üretir. Bu klasör varsa üzerine yazmaz. [Tekrar aracı](tekrarla.py) önce dosya özetlerine bakar. Ardından iki bellek deneyini çalıştırır, AVUL’u üç başlangıçla sıfırdan eğitir ve çıktıyı kayıtlı JSON dosyalarıyla karşılaştırır. NumPy kurulduktan sonra internet, GPU veya hazır ağırlık gerekmez. Farklı işlemci ve sayısal kütüphaneler son basamakları ve ağırlık özetlerini değiştirebilir.

BAG-0012 bir yöntem ve tekrar kaydıdır. Bu paketteki ek kontroller M28-C’nin kabul kararına dahil edilmedi. 12 koşulun, ara kayıttan devamın ve diğer sahnelerin tam tekrarı için [özgün AVUL kılavuzunu](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/) izleyin.

## Abstract

A five-row signed-byte representation supports two distinct operations. Standalone Bağlarca 9 retrieves a stored event from a partial cue. Its AVUL M28-C adaptation reconstructs eight complete events for a shared, 506-parameter network. Reversing the decoded history at the network input preserved decisions, whereas reassigning historical outcomes changed six decisions per scene. Across three initializations, each network solved 512 of 512 synthetic scenes at the reference scale but none of 128 at half scale. A task-specific rule solved the latter set. These tests isolate sensitivity to historical associations and input scale. They do not establish an accuracy advantage over storing the original arrays.

**Araştırma devam ediyor.** Bir sonraki açık soru, yönler arasındaki ilişki aynı kalırken hareketlerin büyüklüğü değiştiğinde ağın kararını nasıl koruyabileceğidir.
