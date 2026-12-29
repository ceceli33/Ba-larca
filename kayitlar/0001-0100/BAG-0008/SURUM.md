## Kısa bir izden aynı söyleyiş bulunabilir mi?

**BAG-0008 · R01 · 29 Aralık 2026** · DK8-T01–DK8-T10

Alt frekansları daha dar aralıklara ayıran 16 bantlı iz, ayrılan gruptaki 240 eski sorgunun 203’ünü doğru kabul etti. 240 yeni sorgudan üçü eski sanıldı. Toplam 440/480 doğru karar elde edildi. Galeri ile yeni söyleyişler yer değiştirince 445/480 doğru çıktı.

Dalgayı %1 uzatıp perdesini de değiştirince doğru eski kabulü 1/240’a indi. Ek arama bunu 179’a çıkardı, ancak 18 yeni sorguyu eski sandı.

### Bağımsız CPU tekrarı

Sürüme eklenen tek deneylik ZIP’i çıkarıp `BAG-0008` klasörüne geçin. Python 3.12 kullanın. İlk çalıştırmada FSDD v1.0.10 arşivi GitHub’dan alınır. Yerel kayıtlarınız varsa **FSDD_RECORDINGS** değişkenini recordings klasörüne ayarlayarak çevrimdışı çalışabilirsiniz. Betik yalnızca sabit revizyondaki dosyaları doğrular. Yeni ölçüm tabloları ve ağlar yerelde üretilir.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney defteri](https://github.com/ceceli33/Ba-larca/blob/bag-0008-r01/kayitlar/0001-0100/BAG-0008/README.md) · [Ölçümler](https://github.com/ceceli33/Ba-larca/blob/bag-0008-r01/kayitlar/0001-0100/BAG-0008/tepe/sonuc.json) · [Yöntem](https://github.com/ceceli33/Ba-larca/blob/bag-0008-r01/kayitlar/0001-0100/BAG-0008/tepe/RAPOR.md) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0008-r01/kayitlar/0001-0100/BAG-0008/veri/VERI.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0008-r01/LICENSE.md)
