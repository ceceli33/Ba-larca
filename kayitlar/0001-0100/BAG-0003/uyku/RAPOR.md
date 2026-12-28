# DK3-T06 ve T07 · Hangi eski bağ uyandırılmalı?

**Karar.** Bütün eşlemeler birlikte geri geliyorsa bir grubu aynı anda etkinleştirmek hızlı. Yalnız bazı eşlemeler değiştiğinde eski grubu bütünüyle devreye almak doğru bağları da bozdu. İlgili bağlantıları tek tek güncellemek bu zararın çoğunu önledi. Yerel arşivin ayrıca sağladığı kazanç daha küçük.

## Ağ neyi kendisi öğrendi?

Her başlangıçta 16 ışık deseni ve 16 ses için rastgele, birbirinden ayrı 32 işaretlik örnekler ürettik. Simgeleri duyular arasında bağlayan ilk ilişki rastgele bir bire bir eşleme. Öğrenciye doğru işaret dizisi, sınıf numarası, ilişki tablosu, geçiş zamanı veya görev kimliği gitmedi.

- Görmede gürültü eklenen 16 × 32 gri kareden 32 bölgenin ortalaması çıkarılıyor. İşitmede 16 kHz'deki 64 ms'lik tek kanallı PCM16 dalgasından 32 frekansın genliği ölçülüyor. Sabit eşiklerle artı ve eksi işaretlere dönüşüyorlar. Üreteç ile ön uç aynı ızgara ve frekansları kullanıyor. Bu, tanımayı kolaylaştırıyor.
- Her duyuda 16 yarışan nöron var. Her biri 32 tamsayı ağırlık taşıyor. Girişle en yakın ağırlık işareti örüntüsü yarışı kazanıyor. Eşit en iyi yanıtta seçim yok. Beşten fazla işaret farklıysa öğrenme sırasında boş bir nöron açılabilir. Kazanan nöronun ağırlıklarına giriş ekleniyor ve değerler −31 ile 31 arasında tutuluyor.
- İki duyunun aynı anda etkinleşen nöronları arasındaki ağırlık artırılıyor. Sorguda yalnız bir duyu sunuluyor. En güçlü eşsiz bağlantıdan diğer duyunun öğrenilmiş ağırlık işaretleri okunuyor. Başarı için eksik duyunun **32 işaretinin tamamı** gürültüsüz hedefle eşit olmalı. Bu hedef yalnız puan hesaplanırken kullanılıyor. Geri çağrılan şey bir duyusal özet. Ses dalgası veya resmi aslına uygun üretme sınanmadı.
- Eşli gözlemleri zaman bakımından birlikte sunuyoruz. Bir adımın sorgularına yanıt verildikten sonra bağımsız çekilen yeni bir çiftle öğrenme yapılıyor. Sorgunun cevabı gösterilmiyor. Ek çift bazen tesadüfen aynı olaya ait olabilir. Yalnızca eşli gözlemler ağırlıkları değiştiriyor.

## DK3-T06 · Bir duyudan diğerini bulma

Her akışta A ilişkisi 124–160 gözlem, sonra tüm eşlemelerin değiştiği B ilişkisi 124–160 gözlem sürüyor. Son bölümde A geri dönüyor. Her yönde sekiz başlangıç × 128 sorgu var. Başlangıçları birer bağımsız birim olarak değerlendirmek gerekir. İlk iki bölüm öğrenme dönemleri. Son bölümün ilk sorgusu dahil bütün kararlar paydada. Her yönde ayrıca 1.024 bağımsız yeni ve 1.024 çok benzer yeni ipucu verildi.

| Üç çelişki bekleyen ağ | Doğru | Yanlış | Ret | Bağımsız yeniye hatalı yanıt | Tek işareti farklı yeniye hatalı yanıt |
|---|---:|---:|---:|---:|---:|
| Görüntü → ses | 1.000 | 24 | 0 | 0 | 1.024 |
| Ses → görüntü | 1.000 | 24 | 0 | 2 | 1.024 |

**Olağan koşulda %90 doğru ve en fazla %5 hatalı yeni kabulü sağlandı.** Eski bir örneğin tek bir işaretini değiştirip bunu yeni olay olarak tanımlarsak bütün yakın örnekler eski sayıldı. Bu yapay kural, küçük farkın anlamı değiştirdiği bir sınırı gösteriyor. Sorguda hiç fark kabul etmeyen kopya yakın hataları 7 ve 6'ya indirdi. Ancak doğru sayıları 722 ve 811'e düştü. Gürültüyü tolere etmekle gerçek bir değişikliği fark etmek arasında hâlâ açık bir sorun var.

