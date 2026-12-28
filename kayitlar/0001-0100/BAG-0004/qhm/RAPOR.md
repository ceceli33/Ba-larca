# BAG-0004 · DK4-T01 ve T07 — Aynı kavram, farklı anı

**Araştırma kararı.** Bir ipucunun o anki cevabı değiştirmesiyle saklanan anıyı değiştirmesini ayrı ayrı izle. Eski bir anıyla tam uyum bile onun şu anda gerçekleştiğini kanıtlamaz. İki kaynağın aynı yanlışı aktarması da mümkündür. Bu yüzden kaynağın kökenini ve geçici durumunu saklamak, anı belirsizse hangi ek ipucuna ihtiyaç olduğunu bildirmek yararlı olabilir.

## T01 · Önceki çalışmaların kaynak denetimi

Aşağıdaki sayılar önceki deneylerin kayıtlarından alındı. Burada eski ağlar yeniden eğitilmedi. Açık kaynaklar QHM `d5aaed9` ve AVUL `1ee13bc` sürümlerine sabitlendi.

### QHM 100

- [engine.h, 3–82][engine] içindeki `neuron`, işaret maskesine göre beş ikili girişi yönlendirip en az üç oy arar. Bir işlem 16 örneği birlikte yürütür. `fit`, dört yolun her birinde girişlerle geri bildirim arasındaki bit uyuşmazlıklarını biriktirerek işaretleri seçer. `install` etkin yolu, iki eski yolun sırasını ve hangi grupların değişim bildirimi alacağını günceller. Saklanan beceri yol ve işaretlerden oluşur.
- [repair, 86–128][repair] etkin yolun 16 sonuçtan en az üçünde yanılması üzerine onarım arar. Etkin yol yoksa doğrudan aramaya girer. Öğrenme sürerken aynı başarısız hedef paketi art arda sayılmaz. Önce iki yedek sınanır. Tam eşleşen yedek hemen geri gelir. Yeni aday olağan kipte sonraki farklı hedef paketinde hatasız çıkarsa kurulur. [Akış arayüzünde, 30–76][stream] tahminler kilitlenir, ardından dışarıdan hedef paketi gelir. Aynı paketi elemek iki bağımsız tanık toplandığını göstermez.
- [Önceki ölçümler, 56–81][q100] A–B–C geri dönüşlerinde değişen grupların ilk 64 turunda yedeksiz ve tek yedekli sürümler %82,84, iki yedekli sürüm %99,21 verdi. Dördüncü beceride avantaj kalmadı. Bir turluk terslemede 15.008 hatalı kurulum teyitle sıfıra indi. Gerçek değişimde doğruluk %99,34'ten %98,11'e geriledi. Sabit aralıklı denetim 8.192 kısa fırsatın tümünü kaçırdı. Rastgele denetim 4.039'una ulaştı, 7.739 düzeltme fırsatının 325'ini kullanabildi.
- [Maliyet, 23–44][cost] bölümünde 256 grup ve %6,25 yenilenmede tahmin çağrıları %93,66 azaldı. Tüm sonuçlar okunurken ilk CPU süresi oranı 1,30× oldu. Tam yenilenmede oran 0,92× ile yavaşlama gösterdi. 32 baytlık grup, 10.508 baytlık ağ ve 15.132 baytlık akış yapısı iç içedir. Bunları toplamak belleği fazla sayar.

### QHM 110 ve AVUL bağlantısı

[bridge.c, 3–65][bridge] içinde 128 baytlık yardımcı dört işaretle altı ikili çarpımı tarıyor. Her 16 seçimde son beş bloğa bakıyor. Bir blokta en az 11 uyum, beş blokta en az üç destek, toplam kanıt büyüklüğü en az 24 ve geçmiş kare hata avantajı en az 0,8 gerekiyor. Seçilen yardımcı tahminin ağırlığı %75. Oylamasız karşılaştırma yalnız üç blok desteği koşulunu kaldırıyor. Bu köprü QHM 100'ün çoğunluk nöronundan yararlandı. Grup ağını ve yedekleri taşımadı.

