## Alt ve üst frekans sınırları ne zaman işe yarıyor?

**BAG-0006 · R01 · 29 Aralık 2026** · DK6-T01–DK6-T10

Uç frekanslarda parazit varken 180–3.000 Hz aralığını korumak, 80 eski ses içinde doğru ilk aday sayısını 58’den 80’e çıkardı. Ağ bu doğru adayların yalnızca 47’sine yeterince güvendi. İkinci konuşmacı grubunda ilk aday 42’den 80’e, doğru kabul 0’dan 71’e çıktı.

Beyaz gürültüde ve rakip konuşmada aynı filtre yetersiz kaldı. Sınırların dışında kalan yararlı ses ayrıntıları da kaybolabiliyor.

### Bağımsız CPU tekrarı

Sürüme eklenen tek deneylik ZIP’i çıkarıp `BAG-0006` klasörüne geçin. Python 3.12 kullanın. İlk çalıştırmada FSDD v1.0.10 arşivi GitHub’dan alınır. Yerel kayıtlarınız varsa **FSDD_RECORDINGS** değişkenini recordings klasörüne ayarlayarak çevrimdışı çalışabilirsiniz. Betik yalnızca sabit revizyondaki dosyaları doğrular. Yeni ölçüm tabloları ve ağlar yerelde üretilir.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney defteri](https://github.com/ceceli33/Ba-larca/blob/bag-0006-r01/kayitlar/0001-0100/BAG-0006/README.md) · [Ölçümler](https://github.com/ceceli33/Ba-larca/blob/bag-0006-r01/kayitlar/0001-0100/BAG-0006/frekans/sonuc.json) · [Yöntem](https://github.com/ceceli33/Ba-larca/blob/bag-0006-r01/kayitlar/0001-0100/BAG-0006/frekans/RAPOR.md) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0006-r01/kayitlar/0001-0100/BAG-0006/veri/VERI.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0006-r01/LICENSE.md)
