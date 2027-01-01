# Bağlarca 5 · Vektör biçimi ve veri akışı

[Özet ve çalıştırma](README.md) · [Şema](mimari.svg) · [Kaynak kodu](baglarca5.py)

## Aynı uzunluktaki iki farklı kayıt

| Özellik | Duyu paketi | Kavram satırı |
|---|---|---|
| Bellek biçimi | 28 adet uint8 | 28 adet int8 |
| İçerik | İlk 12 bayt görüntü, son 16 bayt ses | Öğrenilen 28 koordinat |
| Birim | Çok paketli bir girişin parçası | Bir kökün tek satırı |
| Sayıların kullanımı | Yüksek ve düşük dört bit ayrılır, 7,5 çıkarılır | Gerçek sayıya dönüştürülüp yön benzerliği ölçülür |

Kavram satırında başlık, sözcük, dilbilgisi etiketi veya denetim toplamı yoktur. İşaretlidir, bayt sırası her koordinatın bellekteki sırasıdır. Sözlüğün i. kökü için başlangıç konumu 28 × i, son konum 28 × i + 27’dir. Kök listesi ile matrisin satır sırası birlikte korunur. Bir koordinata sabit bir duygu ya da anlam atanmaz.

Ayrı Anlam Küpü D1 araştırmasında da 28 işaretli sayı bulunur. D1 sayıları okurken 0,02 ölçeği ve ayrı paylaşılan matrisler kullanır. Bağlarca 5 bu ölçeği kullanmaz. Bu iki dizinin aynı uzunlukta olması doğrudan değiştirilebilir oldukları anlamına gelmez.

## Eğitimde bir satır nasıl oluşur?

M05’te 30 adayın her biri 100 adım eğitildi. Özgün çalışmada her kök için ayrılan altı metnin ilk dördü eğitim ve beşincisi aday karşılaştırması için kullanıldı. [Öğretim betiği](vektor_egit.py) seçilmiş A01 ayarlarını uygular. Aday araması ve uygulamadaki diğer ağların eğitimleri bu betiğin kapsamı dışındadır.

1. Türkçe küçük harfe çevrilen sözcükler için sayım matrisi oluşturulur. Her satırın elemanlarının karekökü alınır ve satır birim uzunluğa getirilir. Bu matris X, sözcük sayısı V olsun.
2. W boyutu V × 28’dir. NumPy başlangıç tohumu 27200, normal dağılımın standart sapması 0,1’dir. Gizli temsil `H = tanh(X @ W)`. Yeniden oluşturulan girdi `H @ W.T`. İki yönde aynı matris kullanılır.
3. Amaç, kare hata toplamını kök sayısının iki katına bölerek elde edilen kaybı küçültmektir. Adam ayarları 0,003 öğrenme hızı, 0,9 ve 0,999 momentler, 1e−8 sayısal koruma. Girdi veya gizli katmanda rastgele kapatma uygulanmaz.
4. Son gizli satır kendi uzunluğuna bölünür, 120 ile çarpılır ve en yakın tam sayıya yuvarlanır. Çıktı 28 adet işaretli bayttır. Nicemleme nedeniyle son norm tam 120 olmak zorunda değildir.

Kosinüs benzerliği, iki satırın nokta çarpımının normlarının çarpımına bölünmesiyle bulunur. İşaretli tamsayı taşmalarını önlemek için hesap kayan noktalı diziler üzerinde yapılır.

## Görüntü ve ses

`Bag(adlar, vektorler, duyu=(duyu_adlari, g_agirlik, s_agirlik))` biçiminde kurulur. Ad listeleri eşleştirilir. Duyu ve kavram listeleri farklı sırada olabilir.

| Kanal | Paket giriş şekli | Öznitelik boyutu | Prototip matrisi |
|---|---|---:|---|
| Görüntü | 85 × 28 uint8 | 532 | D × 532 int8 |
| Ses | 33 × 28 uint8 | 560 | D × 560 int8 |

