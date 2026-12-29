# T01 ve T09–10 · Gürültü kararı, 16 bayt ve seçici ek ölçüm

**Sonuç.** Eşit güçte üç ayrı paraziti birlikte değerlendirdiğimizde öğrenen ağ 240 eski sesin 191'ini ilk sıraya koydu. Yalnız 93'ünü doğru diye kabul etti. 240 yeni sesin 11'ini eski sandı. Belirlediğimiz 192 doğru kabul ve en çok 12 yanlış yeni kabulü hedefinin ilk koşulunu karşılayamadık. Ek ölçüm isteyen ağ da toplam doğru karar sayısını yükseltmedi. Eski okuyucu değişmedi.

[Ön plan](../PLAN.md) · [Kaynak veriler](../veri/VERI.md) · [Ana deney](deney.py) · [Sayımlar](sonuc.json) · [Seçim kontrolü](secim.py) · [Ayrı denetim sonuçları](secim.json)

## T01 · Kayıt doğrulaması

Geçen çalışmadan yalnızca 16 baytlık alan hedefini ve küçük ağın eğitim yöntemini aldık. Bu turda tüm 16 bayt ses için kullanılıyor. 8 kHz tek kanallı seslerin kök ortalama kare genliği eşitlendi. 200 örneklik Hann penceresi, 80 örnek adım, 256 noktalı Fourier dönüşümü. 0, 180, 400, 700, 1.050, 1.500, 2.100, 3.000 ve 4.000 Hz kenarlarıyla sekiz bant var. Her birinde sekiz zaman diliminin logaritmik enerjisi hesaplandı. Normalleştirmede birbirine eşlenmiş temiz ses veya gürültünün ne olduğu kullanılmadı. Gürültüyü istenen güçle eklemek için özgün dalga kullanıldı.

Arşivde her kanalın ortalaması çıkarıldı, standart sapmasına bölündü. −0,8, 0 ve 0,8 sınırlarıyla her değer iki bit. Baytlara gerçekten yazılıp açıldı. 80 ayrı 16 baytlık iz, 1.280 bayt. Açılan dizinin her kanalında yeniden ortalama çıkarılıp birim uzunluğa getirildi. Sürekli sorgu zaman profili de aynı şekilde ölçeklendi. Arşivde tutulan sayılar sorguda mevcut olan daha hassas işlem ölçüleriyle aynı şey değil. Kayıt süresi veya dosya adı puana girmez. Eski sorgu temiz kaydın aynı süre ve zaman yapısındaki bozulmuş sürümüdür. Eşleşme her zaman 80 aday arasındadır.

Önceki serilerin 480 özgün sesine ek olarak 160 yeni ses geldi. Kaynaklar ve daha önceki deneylerle ilişkileri veri notunda. Son grubun sekizli dizilerinde ilk dört kayıt eski, son dördü yeni. Arşiv ve sorgu sırası karıştırıldı. Adres sırasını tersine çevirme kontrolü de yapıldı. Kayıt rolleri çevrildiğinde eşikler sabit. Bu karşılaştırma aynı seslerin ikinci kullanımıdır.

## T09 · Ortak karar

Her sorguya üç farklı parazit eklendi. Birincisinde 35–105 ve 3.400–3.900 Hz aralıkları birlikte kullanıldı. İki aralığa aynı beyaz gürültü dizisinden düşen katsayılar tutuldu, birlikte normalleştirildi. T02'nin iki uç bileşenini ayrı ayrı eşitlemesinden farklı bir karışım. İkincisinde 500–2.200 Hz aralığı, üçüncüsünde beyaz gürültü var. Her koşulda ses ve toplam parazit eşit güçte. 80 eski ve 80 yeni ses üçer kere gösterildi. Toplam 480 karar, 160 farklı özgün kayıt.

- Tüm kanallar, sekiz ayrı kosinüs puanının ortalamasını kullanır. Sabit bant kuralı ilk ve son kanalı dışarıda bırakır. Bu sonradan okuma, ham sesi süzmekten farklı.
- Değişken ağırlık, her kanalın puanını sorgudaki zaman boyunca logaritmik enerji değişiminin standart sapmasıyla ağırlıklandırır.
- Öğrenen ağ sekiz kanal benzerliği, sekiz zaman değişimi ölçüsü ve bunların sekiz çarpımını alır. 24 giriş, sekiz tanh birimi ve bir lojistik çıktı vardır. Eğitimde ilk gruptaki iki ölçümde doğru eski adresler ve her sorgunun üç kuralla seçilen en güçlü yanlış adayları gösterildi. 480 olumlu örnek, tekrarlar dahil 2.880 olumsuz örnek. Her iki ağda 45 geçiş, Adam, 0,006 öğrenme oranı kullanıldı. Giriş ölçekleri kendi eğitim grubundan. Karıştırma kontrolünde yalnız geçmiş doğru ve yanlış hedeflerin sırası karıştırıldı.
- Eşik grubundaki 240 yeni seste 13. yüksek puanı aşmak gerekiyor. Temiz sesler eşik grubundaki bu karara dahil edilmedi. Son karar adresin doğru olması ve kabul, yahut yeni kaydın reddi. Başarılı eski adres ilk aday için de ayrıca sayıldı.

