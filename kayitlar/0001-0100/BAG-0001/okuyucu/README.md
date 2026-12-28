# DKA1 için küçük C99 okuyucusu

Bu örnek önceden hesaplanmış bir imzayı kullanarak 4 bitlik olay belleğini tarar. Kamerayı, mikrofonu veya sinir ağını çalıştırmaz. Kalıcı dosyadaki her satırı bir kez okur. Eşleme veya ret yanıtı vermeden önce bütün dosyanın CRC-32 değerini kontrol eder.

## Örnek

C derleyicisi içeren bir Linux ortamında `BAG-0001` dizininde çalıştırın. Derlenen uygulama geçici konumdadır. Android telefon üzerinde derleme ve ölçüm yapılmadı.

```sh
work=$(mktemp -d)
cc -std=c99 -Os okuyucu/oku.c -o "$work"/oku
"$work"/oku sonuc/oran_4096.avb image 8888887787778878ffffffff
"$work"/oku sonuc/oran_4096.avb audio 595949e8f9797794ab7656575845575b
```

İlk örnek `0 595949e8f9797794ab7656575845575b`, ikincisi `0 8888887787778878ffffffff` döndürür. İki ipucu da deneme dosyasının ilk satırından alındı. Bu, kayıt okuma örneğidir. Yeniden algılanan bir sinyaldeki başarıyı ölçmez.

## Biçim ve karar

- DKA1 sürüm 2, 4 bit, 64 bayt başlık, satır başına 32 bayt. Diğer sürümler kabul edilmez. Dosya küçük uçlu tamsayı ve IEEE 754 binary32 eşik kullanır. Her imza baytında önce yüksek, sonra düşük dörtlü okunur.
- Satırın ilk baytı geçerlilik, takip eden üç baytı yarım saniye cinsinden zaman adımıdır. 12 bayt görüntü, 16 bayt ses koduna ayrılır. Bir ipucu için geçerli uzunluklar sırasıyla 24 ve 32 onaltılık karakterdir. Yalnız iki duyunun birlikte bulunduğu, bayrağı 3 olan kayıtlar adaydır.
- Her adayın fark kareleri tamsayı olarak toplanır. En iyi iki uzaklıktan küçüğünün büyüğüne oranı float32 olarak hesaplanır. Oran dosyada o duyu için kayıtlı eşikten kesin olarak küçük olmalıdır. İki adaydan azı bulunursa, en küçük uzaklıkta eşitlik varsa veya eşik aşılırsa ya da eşiğe eşitse çıktı `RET` olur. Aksi halde zaman adımı ve karşı duyunun kodu yazılır.
- Başarılı okuma ve geçerli ret için çıkış kodu 0, geçersiz sorgu için 1, okuma ya da biçim hatası için 2. CRC-32 kazara bozulmayı saptamak içindir.

## Doğrulama

```sh
python3 -B okuyucu/karsilastir.py sonuc/oran_4096.avb
```

Betik örnek dosyanın ana dizininin bir üstünde `bellek.py` arar. Ayrı konumdaysa ikinci argümanla bu Python dosyasının yolunu verin. NumPy ve C derleyicisi gerekir. Betik derleyicinin çıktısını geçici dizine yazar ve işlem sonunda temizler.

Sınanan örneğin SHA-256 değeri `89334faf848c839da29647f9c139b7725b357c9498ed0f43d19be79174aa02b3`. Her duyuda aynı kayıtlar, bozulan kopyalar ve yeni rastgele ipuçları için 125'er sorgu yapıldı. Python ve C çıktıları görüntüde 375/375, seste 375/375 eşleşti. Bu karşılaştırma retleri de içeriyor. Görüntüde 176, seste 125 ret vardı. 23 geçersiz dosya veya komut beklendiği gibi reddedildi. Sekiz ek sınır denemesi az aday, tek duyulu satır, eşik eşitliği, eşiğin bir ölçüm birimi üstü, halka devri, en büyük zaman damgası ve eşit puanları kapsadı.

## Yerel maliyet

GCC 14.2, Linux x86-64, `-Os`. Kodun satır ve başlık tamponları toplam 96 bayt. Ek olarak en iyi karşı imzaya ve sorguya 16'şar bayt ayrılır. Uygulama kendisi dinamik bellek ayırmaz. Standart kütüphanenin dosya tamponu ve çalışma ortamı ek bellek kullanabilir.

```sh
work=$(mktemp -d)
cc -std=c99 -Os -Wall -Wextra -Werror -pedantic -fstack-usage -c okuyucu/oku.c -o "$work"/oku.o
cc "$work"/oku.o -o "$work"/oku
size "$work"/oku.o "$work"/oku
cat "$work"/oku.su
```

Yerel derleyici, ana işlev için 224 bayt ve çağırdığı yerel yardımcıların her biri için 8 bayt yığın bildirdi. Nesne dosyasının GNU size ile bildirilen text bölümü 1.598 bayt. Dinamik bağlantılı yürütülebilir dosya diskte 16.624 bayt. Bunlar mobil uygulamanın boyutu veya toplam RAM tüketimi değildir. Çıktılar derleyici, mimari ve sistem kütüphanesine göre değişebilir.
