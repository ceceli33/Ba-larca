## Aynı rakamın farklı yazı ve ses kayıtlarını ayırabilir miyiz?

**BAG-0004 · R01 · 28 Aralık 2026** · DK4-T01–DK4-T10

80 olayın her biri 2 bayt başlık, 7 bayt el yazısı izi ve 7 bayt ses izi içeriyor. 1.280 baytlık galeri, 100.443 baytlık ortak modelle okunuyor. Gerçek yazılar ve İngilizce rakam sesleri aynı rakam içinde yapay olarak eşlendi.

| İkinci grupta 320 sorgu başına | Olağan | Zor |
|---|---:|---:|
| Doğru kayıt ve doğru saklanan kavram | 291 | 76 |
| Tamamen yeni çiftin yanlış kabulü | 12 | 10 |
| Farklı iki eski olayın birleşimine yanlış kabul | 1 | 20 |

Her koşul 80 örneğin dörder gürültülü tekrarını içeriyor. İlk grupta aynı yöntemin tamamen yeni çiftleri yanlış kabulü 53/320 oldu. Yalnız ses yeniyse ikinci grupta 36/320 yanlış kabul var. Kalıcı anı güncellemesi ve AVUL’a aktarım için sonuçlar yetersiz.

**Çevrimdışı tekrar.** BAG-0004 dizininde, bağımlılıklar kurulduktan sonra yedi sonuç dosyası ile iki modelin ve iki galerinin SHA-256 özetleri denetlenir. Bu ikili dosyalar geçici bir kopyada üretilir. Yayıma dahil edilmediler.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney raporu](https://github.com/ceceli33/Ba-larca/blob/bag-0004-r01/kayitlar/0001-0100/BAG-0004/README.md) · [T10 sayımları](https://github.com/ceceli33/Ba-larca/blob/bag-0004-r01/kayitlar/0001-0100/BAG-0004/ortak/kontrol.json) · [Veri kaynakları ve CC BY-SA 4.0](https://github.com/ceceli33/Ba-larca/blob/bag-0004-r01/kayitlar/0001-0100/BAG-0004/veri/VERI.md) · [Kod lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0004-r01/LICENSE.md)