| Yöntem | İlk doğru | Doğru kabul | Eski yanlış adres | Eski ret | Yeniye yanlış | Doğru / 480 | Ters grup doğru |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tümü | 155 | 28 | 1 | 211 | 11 | 257 | 258 |
| 180–3.000 Hz | 147 | 80 | 0 | 160 | 8 | 312 | 306 |
| Değişken ağırlık | 201 | 83 | 0 | 157 | 7 | 316 | 317 |
| Öğrenen ağ | 191 | 93 | 2 | 145 | 11 | 322 | 329 |
| Hedefler karışık | 38 | 0 | 9 | 231 | 7 | 233 | 228 |

Her şeyi reddetmek 240 doğru eder. İlk aday ve kayıt reddi birlikte okunmalı. Ana öğrenen ağ tek bir başlangıçta değişken ağırlıktan altı fazla doğru verdi. Bu sonuç güvenilir bir genel üstünlük iddiasına yetmez.

| Öğrenen ağ | Doğru kabul / 80 | Yeniye yanlış / 80 | Toplam doğru / 160 |
|---|---:|---:|---:|
| Uçlar | 47 | 0 | 127 |
| Orta | 46 | 7 | 119 |
| Beyaz | 0 | 4 | 76 |
| Temiz, ayrı kontrol | 80 | 50 | 110 |

Temiz koşulda 50 yanlış yeni kabulü özellikle önemlidir. Ağ gürültülü sorguların puan dağılımına alışmış olabilir. Nedeni ayırmak için temiz ve gürültülü eğitim kollarını karşılaştırmak gerekir. Bu haliyle kalıcı kayıt açma yetkisi verilmemeli.

## T10 · İkinci ölçüm başka bir bilgi getiriyor mu?

Aynı dijital dalgaya aynı türde bağımsız gürültü ekleyerek ikinci bir ölçüm oluşturduk. Bu, kişinin rakamı tekrar söylemesiyle aynı değildir. İki kanaldaki aday puanları ortalanır, aynı karar eşiği kullanılır. Bütün gruptan 120 sorgu seçilir. Seçimde ikinci kanalın bilgisi yok. Kura beklentisi, ilk başarının dörtte üçü ve her zaman ikinci ölçümle başarının dörtte birinin toplamı.

Adayları puanlayan ağ ilk 160 sesle eğitildi. İkinci grupta bir ölçümle ve iki ölçümle doğru karar farkı geçmiş sonuçlardan elde edildi. −1, 0, 1 farkları sırasıyla 0, 0,5, 1 hedeflerine çevrildi. Fayda ağı ilk ölçümden birinci puanı, rakiple farkı, ikinci puanı, kabul sınırına uzaklığı, birincinin sekiz kanal benzerliğini ve sekiz değişkenlik ölçüsünü görür. Aday ve fayda ağının geçmiş eğitimi için etiket kullanılır. Etiketler son grupta seçim girdisi değildir.

| Öğrenen eşleyiciyle | Ek ölçüm | Düzelen | Bozulan | Doğru / 480 |
|---|---:|---:|---:|---:|
| Yalnız ilk ölçüm | 0 | 0 | 0 | 322 |
| Aynı ölçümü yinele | 0 yeni | 0 | 0 | 322 |
| Kura beklentisi | 120 | — | — | 322,5 |
| En yakın iki aday | 120 | 0 | 0 | 322 |
| Ek yararı tahmin et | 120 | 1 | 1 | 322 |
| Karar eşiğine yakın | 120 | 9 | 7 | 324 |
| Her zaman ikinci kanal | 480 | 9 | 7 | 324 |

Ek bilgiye kimin ihtiyacı olduğunu doğru sonucu bilerek seçebilseydik üst sınır 331 olurdu. Eşiğe yakınlıkta doğru eski kabulü 93'ten 92'ye indi, yeniye yanlış 11'den 8'e düştü. Öğrenilen seçimde adres rolleri ters çevrilince 329'dan 334'e çıktı. Aynı beş başlangıç çiftinde seçimin tek ölçüme etkisi 0, −3, +4, +2, −1. Sonuç tutarlı bir artış göstermiyor.

**Bağımsız okuma.** Ayrı betik tek kanalla karar sırasını sabitledikten sonra her politikanın yalnız seçtiği 120 ek sorgusunu sayısal olarak açtı. Ana ve ters grup sayımları tuttu. Eğitim kodu ortak, seçim ve puan sayımları ayrı. Bütün sesleri önce sıralamak gerekiyor. Telefon bataryası, gecikme veya kayıt sensörünün gerçek maliyeti ölçülmedi.

Ana eşleyici 209 sayı ve 48 ölçekleme parametresi, fayda ağı 177 sayı ve 40 ölçekleme parametresi kullanır. Toplam 474 sayı float64 ile 3.792 bayt. Eşik, geçici aday dizileri, sorgu ve işlem ortamı ayrıca yer tutar. Geliştirme sırasında tüm 80 adayın puanlanması nedeniyle maliyet arşiv büyüklüğüyle artar. Bu küçük deney uzun süreli bir cihaz testi değildir.
