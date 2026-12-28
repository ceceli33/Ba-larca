# Bağlarca

**Derin Kod Araştırma Hattı** · Görüntü, ses, Türkçe ve küçük bellekler üzerine tekrarlanabilir CPU deneyleri

Bir rakamı tanımak ile aynı rakamın daha önce gördüğümüz yazısını bulmak arasında nasıl bir fark var? Bağlarca, telefon veya sıradan bir bilgisayar için küçük belleklerde hangi bilgilerin korunması gerektiğini araştırıyor.

[Deney dizini](kayitlar/) · [Kayıtları tabloda ara](kayitlar/katalog.csv) · [Sürümler](https://github.com/ceceli33/Ba-larca/releases) · [Dosyalama düzeni](ARSIV.md) · [Lisans](LICENSE.md)

## BAG-0004 · 16 baytta aynı kavramın farklı anılarını ayırmak

[Deney defteri](kayitlar/0001-0100/BAG-0004/) · [Sürüm notları](kayitlar/0001-0100/BAG-0004/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0004-r01)

**16 baytlık olay kaydı** iki bayt başlık, yedi bayt görsel iz ve yedi bayt ses izinden oluşuyor. İkinci grupta 80 farklı olay dörder kez sorgulandı. Sistem 306/320 doğru adres buldu. Adres ve kayıtlı kavram birlikte 291/320 kez doğruydu. Gürültü artınca bu sayı 76’ya indi. İlk gruba geri dönüldüğünde yeni olayların 53/320’si eski sanıldı. Telefon performansı ölçülmedi.

[QHM incelemesi](kayitlar/0001-0100/BAG-0004/qhm/RAPOR.md) · [AVUL incelemesi](kayitlar/0001-0100/BAG-0004/avul/RAPOR.md) · [İnsan sinirbilimi ve yanlış eşleme](kayitlar/0001-0100/BAG-0004/sinir/RAPOR.md) · [Kayıt biçimi ve tam karşılaştırma](kayitlar/0001-0100/BAG-0004/ortak/RAPOR.md)

## BAG-0003 · Ortak kavram, tekil olay ve gerektiğinde hatırlama

[Deney defteri](kayitlar/0001-0100/BAG-0003/) · [Sürüm notları](kayitlar/0001-0100/BAG-0003/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0003-r01)

Her sahnede üç yazı, üç ses ve üç sözcük vardı. Hangi sözcüğün hangi örneğe ait olduğu tek tek söylenmedi. Aynı el yazısını 500 adaydan bulmada dört baytlık ağ izi 373/4.000, aynı boyuttaki görsel ayrıntı izi 3.062/4.000 doğru verdi. Farklı anıları ayırmak için kavramın yanına ayrıntı eklemeyi öneriyoruz.

## BAG-0002 · Görüntü, konuşma ve yazı için ortak temsil

[Deney defteri](kayitlar/0001-0100/BAG-0002/) · [Sürüm notları](kayitlar/0001-0100/BAG-0002/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0002-r01)

İki ağ el yazısı ve İngilizce rakam seslerini on Türkçe sözcükle eşliyor. 16 baytlık ipucuyla 547 el yazısının 506’sı doğru tanındı. Eğitim dışındaki iki kişide ağ 63/100, basit sınıf ortalaması 74/100 doğru verdi. Altı görüntü biçimi, Türkçe olumsuzluk, bağlam ve görsel dikkat ayrıca sınandı.

## BAG-0001 · Görüntü ve ses için 32 baytlık olay belleği

[İlk kayıt ve deney defteri](kayitlar/0001-0100/BAG-0001/) · [Sürüm notları](kayitlar/0001-0100/BAG-0001/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0001-r01)

Yarım saniye boyunca bir görüntü ile kısa bir ses örneği topladık. Görüntüden 24 parlaklık ve renk ölçüsü, sesten 32 enerji ölçüsü çıkardık. Her ölçüyü 0 ile 15 arasında bir tam sayıyla sakladık. Ölçülen 125 olayın tamamı başlık ve boş yuvayla birlikte **4.096 bayt** tuttu.

| Bir ipucu verildiğinde | Olağan tekrarda doğru | Zor tekrarda doğru | Yeni olayı eski sanma |
|---|---:|---:|---:|
| Görüntüden ses özetini bulma | %97,0 | %44,2 | %2,2 |
| Sesten görüntü özetini bulma | %100,0 | %85,6 | %2,6 |

Son ölçümde sekiz belleğin her birine 125 olay kaydedildi. Her duyu için 1.000 eski, 1.000 bağımsız yeni sorgu denendi. [Sayımlar](kayitlar/0001-0100/BAG-0001/sonuc/oran_1200.json) ve [yazma izni deneyi](kayitlar/0001-0100/BAG-0001/sonuc/koruma.json) ayrı yayımlandı.

**Araştırma kararı.** 50 MB sentetik girişten kısa bir arama belleği oluşturuldu. Özgün ses veya fotoğraf bu kayıttan geri üretilemiyor. Görüntü yer değiştirdiğinde başarı düştü. Yapay sesler üretilirken ve ölçülürken aynı frekans aralıkları kullanıldı. Telefon performansı ve gerçek ortamda tanıma henüz ölçülmedi. Sürekli yazımda sabit dosyada son 63 saniye kalır.

## Son kaydı çalıştırma

Depo kökünden Linux ve Python 3.12 ile çalıştırın. Sürüm ZIP’inde doğrudan `BAG-0004` klasörüne geçin. Her kaydın kendi bağımlılık listesi vardır.

```sh
cd kayitlar/0001-0100/BAG-0004
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

İlk kayıt için `python3 -B tekrarla.py --parallel` komutu kullanılabilir. Gerekli modeller tekrar sırasında yerel olarak eğitilir. FSDD’den türetilen ölçüm tabloları CC BY-SA 4.0, UCI el yazısı verisi CC BY 4.0 kapsamındadır. Her kayıttaki veri notları kaynağı ve uygulanan dönüşümleri açıklar.

## Diğer çalışmalarla ilişkisi

Bağlarca bağımsız numaralandırılır. BAG-0001 ile BAG-0004 arasında her kayıtta on araştırma oturumu var. İlk kayıtta [AVUL](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-) T100 ile bağlantı [iki duyusal üreteç ve önceki pilotun karşılaştırma kodlarıyla](kayitlar/0001-0100/BAG-0001/KAYNAKLAR.md) sınırlıdır. BAG-0004, QHM ve AVUL’un kodlarını da inceler. Tekrar için başka depo, hesap veya hazır model gerekmez.

Bağlarca, AVUL, [Dibekgöz](https://github.com/ceceli33/Dibekgoz) ve [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) ile aynı AkbasCore Araştırma Yazılımı Lisansı koşullarını kullanır. Araştırma ve bağımsız tekrar serbesttir. Lisansın tanımladığı konsolide yıllık brüt geliri 50.000.000 ABD dolarına ulaşan veya bu eşiği aşan kuruluşların ticari kullanım için ayrı lisans alması gerekir. [Tam metin](LICENSE.md)
