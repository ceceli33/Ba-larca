## Ağ kendi yanılgısını nasıl düzeltiyor?

**BAG-0011 · R01 · 29 Aralık 2026** · DK11-T01–DK11-T10

Ana grupta 55 yanlış eylem beklentisi ve üç hatalı içerik düzeldi. Sistem bu sırada altı sağlam kaydı bozdu. Ayrı 12 grupta sekiz eylemden sonra yalnız şüpheli durumlarda 16’ya tamamlamak 824 hatanın 800’ünü düzeltti ve 10.437 sağlam kaydın ikisini bozdu. 11.261 kayıtta 26 hata kaldı. Hiçbir anı silinmedi.

İki ölçüm aynı yönde sistematik hata taşıdığında toplam hata 824’ten 849’a yükseldi. Bu deney aynı olaya yeniden erişilebilen yapay bir ortamda yapıldı.

### Bağımsız CPU tekrarı

Sürüme eklenen tek deneylik ZIP’i çıkarıp `BAG-0011` klasörüne geçin. Python 3.12 kullanın. Yapay ortam ve gerekli önceki bellek kodu paketin içinde. NumPy kurulduktan sonra çevrimdışı çalışır. Veriler ve ağlar geçici dizinde üretilir.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney defteri](https://github.com/ceceli33/Ba-larca/blob/bag-0011-r01/kayitlar/0001-0100/BAG-0011/README.md) · [Ölçümler](https://github.com/ceceli33/Ba-larca/blob/bag-0011-r01/kayitlar/0001-0100/BAG-0011/out/ek.json) · [Yöntem](https://github.com/ceceli33/Ba-larca/blob/bag-0011-r01/kayitlar/0001-0100/BAG-0011/hata.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0011-r01/LICENSE.md)
