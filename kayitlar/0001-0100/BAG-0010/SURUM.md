## İki kaynak aynı yanlışı yaparsa ne olur?

**BAG-0010 · R01 · 29 Aralık 2026** · DK10-T01–DK10-T10

Bellek benzetiminde farklı bir yoldan gelen gecikmeli sonuç, 1.024 yanıltıcı olayda yanlış kalıcı yazmayı 877’den 41’e indirdi. Yararlı olaylardaki doğru yazma da 874’ten 863’e düştü. Ayrı ses deneyinde hız ve perde değişirken iki grubun doğru eski kabulleri 84 ve 79’dan 167 ve 140’a çıktı.

Ortak hata gecikmeli kaynağa da ulaştığında 866 yanlış kayıt yazıldı. Olağan ses hızında önceki yöntemin üstün olduğu koşullar sürdü.

### Bağımsız CPU tekrarı

Sürüme eklenen tek deneylik ZIP’i çıkarıp `BAG-0010` klasörüne geçin. Python 3.12 kullanın. İlk çalıştırmada FSDD v1.0.10 arşivi GitHub’dan alınır. Yerel kayıtlarınız varsa **FSDD_RECORDINGS** değişkenini recordings klasörüne ayarlayarak çevrimdışı çalışabilirsiniz. Betik yalnızca sabit revizyondaki dosyaları doğrular. Yeni ölçüm tabloları ve ağlar yerelde üretilir.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney defteri](https://github.com/ceceli33/Ba-larca/blob/bag-0010-r01/kayitlar/0001-0100/BAG-0010/README.md) · [Ölçümler](https://github.com/ceceli33/Ba-larca/blob/bag-0010-r01/kayitlar/0001-0100/BAG-0010/ani/sonuc.json) · [Yöntem](https://github.com/ceceli33/Ba-larca/blob/bag-0010-r01/kayitlar/0001-0100/BAG-0010/ani/RAPOR.md) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0010-r01/kayitlar/0001-0100/BAG-0010/veri/VERI.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0010-r01/LICENSE.md)
