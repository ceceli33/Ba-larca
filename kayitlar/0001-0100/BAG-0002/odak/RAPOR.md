# Görüntünün neresine daha fazla bit ayrılmalı?

**DK2-T04 ve DK2-T05 · Bağlarca BAG-0002**

Yarım bit ya da 0,06 bit, birçok piksele bölüştürülen ortalama bir maliyettir. Burada dört satır ve dört sütundan oluşan bir alanın tamamına tek bit verdik. **1 ÷ 16 = 0,0625 bit/piksel.** Bu bit, o alanın iki parlaklık düzeyinden hangisine daha yakın olduğunu seçiyor. Düzeylerin kendilerini ve odak adresini ayrıca saydık.

## DK2-T04 · Aynı boyutta altı yöntem

64 × 64 piksel ve 8 bitlik tek kanallı sentetik görüntü 4.096 bayt tutuyor. Her yöntem 160 baytlık bir kayıt üretti. 128 kayıtlık blok, biçim, yöntem, kenar uzunluğu ve kayıt sayısını içeren 8 baytlık ortak başlıkla toplam 20.488 bayt tuttu. Her blok bayt dizisi olarak kodlandı ve yalnız bu diziden geri açıldı. Disk blokları, kod ve işlem belleği bu hesaba girmiyor. Bu bağımsız görme deneyinin boyutu önceki 32 baytlık olay kaydından farklıdır.

Görüntü 16 × 16 piksellik 16 bölgeye ayrılıyor. Otomatik odak, parlaklık değişiminin en yüksek olduğu bölgeyi seçiyor. Hedef etiketi ve sorgu bilgisi bu sırada kullanılmıyor.

| Yöntem | Ayrılan 1.280 bit |
|---|---|
| Eşit dağılım A, `grid5` | Görüntünün tamamında 256 adet 4 × 4 alan ortalamasına beşer bit |
| Eşit dağılım B, `block1` | 1.024 adet 2 × 2 alanın her birine bir bit, 16 bölgenin her birine iki adet 8 bitlik parlaklık düzeyi |
| Tek odak, `one4` | Odak 256 × 4 bit, fon 240 × 1 bit, adres 4 bit, iki düzey 12 bit |
| Tek odak, `one3` | Odak 256 × 3 bit, fon 240 × 2 bit, adres 4 bit, dört düzey 28 bit |
| İki odak, `two2` | İki odak 512 × 2 bit, fon 224 × 1 bit, adresler 8 bit, iki düzey 16 bit, dolgu 8 bit |
| Doğru bölge verilen kontrol, `hint4` | `one4` bütçesiyle gerçek başlangıç bölgesi verildi. Hizalı koşulda ideal odak kontrolü. |

Sekiz tohumun her biri için 128 sahne üretildi. Hedef, yan yana iki küçük alanın farklı parlaklıklarda olduğu 32 ayrıntı taşıyor. Fonda başka bir konumda iki komşu açık renkli kare var. Sorular, hangi tarafın daha aydınlık olduğu üzerine. Değerlendirici hedefin ve işaretin konumunu biliyor. Görüntüden nesne adı tanıma, ses eşleme ve olayı bulma sınanmadı.

Her koşulda 32.768 ayrıntı ve 1.024 fon sorusu var. Doğru karşılaştırma bir, yanlış sıfır, geri açılan iki değer eşitse yarım puan alıyor. **%50, bilginin tamamen silinmesiyle de elde edilebilir.** Örneğin `one4` olağan koşulda 1.024 fon sorusunun 961'inde eşit değer döndürdü. Aynı sahnenin ayrıntıları bağımsız deneyler sayılmamalı.

## DK2-T05 · Dikkat dağıtıcı ve yer değişimi

Her sahnenin aynı hedef ve gürültüyle üç sürümü var. Olağan sürümde hedef tek bir bölgeye oturuyor. İkinci sürümde başka bir bölgeye çok yüksek kontrastlı, ilgisiz bir desen ekleniyor. Üçüncüde yalnız hedef yatayda beş, dikeyde üç piksel kayıyor. Hedef artık dört bölgeye yayılıyor.

| Yöntem | Olağan ayrıntı | Olağan fon işareti | Yanıltıcı desen varken ayrıntı | Kaymada ayrıntı | Olağan tüm kare hatası |
|---|---:|---:|---:|---:|---:|
| Eşit dağılım A | %50,00 | %100,00 | %50,00 | %57,28 | 9,16 |
| Eşit dağılım B | %67,83 | %50,00 | %67,83 | %64,59 | 8,17 |
| Tek odak, 4 bit | %96,92 | %53,08 | %50,00 | %73,55 | 13,25 |
| Tek odak, 3 bit | %93,70 | %77,64 | %50,00 | %73,17 | 9,30 |
| İki odak, 2 bit | %72,99 | %50,00 | %71,51 | %67,21 | 14,30 |
| Doğru bölge verilen kontrol | yaklaşık %100 | %50,00 | yaklaşık %100 | %81,99 | 13,15 |

Son sütun 0–255 parlaklık ölçeğindeki hatanın kareler ortalamasının kareköküdür. Düşük değer daha iyidir. Hedefte dört bit, olağan koşulda ayrıntı puanını yükseltti ama görüntünün bütünü için hatayı artırdı. Yöntemlerin başarısı bu yapay desenlerin boyutlarına ve ızgaraya hizalanmasına bağlı. Fon işareti özellikle dört piksellik hücrelere, ince ayrıntılar iki piksellik hücrelere oturuyor.

**Önem ile dikkat çekicilik ayrıştı.** Tek otomatik odak olağan koşulda 961/1.024 kez hedef bölgeye gitti. Çok kontrastlı yanıltıcı desende 0/1.024 kez hedefe gitti ve 32.768 ayrıntının tamamında iki taraf eşitlendi. İki odak kullanınca hedef 961/1.024 kez seçildi. Yer değiştirmede başlangıç bölgesini dışarıdan vermek de hedefin taşan bölümünü koruyamadı.

**Sonraki aday.** Olağan koşulda fon bilgisi de önemliyse üç bitlik odak ile iki kat fon payı denenebilir. Dikkat dağıtıcıya karşı görevden, metinden veya sesten gelen ipucuyla ikinci bir bölge seçmeyi ayrıca sınamak gerekir. Bu deney o ipuçlarını kullanmadı. Tek bir evrensel bit oranı çıkarmak için eldeki sentetik örnekler yetersiz.

## Yöntem kaynakları ve tekrar

[Li ve arkadaşları](https://arxiv.org/abs/1703.10553), görüntünün farklı bölgelerine içeriğe göre farklı bit payı vermeyi araştırdı. [Itti, Koch ve Niebur](https://sites.krieger.jhu.edu/cns/files/2021/08/Itti_etal98.pdf) görsel dikkat için çok ölçekli belirginlik haritalarını inceledi. Burada bu fikirleri tek kanallı bölge varyansı ve küçük kodlayıcılarla sınadık. Makalelerdeki ağları veya retina mekanizmalarını yeniden üretmedik.

Bu dizinde Python 3.12 ve NumPy 2.3.5 ile çalıştırın.

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

İki çalıştırmanın çıktısı aynı ortamda bayt düzeyinde eşleşti. [Sonuç dosyası](sonuc.json) her başlangıcın sayımlarını ve toplu değerleri içerir.
