# Atıf, sürüm ve kaynaklar

[Özet](README.md) · [Deney tasarımı](DENEY.md) · [Bağlarca lisansı](https://github.com/ceceli33/Ba-larca/blob/main/LICENSE.md) · [AVUL lisansı](avul/LICENSE.md)

## Önerilen atıf

Akbaş, Mustafa (2027). *Bağlarca 9 ve AVUL M28-C. İşaretli olay belleğinden seçici koruma kararına*. AkbasCore AI, BAG-0012, R01, 2 Ocak 2027. Araştırma yazılımı ve yöntem kaydı. [Sabit sürüm](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0012-r01).

```bibtex
@software{akbas2027bag0012,
  author = {Akbaş, Mustafa},
  title = {Bağlarca 9 ve AVUL M28-C. İşaretli olay belleğinden seçici koruma kararına},
  version = {BAG-0012 R01},
  year = {2027},
  month = jan,
  publisher = {AkbasCore AI},
  url = {https://github.com/ceceli33/Ba-larca/releases/tag/bag-0012-r01}
}
```

Araştırma fikri ve yönü Mustafa Akbaş’a aittir. Özellikle iyi bulunan parçaları ayırıp kalan yapıyı bunların çevresinde yeniden kurma önerisi M28-C’nin görev tasarımına kaynaklık etmiştir. Kod, deney tekrarı, metin ve şekillerin hazırlanmasında yapay zekâ desteği kullanıldı. Yazar bilgisi proje beyanıdır. Git geçmişi sürüm izini, `SHA256SUMS` dağıtılan dosyaların bütünlük denetimini sağlar.

## Hangi kaynaklar kullanıldı?

- Önceki kamuya açık [Bağlarca 8 mimarisi](https://github.com/ceceli33/Ba-larca/blob/17f213f613d47b18064e3e083fe4aa4a006e4217/surumler/0.001/Baglarca_8/MIMARI.md) ve [BAG-0011](https://github.com/ceceli33/Ba-larca/tree/17f213f613d47b18064e3e083fe4aa4a006e4217/kayitlar/0001-0100/BAG-0011/) farklı araştırma sorularına aittir. BAG arşiv numarası bellek modelinin sürümüyle eşleşmek zorunda değildir.
- 1 Ocak 2027 tarihli Bağlarca 9 deneyindeki [çekirdek](bg9/model.py), [korumalı sürüm](bg9/koruma.py) ve [sentetik üreteç](bg9/data.py) özgün halleriyle kullanıldı. Tekrar, ana sorgu koşullarının bir alt kümesini kapsar. Hazır kayıt dosyası dağıtılmıyor.
- [AVUL M28-C](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/) kaydı `2c02046912dc1947e7afa694f1b3e39fd7e18510` sürümüne sabitlenmiştir. [Kod özetleri](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/SHA256SUMS), [ön kayıt](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/kod/KABUL.md), [ağırlık özetleri](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/kod/DONDU.sha256) ve [ölçümler](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/sonuc/) karşılaştırma için kullanılabilir. `avul/motor`, eğitim ve sınav üreteçleri, bellek köprüsü, `EGIT.py` ile 10 ve 22 numaralı denetimler o sürümden alınmıştır.
- BAG-0012’ye özgü [ipucuyla arama tekrarı](bg9/denetle.py), [bağlam kontrolü](bg9/ayrim.py) ve [ağ denetimi](avul/denetle.py) hazır ağırlık ya da dış veri indirmez. `avul/denetle.py` özgün `init` ve `update` işlevlerini aynı sırada çağırır. Tam M28-C arşivini yeniden kurmak için [AVUL kılavuzunu](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/) izleyin.
- [Şekiller](sekiller.py) [eğitimden elde edilen sayısal izden](kanit/avul.json) üretilir. Grafikler açıklayıcıdır. Bilimsel karşılaştırmada yuvarlanmış çizim yerine kodla yeniden hesaplanan sonuçlar esas alınmalıdır.

## Yöntemin literatürdeki yeri

1. R. Penrose (1955). [A generalized inverse for matrices](https://doi.org/10.1017/S0305004100030401). *Mathematical Proceedings of the Cambridge Philosophical Society*, 51(3). [Bellek bölümündeki](BELLEK.md) sözde ters işleminin matematiksel temelidir.
2. L. Personnaz, I. Guyon ve G. Dreyfus (1986). [Collective computational properties of neural networks. New learning mechanisms](https://doi.org/10.1103/PhysRevA.34.4217). *Physical Review A*, 34, 4217–4228. İzdüşüm yoluyla örüntü saklama açısından ilişkilidir. Buradaki seyrek dörtlülerin bulunması ve bayt düzeyinde yeniden açılması ayrıca sınanmalıdır.
3. M. Zaheer ve arkadaşları (2017). [Deep Sets](https://proceedings.neurips.cc/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html). *Advances in Neural Information Processing Systems*, 30. [Geçmiş özeti](MOTOR.md) gibi sıra değişimlerinden etkilenmeyen işlemler için kavramsal karşılaştırma sağlar.

Bu kaynaklar ilgili yöntemlerin geçmişini gösterir. BAG-0012’ye ait sayılar bu paketteki koddan gelir. Öncelik, biyolojik eşdeğerlik veya diğer mimarilere genel üstünlük iddiası kurulmamıştır.

**Araştırma devam ediyor.**
