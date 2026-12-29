# Bağlarca • BAG-0010

29 Aralık 2026 · Güven mekanizması ve anıların doğrulanması · 10 tur · 3 uzman ajan · CPU

[Deney planı](PLAN.md) · [Ses kaynakları ve lisans](veri/VERI.md)

**Karar.** Hız ve perde birlikte değiştiğinde, seçilen adrese ne kadar güvenileceğini yeniden öğrenmek büyük yarar sağladı. Olağan hızdaki toplam doğruluk ise önceki tek ölçüme göre her iki arşiv yönünde de geriledi. BAG-0009 korundu. Yeni yöntem ayrı bir deney olarak hazırlandı. Kalıcı yazmayı bir sonuç ölçümüne bağlama deneyi ayrı bir yapay ortamda yapıldı.

## Deneyi yeniden çalıştırma

Bu klasördeki [tekrar betiği](tekrarla.py), gereken önceki ağları da yeniden eğitir. Başka bir Bağlarca sürümü indirmeniz gerekmez. Deney ortamı Linux, Python 3.12.16, NumPy 2.3.5 ve SciPy 1.17.0. GPU ve mikrofon kullanılmaz.

```sh
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py --is 2
```

[Free Spoken Digit Dataset v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) kayıtları ilk çalıştırmada otomatik indirilip yerel önbellekte tutulur. Özgün sesler elinizdeyse klasör yolunu belirterek çevrimdışı çalıştırabilirsiniz.

```sh
FSDD_RECORDINGS=/yol/recordings python3 -B tekrarla.py --is 1
```

Betik geçici bir çalışma kopyasında 50 ölçüm tablosu ve 8 model dosyası üretir. [Ölçüm özetleri](olcum_ozetleri.json) her dizinin adını, sayı türünü, boyutlarını ve değerlerini kapsar. Model baytlarının SHA-256 özetleriyle birlikte doğrulanırlar. BAG-0010 için 12 JSON çıktısı kayıtlı dosyalarla bayt düzeyinde karşılaştırılır. Önceki sürümlerden bu deneyde gereken adımlar da çalışır. Kurulu matematik kitaplıkları ve işlemci mimarisi son basamakları etkileyebilir.

`--is 1` aynı anda tek işlem yürütür. `--hizli` ölçümleri ve modelleri üretip örnek okumaları kontrol ettikten sonra durur. Hazır ses, ölçüm dizisi veya eğitilmiş ağırlık dosyası dağıtılmaz. Alt dizinlerdeki deneyleri gerekli girdileriyle birlikte başlatan giriş noktası `tekrarla.py` dosyasıdır. Doğrulamaların çalışması için Python’u `-O` seçeneği olmadan kullanın.

Örnek okuma 6. grupta hız ve perde birlikte değiştiğinde 397/480, seçici ikinci ölçümle 404/480 doğru karar veriyor. Tam tekrarda 7. grubun aynı koşuldaki 370 ve 372 doğru kararı da kontrol ediliyor.

## Deney haritası

| Tur | Kaynak |
|---|---|
| T01 | [Önceki sürüm](onceki/README.md) ile 449 ve 440 doğrulandı. [320 yeni kayıt](veri/VERI.md) 1.600 eski kayıttan ayrıldı. |
| T02–04 | [Güven, olasılık ve eşik](guven/RAPOR.md). Yalnız eşiği düşürme, aynı adrese yeni güven, yeniden sıralama. |
| T05–06 | [İkinci gözlem denetimi](kanit/RAPOR.md). Önceki seçici dinleyici ile kopya, ortak parazit, bağımsız parazit ve yanlış söyleyiş. |
| T07–08 | [Kalıcı kayıt ve geri alma](ani/RAPOR.md). Gerçekleşen eylemin sonucunu farklı yoldan izleme. |
| T09 | [Ortak karar](ortak.py), [ayar](ayar.json), [ilk kabulün de sorgulanması](cift.py), [ek ayar](cift.json). |
| T10 | [Sınama](final_test.py), [6 ana](son/6_main.json), [6 ters](son/6_reverse.json), [7 ana](son/7_main.json), [7 ters](son/7_reverse.json), [önceki 5 ana](son/5_main.json), [ek parazit kontrolü](son/ara.json). |

## T09 • Onayı ne zaman istemeli?

Önce aday doğruluğu 0,618956 üstünde ise kabul edilir. Geçmiş 2. grupta normal ve hız koşullarının iki yönü üzerinden yalnızca alt istek eşiği ve birleşik puan sınırı seçildi. İlk puan 0,55’ten büyük fakat kabul sınırını geçmiyorsa yeni gözlem istenir. Geçerlilik ağı tekrarı uygun bulmalı, iki gözlem aynı adayı öne çıkarmalı ve iki logit toplamı 0,25'i geçmelidir. Örtüşen gözlemler nedeniyle bu toplam bir olasılık olarak yorumlanmıyor. T09'da ilk kabul korunuyor. İkinci ölçüm olmadan ilk karar geçerli. Gözlem maliyeti, doğru karar artışı eksi 0,05 × ek istek sayısı. Bu katsayı enerji ölçümü değildir.

