## İkinci kez dinlemenin bedeli ne?

**BAG-0007 · R01 · 29 Aralık 2026** · DK7-T01–DK7-T10

Ek deneyde ağ bir sesi kabul etme, reddetme veya yeniden dinleme seçeneklerine puan verdi. 120 ek ölçümle 480 sorguda doğru karar sayısı 471’den 473’e çıktı. 240 eski sorgunun 236’sı tanındı. 240 yeni sorgunun üçü eski sanıldı.

Ses düzeyi 2 dB yükseldiğinde doğru eski kabulü 236’dan 51’e düştü. Bu nedenle sonuç girdi düzeyine duyarlı.

### Bağımsız CPU tekrarı

Sürüme eklenen tek deneylik ZIP’i çıkarıp `BAG-0007` klasörüne geçin. Python 3.12 kullanın. İlk çalıştırmada FSDD v1.0.10 arşivi GitHub’dan alınır. Yerel kayıtlarınız varsa **FSDD_RECORDINGS** değişkenini recordings klasörüne ayarlayarak çevrimdışı çalışabilirsiniz. Betik yalnızca sabit revizyondaki dosyaları doğrular. Yeni ölçüm tabloları ve ağlar yerelde üretilir.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney defteri](https://github.com/ceceli33/Ba-larca/blob/bag-0007-r01/kayitlar/0001-0100/BAG-0007/README.md) · [Ölçümler](https://github.com/ceceli33/Ba-larca/blob/bag-0007-r01/kayitlar/0001-0100/BAG-0007/ortak/dinle.json) · [Yöntem](https://github.com/ceceli33/Ba-larca/blob/bag-0007-r01/kayitlar/0001-0100/BAG-0007/ortak/RAPOR.md) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0007-r01/kayitlar/0001-0100/BAG-0007/kaynak/veri/VERI.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0007-r01/LICENSE.md)
