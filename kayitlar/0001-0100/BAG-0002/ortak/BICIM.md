# DK2-T01 · Altı görüntü biçimi, aynı rakam

[El yazısı rakam veri kümesinin](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) son 547 örneğini özgün sırasında kullandık. Her biri 8 × 8 tek kanallı bir görüntü. Her örneği altı ayrı biçimde [Pillow](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html) ile bellekte dosyaya yazıp yeniden açtık. Toplam 3.282 dosya oluştu. Piksel verisi diske kaydedilmedi.

Özgün 0–16 düzeylerini 0–255 aralığına yaydık. Dosyayı açınca ters dönüşümde ara değerleri doğrusal olarak hesapladık. Böylece kayıpsız örnekler ilk değerlerine tam döndü, kayıplı biçimlerde küçük bozulmalar yuvarlanarak silinmedi.

| Dosya biçimi | 547 dosyanın toplam baytı | Tüm pikselleri aynı kalan görüntü | Ortalama mutlak hata, 0–16 |
|---|---:|---:|---:|
| PNG | 66.844 | 547 | 0 |
| JPEG, kalite 60 | 196.620 | 0 | 0,5241 |
| BMP | 624.674 | 547 | 0 |
| WebP, kalite 60 | 52.048 | 0 | 0,2269 |
| TIFF, sıkıştırmasız | 101.742 | 547 | 0 |
| GIF, tek kare | 69.791 | 547 | 0 |

Ham 8 bitlik 547 görüntü toplam 35.008 bayt tutuyor. Her küçük dosyanın ayrıca başlığı var. Sonuçlar Pillow 13.0.0 ve WebP 1.6.0 ile alındı. Kodlayıcı sürümü ve ayarları değişirse dosya boyutları da değişebilir. İki biçimdeki 60 değeri aynı görüntü kalitesini garanti etmez.

[Deney modülü](bicimler.py) aynı tahmin işlevini önce ham diziye, sonra geri açılan her biçime uygular. `raw.correct` başlangıç isabetini, `formats` içindeki `correct` doğru rakam sayısını, `changed_predictions` kararı değişen örnek sayısını verir. Pikselin değişmesi rakamın yanlış okunduğu anlamına gelmez.

**Sınır.** Bu sınama farklı dosya biçimlerini ortak piksel girdisine çevirmeyi ölçüyor. Renkli internet fotoğrafları, belgelerdeki yazılar, animasyonlar, karmaşık sahneler ve web ölçeğinde veri toplama burada sınanmadı. Bu boyutlarda görülen dosya maliyeti büyük fotoğraflara genellenemez.