[QHM 110 ölçümlerinde, 13–39][q110] karma görevde iki kümede +3,75 ve +3,70 yüzde puan kazanıldı. Oylamasız kola karşı fark −0,043 ve +0,037 puanda kaldı. Yanlı gürültüde puan değiştirme %16,80 ve %14,65 oldu, %10 sınırı aşıldı. Beş ölçütün üçü geçti. İlk T104'te geçici puanlama işlevi kayıt durumuna girmişti. İşlev çıkarıldıktan sonra seri baştan yürütüldü. 491.520 karar aynı sekiz köke dayanıyordu.

Önceki QHM 110 teslimindeki `bridge.c` ve `engine.h` ile AVUL T100 içindeki karşılıkları bayt bayt aynı. AVUL’daki `qhm_live.c`, `avul02.py` ve `core/guven.py` de aşağıdaki açık kaynaklarla aynı. T100 seçici dosyasında sürüm farkı var. Burada ortak karar ve uyku davranışı karşılaştırıldı.

1. [guven.py, 9–73][guven] içinde QHM 110 yardımcı puanının ardından ayrıca eski bağlantı için 48 adıma kadar geçici öneri yapılabilir. İki tahmin de sonuçtan önce sabitlenir. Yalnız seçimin ardından görülen hata farkı sonraki güveni etkiler.
2. [qhm_live.c, 13–61][live] ayrı bir QHM 100 bankası açar. `read90` etkin yolları tek gözlemle okuyup kalibre eder. Etkin yol yoksa temel tahmine döner. `learn90` 16 seçilmiş sonuç tamamlandığında gruplara aynı hedef paketini iletir. [avul02.py, 96–129][mix] bu puanı sekiz uzman arasına alır. [Güncelleme, 183–226][feed] seçilen seçenekle sınırlıdır.
3. [agent100.py, 88–115][gate] uyku sırasında ana ağın karar ve güncellemesini atlar. Seçilen adres ve dış kısa bellek ilerler. Önceki T100 denetiminde 4.544 uyku adımında iki QHM belleği de sabit kalmıştı. [Açık T100 raporu, 5–7][av100] T90'ın kabul edilen sürüm olarak korunduğunu kaydediyor.

Önceki T90 iç denetiminin iki akışında 512'şer pakette 8.192 olası hücre ve paket çiftinden sırasıyla 0 ve 66'sı etkindi. Her ikisinde de QHM 100 eski yol dönüşü **sıfırdı**. Yapay olumlu kontrolde 32 geri dönüş görüldü. Bu sayaçlarla doğal duyuda arşivin yararlı olduğu sonucuna varılamaz. Bunlar arşivdeki denetim kayıtlarıdır, açık dosyalara ait yeni bir ölçüm olarak sunulmuyor.

## T07 · Bu çalışmada yapılan bağımsız CPU deneyi

`python3 -B deney.py --output sonuc.json` komutu standart Python ile çalışır. İkinci yürütmede sonuç dosyası bayt bayt aynı çıktı. Bu deneyde QHM'nin eski yolu hemen çağırma ve yeni adayı bekletme fikirleri sınandı. Deney bir durum makinesidir. Sinir ağı eğitimi, gerçek ses ve resim kodlama ya da AVUL'a takılmış bir modül içermez.

**Sınama düzeni.** Her akışta tek sabit kavram ve sırasıyla A, B, C olmak üzere üç doğrulanmış olay var. Bağlam 16 yapay kanalın işaretlerinden, ayrıntı rastgele 12 bitten oluşuyor. Yakın olay C'nin sıfıra en yakın kanalını ters çeviriyor. Doğru olay kimliği veya değişim etiketi yönteme verilmez. Kavram, ayrıntı, bağlam ve kaynak bilgisi hazır gözlem olarak sağlanır. `observe` iki paket alır. Kör değerlendirme gerçek durumu yalnız sayımda kullanır.