Ek denetimde kabul edilmiş ilk cevapları yeniden açmaya da izin verildi. Ayar aynı üst sınırı seçti. Tek bir ilk kabul bile tekrar sorgulanmadığından iki yolu ayrı başarılar olarak değerlendirmedik. Dosyalardaki combined asıl, additional ek kontroldür. 96 çağrı sınırı bir ayar kısıtıdır. Akışta sabit kota uygulanmıyor.

## T10 • Yeni sonuçlar

Her hücrede ilk sayı 240 eski sorguda doğru adres kabulü, ikinci sayı 240 yeni sorguda yanlış kabul. Önceki sütunu 0009'un hız değişimini inceleyen korumalı tek ölçümü. Önceki seçici ek dinleme ayrıca check altında. Tekrar sütunu farklı parazitte yeniden ölçülen aynı dalga içindir.

| Grup, koşul | Önceki | Sadece eşiği düşür | Eski adrese yeni güven | Yeni sıralama ve güven | Tekrarla doğrula |
|---|---:|---:|---:|---:|---:|
| 6 olağan | 206 / 6 | 221 / 59 | 199 / 8 | 201 / 6 | 204 / 6 |
| 6 hız | 84 / 4 | 191 / 50 | 158 / 3 | 160 / 3 | 167 / 3 |
| 7 olağan | 190 / 5 | 218 / 90 | 189 / 10 | 192 / 11 | 193 / 13 |
| 7 hız | 79 / 7 | 173 / 86 | 136 / 8 | 138 / 8 | 140 / 8 |
| 6 olağan ters | 198 / 6 | 216 / 54 | 192 / 5 | 193 / 6 | 194 / 6 |
| 6 hız ters | 88 / 5 | 175 / 56 | 142 / 2 | 146 / 2 | 154 / 2 |
| 7 olağan ters | 203 / 6 | 225 / 78 | 196 / 7 | 195 / 8 | 199 / 8 |
| 7 hız ters | 84 / 5 | 192 / 84 | 145 / 6 | 144 / 4 | 150 / 4 |

Tekrarla doğrulamada ana 6 hızda 10 istekten yedisi, 7 hızda 10 istekten ikisi doğru kayıt ekledi. Yeni sorgu hataları sırasıyla üç ve sekizde kaldı. Dört hız sınamasında da 192 doğru eski hedefi kaçtı. 7 olağanda tekrar iki yeni hata ekleyerek 12 sınırını aştı. Temiz seste dört yönde eski adresler 80/80 doğru bulundu. Yeni ses hataları 6 ana/ters 1/0, 7 ana/ters 5/3. 7 ana temiz hata üst sınırı 4'ü geçti.

**Kalibrasyon.** İlk adayın doğru olma olasılığındaki kare hata ortalaması (Brier) hız değişiminde 6 ana grupta önceki 0,0767, aynı adrese yeni güven 0,0563, yeniden sıralanmış aday 0,0646 oldu. 7 ana grupta 0,1041, 0,0723 ve 0,0982. Aday değişince tahmin edilen doğruluk olayı da değişir. İki grupta yeni sıralama ikişer ek doğru kabul verdi. Ters 6 hızda yeni sıralamanın Brier kaybı 0,0851'den 0,0884'e çıktı. Güven puanı her yönde iyileşmedi. matched alanında eşlenmiş toplam doğru farkının 3.000 çekimde %2,5 ve %97,5 noktaları var. Üç parazitte aynı kaydın kararları birlikte çekilir, galeri ve kişiler sabit kalır.

**Ek gözlemin güvenilirliği.** T05–06 kolunda iki ana grubun önceki 53 + 71 isteğinden bağımsız parazit olduğunda 123'ü, katsayısı 0,9 olan ortak parazitte sıfırı, kopyada sıfırı ve farklı söyleyişte dördü geçti. Son dört geçiş ilk kararı değiştirmedi. T10 sonrası aynı 124 istek üzerinde ortak katsayı 0,6 iken aynı pencerede 113'ü, 0,75 iken biri geçti. Pencere 16 ms kayınca bu sayılar 118 ve 11. Doğrulama ortak gürültünün her düzeyinde güvenilir bir bağımsızlık ölçüsü değildir.

**Ayrı bellek simülasyonu.** Denetim, iki ölçerin ortak kusurunda 877 yanlış kaydı 41'e düşürdü. Doğru kayıt 874'ten 863'e indi. Gecikmeli sonuç da aynı yanılgıyı taşıyınca 866 yanlış kayıt oluştu. Doğrulama, yararlı ve yanıltıcı ortamların gözlemleri ayrıştığında işe yaradı. Bir ses kaydının kalıcılaşması burada test edilmedi.