## DK3-T07 · Değişimi anlayıp geri dönme

Etkin tabloda aynı ucu başka yere bağlamışsak yeni çift çelişki sayılıyor. Üç ardışık çelişkinin çoğu bekleyen tablodaki bağları destekliyorsa o tablo açılıyor. Destek yetersizse ikinci tablo temizlenip son gözlemlerden yeni bir ilişki öğreniliyor. Arşiv okuması kapalı kopyada her geçişte diğer tablo temizleniyor. Tek kanıt kopyası ilk çelişkide aynı sınamayı yapıyor. Bu kurallar tasarımcı tarafından verildi. Bağlantılar ile ağırlıklar birlikte görülme geçmişinden öğrenildi.

| A → B → A, yön başına 1.024 sorgu | Görüntü → ses, doğru / yanlış / ret | Ses → görüntü, doğru / yanlış / ret |
|---|---:|---:|
| Üç kanıt, grup seçimi | 1.000 / 24 / 0 | 1.000 / 24 / 0 |
| Tek kanıt, grup seçimi | 1.016 / 8 / 0 | 1.016 / 8 / 0 |
| Aynı iki tablonun ağırlık toplamı | 750 / 222 / 52 | 736 / 219 / 69 |
| Arşiv okuması kapalı | 914 / 24 / 86 | 903 / 24 / 97 |
| Son ilişki üzerine yazar | 914 / 63 / 47 | 904 / 66 / 54 |

İki tabloyu toplayan kopyanın öğrenilmiş durumu seçici kopyayla bayt düzeyinde aynı. İlk 16 sorgudaki toplam 128 kararda üç kanıt kuralı her yönde 104, tek kanıt kuralı 120 doğru verdi. B aynen devam ettiğinde iki kural da 1.024 doğru yaptı. B geçerliyken araya iki yanıltıcı A çifti sokulursa tek kanıtla 16, üç kanıtla sıfır yanlış gerçekleşti. Altı yanıltıcı çiftte iki yöntem de 48 kez yanıldı.

**Sınır.** A geri geldiğinde yeni eşli gözlemleri tamamen kestik. Tek başına verilen duyunun dağılımı A ve B'de aynıydı. Bu yüzden etkin B ilişkisi sürdü ve üç kanıt kuralı iki yönde de 0/1.024 doğru yaptı. İpucu bildiği bir ilişkiyi çağırabilir. Hangi ilişkinin geçerli olduğunun tespiti için ayrıca bilgi gerekiyor. Eşli eğitim akışında ses sırasını karıştırınca doğru sayıları 38 ve 29'a düştü.

## Ek keşif · Yalnız etkilenen bağlantıları uyandırma

Ana sınamada 16 bağlantının sekizi değiştirildiğinde üç kanıt yöntemi 608 ve 582 doğru verirken üzerine yazma 976 ve 971 doğru verdi. Bu kaybı gördükten sonra yerel bir kopya hazırlayıp **farklı sekiz başlangıçta** bütün kıyasları yeniden yaptık.

Yerel yöntem her yeni çifti kaydederken yalnız aynı iki uçla çelişen bağları uyutuyor. Eski bir çifti tekrar görürse boşta bıraktığı komşulara bakıyor. Bir uyuyan bağ her iki uçta da tek serbest seçenekse onu da etkinleştiriyor. Bu çıkarım deneyde eşleşmelerin bire bir olduğu varsayımına dayanıyor. Birçok anlama karşılık gelen ses veya sözcüklere doğrudan genellenemez.

| Yeni grup, 1.024 sorgu/yön | Grup seçimi, üç kanıt | Yerel ek uyandırma kapalı | Yerel ek uyandırma açık |
|---|---:|---:|---:|
| Tam dönüş | 1.000 / 1.000 | 891 / 909 | 930 / 942 |
| Sekiz bağ değişiyor | 549 / 571 | 959 / 968 | 973 / 977 |
| B sürüyor | 1.024 / 1.024 | 1.024 / 1.024 | 1.024 / 1.024 |
| İki yanıltıcı çift | 1.024 / 1.024 | 977 / 994 | 998 / 1.006 |
| Altı yanıltıcı çift | 976 / 976 | 909 / 930 | 936 / 954 |
| Tümüyle yeni üçüncü eşleme | 889 / 894 | 891 / 896 | 891 / 896 |

