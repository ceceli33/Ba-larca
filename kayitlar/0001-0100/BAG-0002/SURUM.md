## Aynı rakamı yazıdan ve sesten tanıyabilir miyiz?

**BAG-0002 · R01** on CPU oturumundan oluşur. El yazısı ve İngilizce rakam sesleriyle eğitilen iki küçük ağ, önceden belirlenen on Türkçe sözcükten birini seçiyor. 32 bileşenin her birine dört bit ayırınca bir ipucu 16 bayt tutuyor. Kodlayıcılar ve sözcük tablosu ayrıca yer kaplıyor.

| Doğru kavram seçimi | Ortak kod | Sınıf ortalaması |
|---|---:|---:|
| El yazısı | 506 / 547 | 472 / 547 |
| Eğitimdeki dört kişinin yeni kayıtları | 77 / 80 | 73 / 80 |
| Eğitim dışındaki iki kişinin kayıtları | 63 / 100 | 74 / 100 |

**Karar.** El yazısında ağ daha başarılıydı. İki yeni konuşmacıda basit ortalama öne geçti. Ayrıca altı görüntü biçimi, Türkçede hedef ve olumsuzluk, odak bölgesine ayrılan bitler ve yanlış hatırlama sınandı. Kavramın tanınması hangi olayın yaşandığını tek başına belirlemiyor.

**Tekrar.** ZIP’i açtıktan sonra BAG-0002 içinde Linux ve Python 3.12 ile çalıştırın. Pillow kurulumunda WebP desteği gerekir. FSDD’den türetilen ses ölçüleri CC BY-SA 4.0 kapsamındadır. Ham kayıtlar ve ağ ağırlıkları dağıtılmıyor.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

[Deney raporu](https://github.com/ceceli33/Ba-larca/blob/bag-0002-r01/kayitlar/0001-0100/BAG-0002/README.md) · [Sayımlar](https://github.com/ceceli33/Ba-larca/blob/bag-0002-r01/kayitlar/0001-0100/BAG-0002/ortak/sonuc.json) · [Veri ve atıf](https://github.com/ceceli33/Ba-larca/blob/bag-0002-r01/kayitlar/0001-0100/BAG-0002/ortak/VERI.md) · [Lisans](https://github.com/ceceli33/Ba-larca/blob/bag-0002-r01/LICENSE.md)
