# Bağlarca · BAG-0003 · Ortak kavram, tekil olay ve gerektiğinde hatırlama

28 Aralık 2026 · Derin Kod Araştırma Hattı · DK3-T01–DK3-T10 · R01

**Bir rakamın adını seçmeyi öğrenen ağ, aynı rakamın farklı el yazılarını birbirine karıştırdı.** Hafif gürültülü 4.000 sorguda ağın dört baytlık izi 373 kez doğru yazıyı buldu. Aynı alanda piksel ayrıntısını koruyan rastgele izdüşüm 3.062 doğru verdi. Sekiz kez sorgulanan 500 yazının tamamı arşivdeydi. Paylaşılan model, izdüşüm matrisi ve arşiv adresleri dört bayta dahil değildir.

**Karar.** Kavramı ve bir olayı diğerlerinden ayıran ayrıntıyı ayrı ölçmeye devam ediyoruz. Bir işareti farklı yeni olayların eski sanılması, yeni konuşmacılarda hedefin kaçması ve soru cümlelerinin hareket izni üretmesi çözülmedi. Otomatik anı güncellemesi ve AVUL'a aktarım için erken.

[Önceki kayıt](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0002-r01) · [Deney planı](PLAN.md) · [Ek denetim planı](DENETIM_PLANI.md) · [Veri ve atıf](veri/VERI.md) · [Sürüm](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0003-r01)

## Çalıştırma

ZIP'i çıkarıp `BAG-0003` dizinine geçin. Sınanan ortam Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 ve scikit-learn 1.8.0. Kurulumdan sonra deneyler çevrimdışı olarak CPU'da çalışır. Önceki kayıtlara, ham seslere veya GPU'ya gerek yoktur.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Çalıştırıcı](tekrarla.py) geçici dizinde dokuz sonuç dosyası üretir ve her birini kayıtlı JSON içeriğiyle karşılaştırır. Ağırlıklar pakete alınmadı. T02, 3101 başlangıcındaki üçlü sahnelerden 69.715 baytlık modeli yeniden üretir. Kaydedilmiş SHA-256 özeti eşleşirse [atama denetimi](denetim.py) ve [tekil olay sınaması](olay.py) aynı geçici modeli okur. İşlem bittiğinde geçici dosyalar silinir. Beklenen son satır “On oturum ve ek denetimler tamamlandı.” şeklindedir. Sayısal kitaplık veya işlemci değişirse yuvarlama farkları oluşabilir.

## On oturumun bulguları

| Tur | Soru ve bulgu | Yöntem ve sayım |
|---|---|---|
| 01 | 16 baytlık ortak ağ izi ana koşulda 128 baytın her kümede bir doğru gerisinde kaldı. | [Ortak ağ](ortak/RAPOR.md) · [Sayımlar](ortak/sonuc.json) |
| 02 | Üçlü kümelerden sözcük seçilebildi. Aynı kümelerle basit ortalama ağdan daha iyiydi. | [Eğitim](ortak/deney.py) · [Model denetimi](tekrarla.py) |
| 03 | 160 baytlık tek kayıtta değişen ilgiyi bir piksel kayma bozdu. | [Görüntü ve ses](duyu/RAPOR.md) · [Sayımlar](duyu/sonuc.json) |
| 04 | İki eğitim dışı konuşmacıda aday 42/60, basit kontrol 46/60. Hedef 48. | [Yeni sesler](ses_kontrol.json) · [Son 80](denetim.json) |
| 05 | Yeni birleşimde 84/84, öğrenilmemiş çekimlerde 77/84 tam doğru. | [Türkçe](anlam/RAPOR.md) · [Sayımlar](anlam/sonuc.json) |
| 06 | Her yönde 1.000/1.024 doğru özet. En yakın yeni örneklerin tamamı eski sanıldı. | [Bellek](uyku/RAPOR.md) · [Sayımlar](uyku/sonuc.json) |
| 07 | Toplu dönüşte grup, kısmi dönüşte yerel güncelleme önde. | [Süreç](uyku/deney.py) · [Ayrıştırma](uyku/RAPOR.md) |
| 08 | İçeriden çağrılan konumun iki duyusunu birlikte ayırma kolayda 288/288, zorda 96/288. | [Duyusal çağırma](anlam/RAPOR.md) · [Karşı örnekler](ifade.json) |
| 09 | Dört bağın tamamını korumada temiz 16 baytlık açık tablo, üst üste kodlamayı geçti. | [Bağlar](aykiri/RAPOR.md) · [Sayımlar](aykiri/sonuc.json) |
| 10 | Sözcük ve örnek ayrıldı. 500 el yazısı için 4.000 hafif gürültülü sorguda dört baytlık ağ izi 373, görsel izdüşüm 3.062 doğru verdi. | [Denetim](ortak/RAPOR.md) · [Sayımlar](olay.json) |

## Yöntem ve sınırlar

- Ağlar 400 yapay sahnede, karışık sırada sunulan el yazılarını ve İngilizce sesleri on Türkçe rakam adıyla ilişkilendirdi. Sahnedeki üç sözcük önceden verildi. Aynı eğitim sesi on ayrı sahnede tekrarlandığı için sözcük kümelerinin kesişimi tek adayı gösterebildi. Gerçek dünyada serbestçe dil öğrenimi sınanmadı.
- Ayrı bir yapay görevde eşli gözlemler kesilince eski eşlemenin döndüğü anlaşılamadı. Bir başka görevde “oraya” için son iki sözden konum seçme kuralını araştırmacılar yazdı. Sistem kapsam dışındaki 12 örneğin tamamında yanlış hareket izni verdi. Sonradan eklenen kural bu hataları önledi, sekiz geçerli ifadenin dördünü de reddetti. Gerçek bir hareket uygulanmadı.
- Düzenekler ayrı çalışır. Bazı alt deneylerin ilk sonuçları plan tamamlanırken biliniyordu. Tekrar koşusu eski sayımları denetler. Bağımsız saha deneyi, telefon performansı veya biyolojik hipokampüs işlevi için kanıt sağlamaz.

## Veri ve lisans

Jakobovski ve [Free Spoken Digit Dataset katkıcılarının](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) 560 ses kaydından çıkarılan [üç özellik tablosu](veri/VERI.md) [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamındadır. Dönüşüm ve kaynak bilgileri veri belgesindedir. [Proje lisansı](https://github.com/ceceli33/Ba-larca/blob/bag-0003-r01/LICENSE.md) bu üç tabloya uygulanmaz. Ham sesler ve el yazısı görüntüleri dağıtıma dahil edilmedi.