D, duyu adları dizisinin uzunluğudur. Kanalın kendine ait alanı tümüyle 136 ise kanal boş sayılır. Görüntüde yerel bileşenler ve özet ipuçları ayrı normalize edilir. Seste ilk paket korunur, kalan örnekler ikili gruplar halinde ortalanır. Sıfır dolgusu ile nihai boyuta ulaşılır.

Etkin kanallardaki en iyi benzerliklerden biri 0,25’in altındaysa veya kanallar farklı adları seçiyorsa istek reddedilir. Uygun kanal yoksa da sonuç `None` olur. Kabulde kanal puanlarının ortalaması z ile gösterilir. Her ad için ağırlık `exp(20 × (z − max(z)))` ile üretilir. Ağırlıklı kavram toplamının yönü 120 ölçeğine taşınır. Duyu prototipleri ve kavram satırları ayrı öğrenilmiştir.

## Dil8

`Dil8(adlar, vektorler, aglar, duyu=...)` yapıcısındaki `aglar` sözlüğü aşağıdaki beş düz katsayı dizisini alır. Her gizli birimin giriş ve çıkış ağırlıkları ardışık tutulur. En sonda çıktı yanlılıkları yer alır. Depolama biçimi küçük uçlu float16, hesaplama float32’dir. Tanh gizli katmanı ve softmax çıkışı kullanılır.

| Anahtar | Giriş → gizli → çıkış | Katsayı | Görevi |
|---|---|---:|---|
| ek | 190 → 16 → 7 | 3.159 | Ortak ön ek, uzunluk ve sınır parçalarından aday kök |
| tanima | 25 → 6 → 2 | 164 | Aday kökü kabul veya ret |
| rol | 41 → 14 → 6 | 664 | Yerel ve komşu sözcüklerden rol |
| anlam | 385 → 6 → 2 | 2.324 | 2–5 harfli parçalardan olumsuzluk |
| anlam8 | 6 → 12 → 2 | 98 | Sorgu ve kayıt eşleşmesi |

Bu beş ağ 6.409 katsayı, float16 biçiminde 12.818 bayt tutar. Kök adresleme, rol ve olumsuzluk ayrı hesaplanır. `cozum` rol bilgisini verir. `kodla` birim uzunluklu satır dizisini, olumsuzluk puanını ve son sözcüğün tanınma bilgisini döndürür. Duyu verilmişse ilk satır duyuya aittir. En fazla 64 sözcük ve sözcük başına 32 harf işlenir. `ara` çağrısı 1–64 sorgu alır ve önbelleği 2.048 farklı sözcükle sınırlar.

Her sorgu satırının aday satırlarındaki en büyük kosinüs değeri u dizisini oluşturur. Eşleme ağı sabit bir, en düşük ve ortalama benzerliğin bire uzaklığının karekökleri, iki olumsuzluk puanının mutlak farkı ve iki son sözcük tanıma işaretini alır. İkinci sınıf puanı 0,5’in altındaysa satır elenir. Kalanlarda puana ortalama benzerlik eklenir. Sorgunun son sözcüğü tanınmadıysa olumsuzluk farkının 0,65 katı çıkarılır. Eşit puanda önce görülen kayıt korunur.

Dış dizine yalnız ilk normalleştirilmiş satırın 120 ile çarpılıp yuvarlanmış hali gider. Tüm cümleyi tek vektöre sıkıştırma iddiası yoktur. Özgün birleşik oturum son 32 olayı tutar. Buradaki bağımsız çekirdek vektör ve dil yoluyla sınırlıdır. Belge okuyucusu, kalıcı bellek ve sayısal akıl yürütme motoru ayrı bileşenlerdir.

## Kontrolün yorumu

[Çekirdek testleri](test_baglarca5.py) eşik davranışını, duyu uyuşmazlığını, işlem sınırlarını ve sayı biçimlerini yapay katsayılarla sınar. [Eğitim testleri](test_egitim.py) tekrar üretimi ve girdi denetimini kapsar. Kullanıcının kendi metinleriyle eğittiği satırlar için yeni duyu prototipleri ve dil ağları gerektiğinde ayrıca sağlanmalıdır. Salt 28 baytlık satır bir dil modeli oluşturmaz.
