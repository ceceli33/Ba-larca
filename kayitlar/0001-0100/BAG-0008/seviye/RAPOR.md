# T02–03 · Doğru adres bulunduğu halde neden ret geldi?

**+2 dB koşulunda 240 eski sorgunun 236'sında son aday doğru adresti. Sistem bunların 185'ini reddetti ve 51'ini kabul etti.** Dört yanlış adayın tamamı reddedildi. Sonuçtaki düşüşün büyük kısmı, doğru adayın onay aşamasında elenmesinden kaynaklanıyor.

Aynı sorguları olağan durumla eşleştirdiğimizde önceden doğru kabul edilen 236 kaydın 186'sı kaybedildi. Bunların 183'ünde en üstteki adres hâlâ doğruydu, üçünde adres değişti. Daha önce kabul edilmeyen bir doğru kayıt da kazanıldı. Böylece 236 − 186 + 1 = 51. Bu sayım karar aşamasındaki sorunu gösteriyor. Hangi tek nöronun sorumlu olduğunu belirlemiyor.

## T02 · Donmuş öğrencinin tanısı

BAG-0007'nin kayıtlı 3.216 bayt öğrenci ve eşik dosyası, 920 bayt eylem ağı ve 80 × 16 bayt arşivi kullanıldı. İlk karar için adres veya ret seçilebilir. En çok 120 sorguda ikinci ölçüm istenir. İki ölçüm birleştirilirse son karar adres puanının kayıtlı eşiği geçmesine bağlıdır. +2 dB'de 115 kez yeni bilgi istendi. İlk gözlemde 236 doğru adaydan 50'si kabul edilmişti. İkinci okumalar toplamda üç yanlışı düzeltti ve bir doğruyu bozdu. Doğru eski kabulü yalnız bir arttı.

Aşağıdaki adres, son aşamada ret uygulanmadan önceki en yüksek puanlı aday. İkinci gözlem istenmeyenlerde bu ilk adaydır. Her satır aynı 80 eski ve 80 yeni kaydın üç gürültü koşulundaki kararlarından oluşur. Temiz sütunu ayrıca 80 temiz eski sorguda doğru kabul sayısıdır. Bu tabloda temiz yeni sorguların hiçbirine yanlış kabul gelmedi.

| Bozulma | Doğru adres / 240 | Kabul | Ret | Yanlış adres kabulü | Yanlış yeni / 240 | Toplam / 480 | Temiz / 80 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Olağan | 239 | 236 | 3 | 1 | 3 | 473 | 80 |
| +2 dB | 236 | 51 | 189 | 0 | 1 | 290 | 6 |
| −2 dB | 231 | 54 | 186 | 0 | 0 | 294 | 7 |
| +5 dB | 153 | 1 | 239 | 0 | 0 | 241 | 0 |
| −5 dB | 105 | 0 | 240 | 0 | 0 | 240 | 0 |
| Değişken ±6 dB | 199 | 67 | 173 | 0 | 0 | 307 | 18 |
| Alttan üste −3 → +3 dB | 220 | 38 | 202 | 0 | 1 | 277 | 8 |
| Alttan üste +3 → −3 dB | 224 | 37 | 203 | 0 | 1 | 276 | 5 |
| Önceki zaman diliminden %25 | 221 | 71 | 163 | 6 | 2 | 309 | 4 |
| Sonrakinden %15 ve +0,8 dB | 222 | 66 | 170 | 4 | 2 | 304 | 11 |

### Kazanç nerede eklendi?

Kaynak ölçüm kodunda dalga önce kendi etkin genliğine bölünür. Eşitlemeden önce tüm örnekleri aynı pozitif katsayıyla çarpmak, kırpılma ve yuvarlama yoksa bu bölme sırasında giderilir. BAG-0007'nin +2 dB kontrolü ise karışımdan **sonra** tüm logaritmik enerji hücrelerine aynı farkı ekledi. Ses ve parazit birlikte yükseldi. Bunların birbirine göre gücü değişmedi. Sadece konuşmayı yükseltip paraziti sabit tutmak başka bir deney olur.

Ayrı doğrulamada yapay dalga, sabit gürültü çekilişi ve özgün ölçüm kodu kullanıldı. Ham dalgayı eşitlemeden önce +2 dB artırınca ölçü farkı sıfırdı. Eşitlenmiş ve gürültü eklenmiş karışımı artırınca hücre farkları 1,999970 ile 2,000013 dB arasında kaldı. Gerçek seslerin sınaması önceki ölçü tablolarında yapıldı.

## T03 · Tek düzey seçmek ve sese göre düzey seçmek

