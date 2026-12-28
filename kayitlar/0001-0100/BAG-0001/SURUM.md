## Yarım saniyelik bir gözlemin hangi özellikleri tekrar tanımaya yetiyor?

Bağlarca’nın ilk araştırma kaydı **BAG-0001**. DK-T01–DK-T10, tek bir araştırmanın on oturumudur. 62,5 saniyelik sentetik akıştan 125 görüntü ve ses çifti işlendi. Her yarım saniyede görüntü için 12, ses için 16, zaman ve geçerlilik için 4 bayt tutuldu. Başlık ve yedek yuvayla dosya boyutu **4.096 bayt** oldu. Özgün görüntü ve ses bu özetlerden yeniden üretilemiyor.

| Tek ipucu | Olağan koşulda doğru | Zor koşulda doğru | Bağımsız yeniyi eski sanma |
|---|---:|---:|---:|
| Görüntü | 970 / 1.000 | 442 / 1.000 | 22 / 1.000 |
| Ses | 1.000 / 1.000 | 856 / 1.000 | 26 / 1.000 |

**Karar.** Boyut hedefi karşılandı. Zor görüntü sınamasında başarı %80 hedefinin altında kaldı. Yakın ama farklı bir görüntü eski kaydı hatalı biçimde tetikleyebildi. Bu nedenle otomatik anı güncellemesi önerilmiyor. Telefon performansı ölçülmedi.

**Tekrar.** Yalnızca bu kaydı içeren ZIP’i açıp BAG-0001 dizininde Linux ve Python 3.12 ile çalıştırın. NumPy kurulduktan sonra internet erişimi gerekmez. C99 derleyicisi varsa C okuyucu da sınanır.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py --parallel
```

[Deney raporu](https://github.com/ceceli33/Ba-larca/blob/bag-0001-r01/kayitlar/0001-0100/BAG-0001/README.md) · [Son sayımlar](https://github.com/ceceli33/Ba-larca/blob/bag-0001-r01/kayitlar/0001-0100/BAG-0001/sonuc/oran_1200.json) · [Lisans](https://github.com/ceceli33/Ba-larca/blob/bag-0001-r01/LICENSE.md)
