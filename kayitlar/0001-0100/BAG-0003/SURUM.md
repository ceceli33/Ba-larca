## Bir rakamı tanımak, aynı el yazısını tekrar bulmaya yetiyor mu?

**BAG-0003 · R01** · 28 Aralık 2026 · DK3-T01–DK3-T10

500 el yazısının her birini sekiz kez hafif gürültü ekleyerek aradık. Her sorgunun karşılığı arşivdeydi. Dört baytlık üç iz aynı bütçede farklı sonuçlar verdi.

| İz | Doğru | Yanlış | Ret |
|---|---:|---:|---:|
| Sözcük seçmeyi öğrenen ağın çıkış işaretleri | 373 | 1.893 | 1.734 |
| Sözcük tahmini ve görsel ayrıntı | 2.577 | 501 | 922 |
| Görsel ayrıntı için rastgele izdüşüm | 3.062 | 328 | 610 |

**Karar.** Tekil olayı ararken görsel ayrıntıyı koruyun. Ayrı bir yapay ses ve görüntü deneyinde kayıp duyunun özeti iki yönde de 1.024 sorgunun 1.000'inde doğru bulundu. Bir işareti farklı yeni olayların tamamı eski sanıldı. Eğitim dışındaki iki konuşmacının ilk 60 kaydında 48 doğru hedefine ulaşılamadı. Bu sonuçlar otomatik anı güncellemesini desteklemiyor.

**Tekrar.** Bağımsız ZIP'i açıp `BAG-0003` dizininde Linux ve Python 3.12 ile çalıştırın. Ağırlıklar dağıtılmıyor. Kod modeli geçici dizinde eğitir, kayıtlı SHA-256 özetiyle doğrular ve sonraki denetimlerde bu modeli kullanır.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney raporu](https://github.com/ceceli33/Ba-larca/blob/bag-0003-r01/kayitlar/0001-0100/BAG-0003/README.md) · [Olay sayımları](https://github.com/ceceli33/Ba-larca/blob/bag-0003-r01/kayitlar/0001-0100/BAG-0003/olay.json) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0003-r01/kayitlar/0001-0100/BAG-0003/veri/VERI.md) · [Proje lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0003-r01/LICENSE.md)

Jakobovski ve Free Spoken Digit Dataset katkıcılarının seslerinden türetilen üç CSV [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamındadır.