**Yer.** Her kolda bir kavram için 2 bayt, üç kalıcı ve bir geçici yuva için 4 × 5 bayt, toplam **22 bayt** gerçek ikili tampon ayrıldı. Her yuvada ikişer bayt bağlam ve ayrıntı, bir bayt içinde kaynak ve dört sunum biti var. Bu maliyet tek kavrama ait tamponu kapsar. Python nesneleri, yürütme belleği, kalıcı dosya başlığı, kavram dizini ve kodlayıcı dahil değildir. Bir fotoğrafın ya da sesin 22 bayta sığdığı anlamına gelmez.

**Karma akış.** Sekiz rastgele başlangıçta 512'şer bağımsız kısa akış üretildi. Başlangıç ve iki gözlem her kol için aynı. Gerçek durum dört eş olasılıktan seçildi. C sabitken ilk gözlem bilerek yanıltıcı, ikincisi yarı olasılıkla aynı yanıltıcı olayı aktarıyor. Diğer durumlar B'ye gerçek dönüş, tek bit uzaktaki yeni olay ve C'nin düzeltilmiş ayrıntısı. Kaynak ikinci gözlemde %80 olasılıkla değişiyor. Her pakette bağlam ve ayrıntı ayrı ayrı %5 olasılıkla tek bit bozuluyor. Sunumun alt dört biti bağımsız çekiliyor. Bu tasarlanmış oranlar gerçek dünyaya genellenemez.

### İkinci paket sonrası sonuçlar

Etkin olayda bağlam ve ayrıntının ikisi de tutmalı. Normal okuma daima bir etkin olay döndürür. 4.096 akışta ret sıfırdır. Kaçan değişimlerin paydası 3.080, bozulan sabitlerin paydası 1.016. Geçersiz izli banka, doğrulanmış tarihte veya gerçek yeni durumda hiç bulunmayan en az bir kalıcı kayıt içeriyor. Eski ama o anda yanlış bir B'yi uyandırmak bu son sayaca girmeyebilir.

| Yöntem | Doğru | Yanlış | Kaçan değişim | Bozulan sabit | Geçersiz izli banka |
|---|---:|---:|---:|---:|---:|
| Dondurulmuş | 1.016 | 3.080 | 3.080 | 0 | 0 |
| Anında kabul | 3.222 | 874 | 299 | 575 | 1.267 |
| İki kez aynı bağ, kopya da sayılır | 3.142 | 954 | 538 | 416 | 272 |
| Ayrı sunum, eski hemen | 3.179 | 917 | 467 | 450 | 255 |
| Ayrı kaynak, eski hemen | 2.961 | 1.135 | 715 | 420 | 224 |
| Her dönüşte ayrı sunum | 3.034 | 1.062 | 670 | 392 | 255 |
| Her dönüşte ayrı kaynak | 2.701 | 1.395 | 1.054 | 341 | 224 |

Ayrı sunum kolu, aynı bağlam ve ayrıntının farklı alt bitlerle görülmesini ister. QHM'nin farklı hedef paketini sınamasına benzetilmiştir. Kaynak kimliği değişse bile sunum aynı olabilir. Kaynakları bağımsız rastgele yeniden atayınca her dönüşte ayrı kaynak isteyen kol 2.088 doğruya indi. Yeniden atama, farklı kaynak görme olasılığını da %80'den %50'ye çektiği için bu kontrol tek başına kaynak kalitesini ölçmez.

**Ayrıntı okuması.** 13.312 sorguda yalnız kavramla son ayrıntıyı sunan kontrol 3.581 doğru, 9.731 yanlış, 0 ret verdi. Aynı anında yazma kuralıyla bağlam da istenince 9.476 doğru, 379 yanlış, 3.457 ret geldi. Her dönüşte iki kaynak beklemek 10.888 doğru, 460 yanlış, 1.964 ret verdi. Hiç yazmayan kontrol 11.234 doğru, 1.054 yanlış, 1.024 ret verdi. Eski bellek soruları çok olduğunda yazmamak bu sayacı yükseltebilir. Ayrı 4.096 bilinmeyen bağlamın tamamına yalnız kavram kolu yanlış cevap verdi. Bağlam eşitliği isteyen kollar sıfır yanlış kabul gördü. Bu kolay kontrol rastgele ayrık ipuçlarıyla yapıldı.

