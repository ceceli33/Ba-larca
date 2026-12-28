# Bağlarca

**Derin Kod Araştırma Hattı** · Görüntü, ses ve küçük bellekler üzerine tekrarlanabilir CPU deneyleri

Bir sesi yeniden duyduğumuzda ona eşlik eden görüntüyü bulmak için ne kadar bilgi saklamamız gerekir? Bağlarca'nın ilk çalışması, telefon veya sıradan bir bilgisayarda çalışabilecek bir belleğin bu soruyu ne ölçüde yanıtlayabildiğini araştırıyor.

[Deney dizini](kayitlar/) · [Kayıtları tabloda ara](kayitlar/katalog.csv) · [Sürümler](https://github.com/ceceli33/Ba-larca/releases) · [Dosyalama düzeni](ARSIV.md) · [Lisans](LICENSE.md)

## BAG-0001 · Görüntü ve ses için 32 baytlık olay belleği

[İlk kayıt ve deney defteri](kayitlar/0001-0100/BAG-0001/) · [Sürüm notları](kayitlar/0001-0100/BAG-0001/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0001-r01)

Yarım saniye boyunca bir görüntü ile kısa bir ses örneği topladık. Görüntüden 24 parlaklık ve renk ölçüsü, sesten 32 enerji ölçüsü çıkardık. Her ölçüyü 0 ile 15 arasında bir tam sayıyla sakladık. Ölçülen 125 olayın tamamı başlık ve boş yuvayla birlikte **4.096 bayt** tuttu.

| Bir ipucu verildiğinde | Olağan tekrarda doğru | Zor tekrarda doğru | Yeni olayı eski sanma |
|---|---:|---:|---:|
| Görüntüden ses özetini bulma | %97,0 | %44,2 | %2,2 |
| Sesten görüntü özetini bulma | %100,0 | %85,6 | %2,6 |

Son ölçümde sekiz belleğin her birine 125 olay kaydedildi. Her duyu için 1.000 eski, 1.000 bağımsız yeni sorgu denendi. [Sayımlar](kayitlar/0001-0100/BAG-0001/sonuc/oran_1200.json) ve [yazma izni deneyi](kayitlar/0001-0100/BAG-0001/sonuc/koruma.json) ayrı yayımlandı.

**Araştırma kararı.** 50 MB sentetik girişten kısa bir arama belleği oluşturuldu. Özgün ses veya fotoğraf bu kayıttan geri üretilemiyor. Görüntü yer değiştirdiğinde başarı düştü. Yapay sesler üretilirken ve ölçülürken aynı frekans aralıkları kullanıldı. Telefon performansı ve gerçek ortamda tanıma henüz ölçülmedi. Sürekli yazımda sabit dosyada son 63 saniye kalır.

## Deneyi çalıştırma

Depo kökünden Linux ve Python 3.12 ile çalıştırın. NumPy dışında Python bağımlılığı yoktur. C99 derleyicisi mevcutsa C okuyucu da otomatik karşılaştırılır.

```sh
cd kayitlar/0001-0100/BAG-0001
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B bellek.py sonuc/oran_4096.avb
python3 -B tekrarla.py --parallel
```

## Diğer çalışmalarla ilişkisi

Bağlarca bağımsız numaralandırılır. Bu ilk kayıttaki DK-T01–DK-T10, on araştırma oturumudur. [AVUL](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-) T100 ile bağlantı [iki duyusal üreteç ve önceki pilotun karşılaştırma kodlarıyla](kayitlar/0001-0100/BAG-0001/KAYNAKLAR.md) sınırlıdır. Deneyi çalıştırmak için başka depo, hesap veya eğitilmiş model gerekmez.

Bağlarca, AVUL, [Dibekgöz](https://github.com/ceceli33/Dibekgoz) ve [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) ile aynı AkbasCore Araştırma Yazılımı Lisansı koşullarını kullanır. Araştırma ve bağımsız tekrar serbesttir. Lisansın tanımladığı konsolide yıllık brüt geliri 50.000.000 ABD dolarına ulaşan veya bu eşiği aşan kuruluşların ticari kullanım için ayrı lisans alması gerekir. [Tam metin](LICENSE.md)
