# Bağlarca 5 · Bir kavramın 28 baytı

Mustafa Akbaş · AkbasCore AI · Bağlarca 0.001 · M08–M10 ile bütünleşik tasarım · 1 Ocak 2027

**Bir kök, −128 ile 127 arasında 28 işaretli tam sayıyla saklanıyor.** Her sayı bir bayt. Yakınlık bu sayıların birlikte oluşturduğu yön üzerinden ölçülüyor. Özgün bütünleşik modelde 48 kökün vektör matrisi 48 × 28 = 1.344 bayt. Sözcük adları ayrıca 283 bayt. Duyu prototipleri, dil ağları ve bellek bu hesaba dahil değildir.

[Çekirdek](baglarca5.py) · [Kavram eğitimi](vektor_egit.py) · [Mimari ayrıntıları](MIMARI.md) · [Önceki mimari](../AVUL_0007_REV2/) · [Atıf](ATIF.bib) · [Lisans](../../../LICENSE.md)

![Bağlarca 5. Üç yapay kavramın 28 koordinatı, metin ve duyu yolları, satır eşleme ve dış dizin çıkışı](mimari.svg)

## Deneyi kendi bilgisayarınızda çalıştırın

Python 3.12.16 ve NumPy 2.3.5 ile CPU üzerinde denendi. Bu klasörde aşağıdaki komutları çalıştırın. Kurulumdan sonra bağlantı gerekmiyor.

```bash
python -m pip install -r requirements.txt
sha256sum --quiet -c SHA256SUMS
python -B -m unittest -v
python -B vektor_egit.py
```

Son komut üç uydurma sözcük için dört kısa metinden birer vektör öğrenir. Bunların ikisinde mavi renk anlatılır. Üçüncüsünde dal ve fidan anlatılır. Örneğin ilk satır şu 28 sayıdır.

```text
-28 -33 31 17 15 24 -1 9 44 -18 28 42 16 5
-17 12 -18 -20 -29 0 -26 26 -1 15 28 -3 -24 21
```

Bu örnekte ilk iki satırın kosinüs benzerliği yaklaşık 0,621, ilk ve üçüncü satırlarınki 0,003 çıktı. Bunlar seçilen kısa metinlerin sonucudur. Genel Türkçe anlama başarısını ölçmez.

## Kendi kavramlarınızla deneme

```python
from vektor_egit import egit
from baglarca5 import Bag

adlar, satirlar = egit({
    "çini": ["renkli desen", "sırlı yüzey", "mavi çiçek", "seramik karo"],
    "mozaik": ["küçük parçalar", "renkli taşlar", "yüzey deseni", "renkli cam"],
    "ritim": ["düzenli vuruş", "ses dizisi", "zaman aralığı", "vuruş tekrarı"]
})
bag = Bag(adlar, satirlar)
v = bag.vektor("ÇİNİ")
print(v.dtype, v.nbytes, v.tolist())
print(bag.yakin(v, 3))
```

Eğitimde köklerin ekleme sırası, dört metin ve rastgele başlangıç korunur. `Bag.vektor` tam adla çağrıldığında ilgili öğrenilmiş satırı getirir. Tanınmayan ad için `None` döner. Çekimli sözcük çözümü ve duyu girişi için [Dil8 ve kanal parametreleri](MIMARI.md) gerekir.

## Neyi doğruladık?

- 10 açık test, vektör boyutunu, Türkçe harfleri, kosinüs sırasını, çelişen duyu kanallarını, ret koşullarını, giriş sınırlarını ve eğitim tekrarını sınar.
- M05’ten M10’a kadar altı pakette aynı 48 kökün ad sırası ve kavram matrisi korunmuştur. Yayımlanan kavram eğitimi, özgün girdilerle yerel kontrolde 1.344 baytın tamamını yeniden üretti.
- Bağlarca 5 çekirdeği özgün M10 işlevleriyle yapılan 1.213 yerel karşılaştırmada aynı çıktıyı verdi. Bu sayı sınıflandırma doğruluğunu ölçmez.
- Depodaki açık örnek kendi metinleriyle çalışır. Özgün eğitim metinleri, öğrenilmiş kavram satırları ve ağ katsayıları paylaşılmadı. Yerel eşdeğerlik kontrolleri bu dosyalara erişilmeden dışarıdan tekrarlanamaz.

## Sürümün kapsamı

Bağlarca 5, AVUL X içinde M08 ile birleştirilen, M09 ve M10’da korunan dil yoludur. Önceki duyu ve erişim deneyleri [sürüm dizininde](../) korunuyor. [M11/J12](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/d73769ec6f5910332964d0e47e724329d60b341e/deneyler/M11_J12) ayrı bir sayısal kural deneyidir. M11’in girişleri sekiz örnek ve bir sayısal sorgudur. Bu deney Bağlarca 5’in dil veya duyu başarısı için kanıt oluşturmaz.
