# BAG-0011 · Ağ yanlış anısını nasıl düzeltir?

29 Aralık 2026 · 10 deney turu · Yapay bellek ortamı · CPU

Ağ geçmişte yararlı sandığı bir eylemi yeniden deniyor. Sonuçlar önceki beklentiyi desteklemezse alarm veriyor. Ayrı bir denetim mekanizması, bu kez anının içeriğini oluşturan 64 biti yeni okumalarla karşılaştırıyor.

**Ana grupta 58 hatanın tamamı düzeldi.** Eylemin yararlı olacağı beklentisi 55 kayıtta değişti. Üç anıda yanlış saklanan birer bit düzeldi. Başlangıçta sağlam olan 863 kaydın 35’inde yanlış alarm oluştu. İkinci denetimden sonra bunların altısına yanlış bir beklenti yazıldı. Böylece 921 kayıtta hata sayısı 58’den 6’ya düştü. Bellekten hiçbir kayıt silinmedi.

## Ek 12 grupta güvenilirlik ve maliyet

İlk sınamalardan sonra yeni bir kuralı başka 12 grupta denedik. İlk sekiz eylem alarm verirse sekiz ek sonuç aldık. İki paket çok benzerse yazmayı durdurduk. Diğer durumlarda ağ, 16 sonucu birlikte değerlendirerek yazma kararı verdi.

Aşağıdaki satırlar aynı 11.261 kayda ait. Başlangıçta 824 hata ve 10.437 sağlam kayıt vardı. Her yöntemde içerik için ayrıca 90.264 adet 64 bitlik okuma yapıldı.

| Etkiyi yeniden değerlendirme yöntemi | Yeni eylem | Düzeltilen | Bozulan | Son hata |
|---|---:|---:|---:|---:|
| 8 eylem, 0,5 eşiği | 90.088 | 758 | 31 | 97 |
| İki ayrı alarm, 8 + 8 | 100.184 | 792 | 70 | 102 |
| **Seçici 8 → 16, birlikte değerlendirme** | **100.184** | **800** | **2** | **26** |
| Her kayda 16 eylem, 0,5 eşiği | 180.176 | 817 | 3 | 10 |
| Her kayda 16 eylem, basit ortalama | 180.176 | 790 | 26 | 60 |

Aynı eylem bütçesinde iki alarmı ayrı değerlendirmek 102 hata bıraktı. Sonuçları birleştiren yöntemde 24 eski hata kaldı ve iki yeni hata oluştu. Her kayda 16 eylem uygulamak en az hatayı verdi. Seçici yöntem bu karşılaştırmada %44,4 daha az eylem kullandı. Bu oran enerji tüketimini veya toplam işlem süresini ölçmüyor.

**Ortak hata riski var.** Ek gruplardaki başka bir sınamada kayıtların yaklaşık %10’unda iki paketin de yönlü sonuçlarından bir birim çıkardık. Seçici yöntem 802 hatayı düzeltti, 827 sağlam kaydı bozdu. Son hata sayısı 849’a yükseldi. Farklı zamanlarda yapılan iki ölçüm aynı kaynaktan etkilenebilir.

## Tekrar çalıştırma

Bu dizin kendi başına yeterlidir. Deneyler Python 3.12.16 ve NumPy 2.3.5 ile sınandı. NumPy kurulduktan sonra ağ bağlantısına, hesap erişimine veya GPU’ya ihtiyaç yoktur.

```sh
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py --hizli
python3 -B tekrarla.py
```

Kısa denetim, [BAG-0010 bellek sonucunu](base/ani/sonuc.json), yayımlanan altı sonuç dosyasını ve iki ayrı 12 grup serisinin toplamlarını kontrol eder. [Tam tekrar](tekrarla.py), kaynak kodu ve [önceki deneyin bağımlılıklarını](base/) geçici bir dizine kopyalar. Bu dizinde önceki deneyi çalıştırır, yapay veriyi üretir, ağları eğitir ve tüm turları yürütür. Çalışma tamamlandığında geçici dosyalar kaldırılır. Kaynak dizini olduğu gibi kalır.

[Beklenen özetler](beklenen.json) 29 veri dosyasını, dokuz yerel çıktıyı ve önceki bellek sonucunu kapsar. NumPy arşivlerinde dizinin adı, veri tipi, şekli ve içeriği karşılaştırılır. Metinlerde satır sonları eşitlenir. Ana grupta 921 satırın her biri 17 baytlık bellekten geri okunur ve ilk durumla karşılaştırılır. Farklı işlemciler ve sayısal kütüphaneler son basamakları değiştirebilir.

Modüller ayrı çalıştırılacaksa sırayla `veri.py`, `hata.py`, `icerik.py`, `gecikme.py`, `birlesik.py` ve `ek.py --rebuild` kullanılır. Bu kullanım yerel kopyadaki sonuç dosyalarını günceller.

## Deney haritası

