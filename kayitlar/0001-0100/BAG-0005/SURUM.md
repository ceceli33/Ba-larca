## Hangi durumda ikinci duyu yeni bilgi sağlıyor?

**BAG-0005 · R01 · 28 Aralık 2026** · DK5-T01–DK5-T10

Aynı 160 uyarı hakkıyla önceki güven puanı 232 hatanın 103’ünü, öğrenilen hata tahmini 149’unu yakaladı. Ayrı bir sınamada yalnız sesle 640 kararın 505’i doğruydu. 160 ek görüntüyü beklenen kazanca göre seçince 554, sonradan denenen belirsizlik kuralıyla 568 doğru karar elde edildi.

Bir duyudan üretilen tahmini bağımsız bir gözlem gibi yazmak gerçek düzeltmeyi geciktirdi. Dört deneyin her biri ayrı bir mekanizmayı sınadı.

### Bağımsız CPU tekrarı

Sürüme eklenen tek deneylik ZIP’i çıkarıp `BAG-0005` klasörüne geçin. Python 3.12 kullanın. İlk çalıştırmada FSDD v1.0.10 arşivi GitHub’dan alınır. Yerel kayıtlarınız varsa **FSDD_RECORDINGS** değişkenini recordings klasörüne ayarlayarak çevrimdışı çalışabilirsiniz. Betik yalnızca sabit revizyondaki dosyaları doğrular. Yeni ölçüm tabloları ve ağlar yerelde üretilir.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney defteri](https://github.com/ceceli33/Ba-larca/blob/bag-0005-r01/kayitlar/0001-0100/BAG-0005/README.md) · [Ölçümler](https://github.com/ceceli33/Ba-larca/blob/bag-0005-r01/kayitlar/0001-0100/BAG-0005/merkez/secim.json) · [Yöntem](https://github.com/ceceli33/Ba-larca/blob/bag-0005-r01/kayitlar/0001-0100/BAG-0005/merkez/RAPOR.md) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0005-r01/kayitlar/0001-0100/BAG-0005/veri/VERI.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0005-r01/LICENSE.md)