### Ayırt edici karşı örnekler

Her temiz koşul 512 eşleştirilmiş örnekten oluşur. Aynı örnekleri farklı sorularda kullandığımız için bu koşullar toplanmaz.

- Tek yanlış paketin ardından doğru C gelince anında kabul eski yanıtı geri getirdi ama geçersiz iz bıraktı. İki kaynak isteyen kol ilk paketi geçici tuttu, ikinci pakette sildi.
- Sahte B dönüşü aynı kaynakla iki farklı sunumda gelince eskiyi hemen uyandıran kol 512 kez yanıldı. Her dönüşte iki kaynak isteyen kol 512 kez C'yi korudu. Gerçek B farklı iki kaynaktan gelince ikisi de 512 kez doğruya ulaştı. İkinci kol ilk pakette 512 kez gecikti.
- İki kaynağın ortak hatasıyla gerçek düzeltmeyi **aynı gözlem dizisiyle** sunduk. Güncelleyen kollar gerçek düzeltmelerin 512'sini kabul etti, ortak hataların da 512'sine inandı. Aynı tek kaynaktan gelen doğru ve yanlış tekrar çiftlerinde de iki zıt durum gözlemden ayrılamadı.
- İki kaynakla doğrulanmış yakın yeni olay 512 kez etkinleşti. Üç kalıcı yuva dolu olduğundan en eski A da 512 kez düştü. Dört olay sorgusunda 1.536 doğru ve 512 ret geldi. İki olay aynı bağlamı paylaşırsa 1.024 doğru, 512 yanlış ve 512 ret geldi. Eski C tamponda bulunsa da yeni C'nin arkasında erişilemez kaldı. Zaman ya da ayırt edici ikinci bir ipucu olmadan hangi sürümün istendiği belirsiz.

### Ek keşif kontrolü

İlk sonuçlar görüldükten sonra kalıcı yazma kuralını değiştirmeden iki okuma biçimi daha sayıldı. İki kaynak teyidi beklenirken geçici adayı göstermek son gözlemi aynen sunar. Anında kabulle aynı anlık yanıtı verdiği her örnekte denetlendi.

| İki kaynak gerektiren aynı tampon | Doğru | Yanlış | Ret | Geçersiz izli banka |
|---|---:|---:|---:|---:|
| Son kalıcı yanıt | 2.701 | 1.395 | 0 | 224 |
| Geçici yanıt dahil | 3.222 | 874 | 0 | 224 |
| Teyit beklerken ret | 2.467 | 341 | 1.288 | 224 |

Geçici yanıtla anında yazmaya göre anlık doğruluk aynı kaldı, geçersiz kalıcı izli banka %30,93'ten %5,47'ye indi. Bu bulgu yalnız iki gözlemlik pencerede geçerli. Doğruluk artışı, uzun vadeli öğrenme veya %5 yanlış anı sınırını geçme iddiası yok. Sonraki sınama, geçici yanıt bir eylemi değiştirdiğinde hangi sonraki verinin gözlenebildiğini ve ortak kaynaklı yanlışın nasıl saptanacağını ayrı ayrı ölçmeli.

[engine]: https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-61-100/91-100/engine.h#L3-L82
[repair]: https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-61-100/91-100/engine.h#L86-L128
[stream]: https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-61-100/91-100/extra/stream100.h#L30-L76
[q100]: https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-61-100/91-100/SONUC.md#L56-L81
[cost]: https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-61-100/91-100/SONUC.md#L23-L44
[bridge]: https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-101-110/bridge.c#L3-L65
[q110]: https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md#L13-L39
[guven]: https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/AVUL02/core/guven.py#L9-L73
[live]: https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/AVUL02/qhm_live.c#L13-L61
[mix]: https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/AVUL02/avul02.py#L96-L129
[feed]: https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/AVUL02/avul02.py#L183-L226
[gate]: https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/agent100.py#L88-L115
[av100]: https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/seriler/T91-T100/SONUC.md#L5-L7