[Deney planı](PLAN.md) başlangıç karşılaştırmalarını ve sonradan eklenen doğrulamayı ayırır.

| Tur | Soru | Kod ve sonuç |
|---|---|---|
| T01 | İlk kabul kararları yeniden üretilebiliyor mu? | [Veri üretimi](veri.py) · [Sayımlar](out/t01.json) |
| T02–03 | Önceki güven puanı ve yeni eylemler hatayı ne kadar iyi ayırıyor? | [Yöntem](hata.md) · [Kod](hata.py) · [Sonuç](out/hata.json) |
| T04 ve T07 | Saklanan yanlış bir bit nasıl düzeltilir? | [Yöntem](icerik.md) · [Kod](icerik.py) · [Sonuç](out/icerik.json) |
| T05–06 | Gecikmiş veya kopyalanmış bir sonuç hangi eyleme ait? | [Yöntem](gecikme.md) · [Kod](gecikme.py) · [Sonuç](out/gecikme.json) |
| T08–09 | Birleşik düzeltme sağlam kayıtları koruyor mu? | [Kod](birlesik.py) · [Sonuç ve ilk 12 grup](out/birlesik.json) |
| T10 | Daha az eylemle kayıplar sınırlanabilir mi? | [Ek sınama](ek.py) · [Ayrı 12 grup](out/ek.json) |

## Sayım ve sınırlar

A eski olay, B sonradan kaydedilen olaydır. Eylemin ihtiyaçla uyumlu yöndeki ortalama etkisi yararlı dünyada +1, rastlantısal dünyada 0’dır. İlk durumda her kabul edilmiş B için etki beklentisi 1’dir. Etkiyi düzeltmek bu değeri 0’a çevirmektir. Ters yönde güncelleme veya zamanla değişen bir dünya burada sınanmadı. Her kayıt 8 bayt A, 8 bayt B ve 1 bayt etki beklentisinden oluşur. Güven puanı, model parametreleri ve ara gözlemler bu boyuta dahil değildir.

Bir kayıt ancak hem beklenti hem 64 bit doğruysa tam doğrudur. Son hata, başlangıç hatalarından tam düzeltilenleri çıkarıp bozulan sağlam kayıtları ekleyerek bulunur. Bir alarm tek başına onarım sayılmaz.

Yararlı, ortak arızalı ve rastlantısal dünyalar aynı 1.024 başlangıcı paylaşır. Ana grupta bu dünyalardan 866, 41 ve 14 kalıcı kayıt gelir. Toplam 921 kayıt 866 farklı başlangıca aittir. Eşleştirilmiş dünyalarda yeni eylemlerin rastgele çekilişleri ortak, içerik ölçümlerinin gürültüsü her satır için ayrıdır. Birleşik deney, aynı olaya yeniden erişilebildiğini ve her sonucun doğru eyleme bağlandığını varsayar. Gecikme deneyi bu varsayımı ayrıca inceler. Sonuçlar bu yapay ortamla sınırlıdır.

Etki ağının girdileri önceki onay puanı, yeni sonuçların ortalaması, standart sapması, en düşük değeri ve negatif sonuç oranıdır. Gerçek yarar ve doğru bitler karar sırasında modele verilmez. Eğitim ve ayardaki hedefler ayrı 64 takip eyleminden üretilir. Gecikme deneyindeki basit ortalama kontrolü eşiğini hesaplarken yalnız ayar grubunun gerçek yararlılığını kullanır. Bitlerin oylanması ve kopya denetimi elle belirlenmiş kurallardır.

## Sonuç alanları

| Alan | Anlamı |
|---|---|
| `bad0`, `bad1` | İlk ve son hata sayısı |
| `noticed`, `false_alarm` | Başlangıçta yanlış veya sağlam olup ilk alarmı alan kayıtlar |
| `fix`, `loss` | Tam düzeltilen ve bozulan kayıtlar |
| `missed` | Başlangıçtan kalan hatalar |
| `effect_fixed`, `content_fixed` | Etki ve içerik onarımları. Bu iki sayı aynı anıyı içerebilir. |
| `actions`, `bit_reads` | Eylem ve 64 bitlik okuma sayısı |
| `mse_before`, `mse_after` | Karardan sonraki ayrı 32 sonuç üzerinde ortalama kare hata |

Birleşik sonuçlarda `group` ana, ikinci ve yeni kontrol gruplarını, `validation` ilk 12 grubu gösterir. Ek sonuçlarda `groups` başka 12 grubu içerir. Her dosyanın `pool` bölümü yalnız o dosyadaki 12 grubu toplar. Ek dosyada `8` seçici 8 → 16, `ag8_8` iki ayrı alarm, `tek16_kati` tüm kayıtlarda 16 eylem ve 0,5 eşik, `ortak` iki pakette ortak sapma, `yakin` ise küçük gürültülü bir kopya anlamına gelir.
