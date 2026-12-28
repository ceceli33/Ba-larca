# Başka alanlardan üç fikir ve 128 olaylık bir bellek

**Bulgu.** Bir ses çok tanıdık geldiği için yanlış bir görüntüyle birleştirilebilir. İki duyunun aynı kaydı ayrı ayrı bulmasını istemek bu hatayı önlediği örnekler sunuyor. Konum ya da zaman değişirse aynı kontrol birçok gerçek eşleşmeyi de kaçırıyor.

Bu çalışma AVUL'un piksel ve ses pilotuna benzer bağımsız bir CPU deneyidir. Hiçbir eğitilmiş öğrenci değiştirilmedi. Görev, önceden kaydedilmiş 128 satırdan doğru satırı bulmak veya sorguyu reddetmektir. Bir satır bulunduğunda karşı duyunun kısa kaydına erişilebilir. Özgün sesi çalma, görüntüyü yeniden çizme, renk tanıma ve nesne adı öğrenme sınanmadı.

## Başka alanlardan alınan fikirler

- **Sismoloji.** [Yoon ve arkadaşları, 2015](https://doi.org/10.1126/sciadv.1501057) tekrarlayan sarsıntıları bulmak için zaman-frekans görüntülerinden ayırt edici Haar dalgacık katsayılarını seçti. Burada bir sürüm en çok ayrışan 16 konumu ve işareti, bir diğeri ise birçok küçük farkın yönünü saklıyor. Deprem arama altyapısının tamamı aktarılmadı.
- **Koku devresi.** [Dasgupta, Stevens ve Navlakha, 2017](https://doi.org/10.1126/science.aam9868) meyve sineğinin seyrek bağlantılarla çok sayıda hücreyi uyarmasından ve en güçlü yanıtların korunmasından yararlandı. Bizim uygulamamızda altışar girişi toplayan 256 birimden en büyük 16 toplamın adresi saklandı. Bu seçimin 16 bayta sığması, onu otomatik olarak iyi bir kayıt yöntemi yapmadı.
- **Gökbilim.** [Zackay, Ofek ve Gal-Yam, 2016](https://doi.org/10.3847/0004-637X/830/1/27) yeni bir ışık olayını ararken referans ve yeni görüntünün doğru hizalanmasının önemini gösteriyor. Bu sorudan hareketle az sayıda hizalama denedik. Özgün astronomik çıkarım yöntemini uygulamadık.
- **Görüntü işleme kontrolü.** [Calonder ve arkadaşları, 2010](https://doi.org/10.1007/978-3-642-15561-1_56) yerel parlaklık karşılaştırmalarından ikili betimleyici üretti. Basitleştirilmiş kontrolümüz aynı ilkeyi 128 sabit çift karşılaştırmasına uyguluyor. Ses için zaman-frekans kutuları, görüntü için bölge ortalamaları karşılaştırılıyor.

Bunlar alanlarında yayımlanmış bilimsel çalışmalardır. Araştırdığımız sıra dışı yön, çok küçük ses ve görüntü belleğine birlikte uyarlanmalarıdır. Bu kaynaklar aşağıdaki sayıları bildirmiyor.

## Deney 1. Aynı bütçeyle hangi ayrıntı korunuyor?

Bir olay 12 × 12 tek kanallı çizgi görüntüsü ve 16 kHz'de 1.024 adet 16 bit örnekten oluşuyor. İki ölçüm arasında aynı sayısal doku ve dalga korunup bağımsız sensör gürültüsü ekleniyor. Dört çizgi yönünün her birinden, karşılık gelen dört gürültü bandıyla eşlenmiş 32 farklı kayıt var. Sorgular karışık sırada veriliyor. Sözcük, sınıf numarası ve sıra bilgisi aramada kullanılmıyor.

Her duyudan 16 bayt alındı. 128 satırlık ham özellik bloğu 4.096 bayt olarak kodlandı, yeniden açılarak eşleşme yapıldı. Bir olayın iki giriş dosyasız 2.192 bayt ham örneği var. Bir bankada 280.576 bayttan 4.096 bayta geçiş 68,5 kat küçülme sağlar. İstenen 50 MB büyüklüğünde bir günlük kaydın saklanabildiği sonucu bu deneyden çıkarılamaz.

Aşağıda her hücre aynı 32 bankadaki 4.096 sorgudan elde edilmiş yüzdedir. İlk iki sütunda ek gürültü altında doğru satırı bulma, sonraki ikisinde tamamen yeni bir veriyi eskiden görmüş sayma ölçülüyor. Eşikler 16 ayrı geliştirme bankasında duyu ve yöntem başına en çok %5 yanlış çağrı hedefiyle seçildi. Ayrık puanlarda eşik eşitliği reddedildi. Son sınamadaki hatalar birbirine tam eşit değildir.

| 16 baytlık tek duyu izi | Ses doğru % | Görüntü doğru % | Yeni ses yanlış % | Yeni görüntü yanlış % |
|---|---:|---:|---:|---:|
| 16 bant veya 4 × 4 bölge, 8 bit | 76,39 | 85,01 | 5,20 | 4,27 |
| 128 çift karşılaştırması | 86,84 | 75,02 | 4,22 | 3,44 |
| Koku devresi esini, 16 adres | 36,25 | 49,80 | 1,10 | 3,76 |
| Haar, en ayırt edici 16 adres ve işaret | 83,89 | 52,59 | 1,73 | 1,37 |
| Haar, geliştirme verisiyle ölçeklenmiş eşikler | 98,02 | 93,97 | 2,54 | 3,66 |
| Haar, yalnız olay içi ölçekleme | 98,39 | 90,38 | 3,64 | 3,20 |

Son satırda 64 ms ses sekiz aralığa, her aralık 16 frekans bandına ayrıldı. 8 × 16 log enerji dizisinin Haar dönüşümündeki her katsayının pozitif olup olmadığı bir bit aldı. 8 × 8 görüntü dönüşümünde 64 konumun işareti ve mutlak büyüklüğünün 1'e erişip erişmediği iki ayrı bit aldı. Her giriş kendi ortalama ve standart sapmasıyla ölçeklendi. Genel ortalamayı gösteren ilk katsayı sıfırlandı. Bu nedenle bazı bitler sabit kalıyor. Bir bit burada bir evet/hayır karşılaştırmasıdır.

Aynı sınıf ve merkez frekansla yeni bir dalga ürettiğimizde son satırda tek sesle aynı satırı seçme 2/4.096'ya indi. Görüntünün çizgisi korunup sabit dokusu yenilendiğinde 277/4.096 bulundu. Sistem belirli sayısal örneğin ayrıntılarını kullanıyor. Aynı kaynağı başka bir anda tanıma kanıtı zayıf.

**Kayıt dışı maliyet.** 8 bit kontrol ve son satır için öğrenilmiş tablo yok. Sabit çiftler 512 bayt, koku benzeri bağlantı listeleri 3.072 bayt, geliştirme verisiyle hesaplanan iki Haar sürümünün ortalama ve ölçekleri 1.536 bayt ek tablo kullanıyor. Dönüşüm matrisleri, işlem kodu, eşikler, çalışma belleği ve çoklu sorgu maliyeti bu ilk 4.096 bayt hesabına dahil değil. NumPy kodu karşılaştırma için sayıları geçici olarak genişletiyor.

## Deney 2. İki doğru iz yanlış bir anı oluşturur mu?

İlk ölçümde iki benzerlik puanını ortalamak, farklı satırlara ait eski bir ses ve eski bir görüntü birlikte verilince %76,98 oranında yanlış kabul üretti. Bunun üzerine ayrı 16 geliştirme ve 32 sınama bankası ürettik. Son satırdaki Haar imzasını iki kuralla sınadık. Ortalama kuralı toplam puana bakıyor. Uzlaşma kuralı ses ve görüntünün birbirinden bağımsız en iyi satırları aynıysa ve ayrı eşiklerin ikisi de geçilirse kaydı kabul ediyor. Eşit en iyi puanlarda düşük satır numarası seçiliyor. Her ölçüm 4.096 çift kullanıyor. Satırların aynı belleği paylaşması nedeniyle bunlar 4.096 bağımsız model değildir.

| Sorgu | Ortalama % | Üç hizalamayla ortalama % | Uzlaşma % | Üç hizalamayla uzlaşma % |
|---|---:|---:|---:|---:|
| Ek gürültüde doğru hatırlama | 100,00 | 100,00 | 91,53 | 82,52 |
| 1 piksel yatay ve 2 ms gecikmede doğru | 74,73 | 99,93 | 2,95 | 64,28 |
| 1 piksel dikey ve 1 ms gecikmede doğru | 89,31 | 92,21 | 3,69 | 4,39 |
| İki ayrı eski olayı tek sanma | 77,00 | 74,73 | 0,00 | 0,00 |
| Tamamen yeni çifti eski sanma | 4,86 | 5,27 | 0,00 | 0,00 |

Üç hizalama, görüntüyü sağa veya sola bir piksel kaydırmayı ve sesi 32 örnek ileri ya da geri almayı özgün görünümle birlikte deniyor. Her duyu ve satır için en büyük puan alınıyor. Arama yönü ve sınırı önceden seçildi. Bu aralığın dışında sonuçların düşmesi beklenir. İki satır karıştırıldığında her iki uzlaşma yönteminde 0/4.096 yanlış kabul gözlendi. Bu sayı gelecekteki hata olasılığını sıfır yapmıyor.

Her yeni sınama bankası için üç hizalamalı sürüm bellekte gerçek bir bayt dizisine çevrildi ve geri okundu. Başlık 16 bayt, 128 ses-görüntü kaydı 4.096 bayt, toplam 4.112 bayt. Başlık sürümü, kapasiteyi, üç karar eşiğini ve satır boyunu içeriyor. Saat, konum, kalıcı indis, dış depolama dosya sistemi yükü, uygulama ve çalışma belleği bu blokta yer almıyor. Aynı koşuda tüm adaylar topluca değerlendiriliyor. Bu bir telefon performans ölçümü değildir.

**Öneri.** Yalnız bir duyu geldiğinde diğerinin izini bir tahmin olarak tutun. İki duyu bir araya geldiğinde aynı olay kaydını destekleyip desteklemediklerini ayrıca denetleyin. Önceki kaydın değiştirilebilmesi için çelişkili ipuçlarının bulunduğu sınamayı geçmesini isteyin. Sonraki kontrol sabit arka plan gürültüsü yenilendiğinde, mikrofon kazancı değiştiğinde ve görüntüde küçük dönüşler olduğunda aynı kaynak ile aynı kayıt arasındaki farkı ölçmeli.

## Tekrar

Python 3.12.16 ve NumPy 2.3.5 ile bu klasörde çalıştırıldı. Betikler yalnız sentetik veri üretir. Ham görüntü veya ses dosyası yazmaz. Yalnızca “--save” seçeneğiyle özetler yazılır.

```sh
python3 -B izler.py --save yeni_sonuc.json
python3 -B hizalama.py --save yeni_hizalama.json
cmp sonuc.json yeni_sonuc.json
cmp hizalama.json yeni_hizalama.json
```

İki tekrarın JSON dosyaları aynı ortamda bayt bayt eşleşti. Tohumlar ve eşikler JSON içinde tutulur. Yeni bir ortamda sayısal kitaplık farkları özellikle eşik yakınındaki seçimleri etkileyebilir.
