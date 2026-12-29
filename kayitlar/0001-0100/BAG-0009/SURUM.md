## Tüm sesleri yeniden ölçmek gerekiyor mu?

**BAG-0009 · R01 · 29 Aralık 2026** · DK9-T01–DK9-T10

160 yeni ses kaydından üretilen 480 sorgunun 60’ında ikinci ölçüm istendi. Doğru karar sayısı 443’ten 449’a çıktı. Öğrenilen bant sınırları beyaz gürültüde beş eski kaydı daha tanırken tüm parazitler birlikte sayıldığında üç net doğru kaybetti.

Hız değişimi, perde ve ortak ölçüm hatası hâlâ sorunlu. Ek ölçüm aynı sesin başka bir parazitle tekrar gözlenebildiğini varsayıyor.

### Bağımsız CPU tekrarı

Sürüme eklenen tek deneylik ZIP’i çıkarıp `BAG-0009` klasörüne geçin. Python 3.12 kullanın. İlk çalıştırmada FSDD v1.0.10 arşivi GitHub’dan alınır. Yerel kayıtlarınız varsa **FSDD_RECORDINGS** değişkenini recordings klasörüne ayarlayarak çevrimdışı çalışabilirsiniz. Betik yalnızca sabit revizyondaki dosyaları doğrular. Yeni ölçüm tabloları ve ağlar yerelde üretilir.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney defteri](https://github.com/ceceli33/Ba-larca/blob/bag-0009-r01/kayitlar/0001-0100/BAG-0009/README.md) · [Ölçümler](https://github.com/ceceli33/Ba-larca/blob/bag-0009-r01/kayitlar/0001-0100/BAG-0009/son/main.json) · [Yöntem](https://github.com/ceceli33/Ba-larca/blob/bag-0009-r01/kayitlar/0001-0100/BAG-0009/beyaz/RAPOR.md) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0009-r01/kayitlar/0001-0100/BAG-0009/veri/VERI.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0009-r01/LICENSE.md)