Hücreler sırasıyla görüntüden ses ve sesten görüntü doğrularıdır. Sekiz değişiklikten yedisi A'daki eşe dönüyor, bir tanesi yeni. Yerel iki kopyada geçiş öncesi sekiz başlangıçta toplam 256 bağ var. Ek uyandırma kapalıyken tüm sayımlar üzerine yazmayla aynı. Ek uyandırmanın yarım değişimdeki katkısı 14 ve 9 doğru. Her yönde beş başlangıçta artış, üçünde eşitlik var. Tam dönüşte artış 39 ve 33. Her yönde sekiz başlangıcın tamamında artış var. Altı yanıltıcı çiftte ek uyandırma cevapsız sorguları azaltırken yanlışları da 36'dan 44'e ve 32'den 33'e çıkardı. Her durumda kazanan tek bir yöntem bulmadık.

## Maliyet ve tekrar

Bir duyunun işaretleri bit düzeyinde paketlenirse 4 bayt tutar. Sınama bu dizileri işlem sırasında 32 adet int8 olarak kullanıyor. Öğrenci durumunu gerçekten baytlara paketleyip yeniden açtık. 1.024 bayt yarışmalı nöron ağırlıkları, 32 bayt kullanım sayacı, 512 bayt iki bağlantı tablosu, 6 bayt bekleyen üç adres çifti ve 8 bayt başlık ile **1.582 bayt**. Bu bütçeyi tüm kopyalara ayırdık. Tek tablo kullanan kopyada ikinci tablonun alanı boş. Girdi üreticisi, program, geçici diziler, işletim sistemi ve işlem süresi buna dahil değildir. Sorgu için 16 × 32 işaret karşılaştırması ve 16 karşı aday değerlendirilir. Yerel yöntem bazı güncellemelerde tüm uyuyan tabloyu tarar.

[Deney kodu](deney.py) · [Tam sayımlar](sonuc.json). İlk inceleme 16101–16108, ana sonuç 16201–16208, ek yerel deney 16301–16308 tohumlarını kullanır. İlk incelemeden sonra kısmi değişim, karıştırma ve tam eşitlik denetimleri eklendi. Ana tablolarda `summary`, ek keşifte `local_test.summary` kullanıldı. `all` iki yönü sırayla tutar. Her başlangıcın ham sayıları `rows` altındadır. Aynı ortamda iki otomatik tekrar birebir eşleşti.

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

## Önceki çalışmalarla ilişki

- AVUL T61–T70'te eski önerinin kısa süreli okunması ve seçilmiş sonuca göre güveninin ayarlanması, [AVUL 5A](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/releases/tag/v1.0.0) deneylerindeki uyuyan ilişki araştırmasının devamıydı. Burada gözlenen çiftler kanıt sağlıyor. Ödülle güven eğitimi eklenmedi.
- [QHM 91–100](https://github.com/ceceli33/Qwen-H3-Memory-/blob/ee27e6b202656534ce92cb0937e4c4335ab0528e/arastirma/dusuk-maliyet-61-100/91-100/SONUC.md) yedek becerilerin kapasite sınırını gösterdi. Üçüncü eşlemeyi bu nedenle ayrıca ölçtük. [Dibekgöz 4L](https://github.com/ceceli33/Dibekgoz/blob/74ff209add0f13e34b4d9309d513c429daf6c45b/okul/006B/Ders4L_REV1_1/README.md) değişen komut ve hareket ilişkilerini deneyimle düzeltiyordu. Bu çalışmada da değişim sinyali dışarıdan verilmedi. Önceki modellerin ağırlıkları veya karar mekanizmaları taşınmadı.
- [Kosko'nun çift yönlü ilişkisel bellek çalışması](https://doi.org/10.1109/21.87054) ile [Heald, Lengyel ve Wolpert'in bağlam çıkarımı çalışması](https://www.nature.com/articles/s41586-021-04129-3) iki ayrı yöntem kaynağıdır. Buradaki sayılar kendi sentetik deneylerimize aittir. Bu mekanizma biyolojik hipokampüs modeli olarak doğrulanmadı.