Geçmişteki 320 ayrı sesin temiz ve altı gürültülü ölçümü, toplam 2.240 örnek. Her sorgunun sekiz frekans bandında ortalamaları genel ortalamadan çıkarıp zamansal standart sapmayı, ortalamadan en düşük ve en yüksek düzeylere farkları aldık. Bu 32 değer ortak bir kazanç eklenince değişmez. Standartlaştırılmış ölçülerde 47 merkez k-ortalamalar ile öğrenildi. Her merkez, grubun logaritmik toplam gücünün ortancasını taşır. Yeni sorgu kendi en yakın merkezinin toplam gücüne getirilir. Temiz eşe, doğru adrese, parazit adına ve gerçek kazanca bakılmadı.

| Yöntem, +2 dB | Doğru eski | Yanlış yeni | Yanlış adres | Ret | Toplam | Ters toplam | Temiz doğru |
|---|---:|---:|---:|---:|---:|---:|---:|
| Eski okuyucu | 51 | 1 | 0 | 189 | 290 | 287 | 6 |
| Her şeyi aynı ortancaya getir | 237 | 3 | 1 | 2 | 474 | 467 | 0 |
| Sorguya göre 47 profilden seç | 237 | 3 | 1 | 2 | 474 | 467 | 80 |
| Düzey ve eğimi profille kestir | 181 | 3 | 0 | 59 | 418 | 419 | 33 |

Tek ortanca, gürültülü ölçüler çoğunlukta olduğu için temiz sorguları aşırı yükseltti. Profil seçimi temiz sorgularda 80 doğru ve sıfır yanlış yeni kabulü korudu. Olağan, ±2, ±5 ve sorgu başına rastgele −6 ile +6 dB için profil uygulanmış gürültülü kararlar birebir eşleşti. Bu ortak kazancı ölçülerden matematiksel olarak çıkarmanın sonucu. Farklı kaynaklardan yeni kanıt sayılmaz. Ters arşivde 232 doğru eski ve 5 yanlış yeni görüldü. Olağan ters arşivde düzeltmesiz okuyucu 234 doğru eski ve 5 yanlış yeni vermişti.

Tablo 6.520 bayt ekler. 32 ölçek, 47 × 32 merkez değeri ve her merkez için düzey ve eğim float32 olarak tutulur. Düzey yönteminde son eğim sütunu kullanılmaz. Her sorgu için 47 merkeze uzaklık karşılaştırılır. Betik tüm grubu birlikte işler. Geçici diziler, Python ve işlem süresi bu bayt hesabına dahil değil. Cihaz pil ömrü ölçülmedi.

### Sınırlar ve ek tarama

47 profille düzey düzeltme, yükselen ve düşen eğimde yalnız 32 ve 97, %25 zaman karışımında 73 doğru eski kabulü verdi. Eğimi geçmiş profilden ayrıca kestirmek iki yönde de 181 doğruya ulaştı ama olağan gürültülü sorguları da 181'e düşürdü.

İlk sonuçlardan sonra, geçmişteki profil eğimlerinin standart sapmasını (4,886 dB) kullanarak iki uç arasında eşit aralıklı 11 düzeltme taradık. Her seçenekte düzey profilini uygulayıp 80 arşiv adayından en yüksek log oranını veren düzeltmeyi aldık. Ek fiziksel okuma istenmedi. Aynı ölçü 11 kez daha puanlandı.

| Tarama | Doğru eski | Yanlış yeni | Yanlış adres | Ret | Toplam | Ters toplam |
|---|---:|---:|---:|---:|---:|---:|
| Olağan | 238 | 8 | 1 | 1 | 470 | 462 |
| Yükselen eğim | 238 | 6 | 1 | 1 | 472 | 464 |
| Düşen eğim | 239 | 7 | 1 | 0 | 472 | 462 |

Her üçünde de ana temiz arşivde 80 doğru eski ve sıfır yanlış yeni. Arşive en iyi uyan düzeltmeyi aramak olağan koşulda üç yanlış yeni kabulünü sekize çıkardı. Bu nedenle tarama, maliyeti ve yanlış eşleşmeleri bağımsız bir grupta denetlenmesi gereken bir ek bulgu.

[Plan](PLAN.md) · [Kod](deney.py) · [İlk ve son sayımlar](sonuc.json) · [Ölçüm yöntemi](../onceki/kaynak/karar/hazirla.py) · [Veri notu](../onceki/kaynak/veri/VERI.md)

Çalıştırmak için [ana kılavuzdaki](../README.md) `tekrarla.py` komutunu kullanın. Gerekli ölçümleri ve modelleri bu betik üretir.
