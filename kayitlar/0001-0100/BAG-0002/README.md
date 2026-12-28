# Bağlarca · BAG-0002 · Görüntü, konuşma ve yazı için ortak temsil

**28 Aralık 2026 · On bağımsız araştırma turu · Deneysel CPU çalışması**

Yazılı “üç”, el yazısıyla 3 ve İngilizce seslendirilen “three” örneklerini ortak bir hedefe eşledik. Aynı işaret farklı olaylarda tekrar kullanılabildiği için olayı seçen bağlam ve önemli dil öğeleri ayrıca tutulmalı. Eski ağırlıklara müdahale edilmedi.

- [Deney düzeni](PLAN.md) ve [ortak ağ ölçümleri](ortak/RAPOR.md)
- [Dosya biçimleri](ortak/BICIM.md) ve [veri kaynağı](ortak/VERI.md)
- [Türkçe roller ve belirsizlik](dil/RAPOR.md)
- [Farklı bit bütçeleri ve dikkat](odak/RAPOR.md)
- [Bellek ve AVUL bağlantısı](bellek/RAPOR.md)

## On sözcük arasından doğru olanı seçme

| Girdi | 16 baytlık kod | Basit sınıf ortalaması |
|---|---:|---:|
| El yazısı | 506 / 547 | 472 / 547 |
| Tanıdık konuşmacı | 77 / 80 | 73 / 80 |
| Eğitim dışındaki konuşmacı | 63 / 100 | 74 / 100 |

Ana başlangıç 711. Her iki ağ doğru sınıf etiketleriyle eğitildi. Eğitim dışı iki kişinin kayıtlarında basit yöntem beş başlangıcın hepsini geçti. Kullanılan 16 bayt bir arama ipucunun boyutudur.

[Sürüm notu](SURUM.md) · [Kayıt bilgileri](kayit.json) · [Kaynaklar](KAYNAKLAR.md) · [Tam sayımlar](ortak/sonuc.json)

## Tekrar

Linux, Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0 ve Pillow 13.0.0 ile sınandı. Her dizinde deney.py ile sonuc.json bulunur. Aynı yazılım sürümleri ve WebP desteği önerilir. Özellikle dosya boyutu ve kayan nokta denetimleri ortama duyarlıdır.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

Sınama önceki modelleri ve ağ erişimini gerektirmez. El yazıları scikit-learn ile gelir. Gerçek insan seslerinden hesaplanmış özellikler ortak/fsdd.csv içindedir. Ses dalgaları bu pakete konulmadı. Veri tablosunun [ayrı lisansını](ortak/VERI.md) koruyun.

## Karar

Ortak kod bir arama ipucu sağlayabilir. En önemli çizgi, kaynağı ve olumsuzluğu korumaktır. Yeni konuşmacılarda basit sınıf ortalamaları küçük sinir ağından daha başarılı oldu. Görsel ayrıntı korunurken fon işaretlerinin kaybı arttı. Bu nedenle tüm duyuları tek sabit bit bütçesine zorlamadan ortak bir olay yapısını sınamaya devam etmek uygun. DK2-T10 yalnızca rakam tanıma ve sınırlı Türkçe hedef kodu arasında bir köprü kurar. Ayrı odak, adresleme ve AVUL denemeleri aynı çalışan öğrenciye birleştirilmedi.
