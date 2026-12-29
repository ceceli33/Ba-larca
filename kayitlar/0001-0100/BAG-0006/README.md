# Bağlarca · BAG-0006 · Gürültüyü gerçek değişimden ayırma

29 Aralık 2026 · Derin Kod Araştırma Hattı · CPU · Dört uzman ajan ve ortak deneyler

**Alt ve üst frekans sınırı, parazit bu sınırların dışında kaldığında yararlı oldu.** Uçlardaki gürültüden etkilenen 80 eski seste doğru birinci aday 58'den 80'e çıktı. Güven sınırını bunların 47'si geçti. Başka iki konuşmacıda da ilk aday 42'den 80'e, doğru kabul sıfırdan 71'e çıktı. İkinci konuşmacıyı ayırmak veya beyaz gürültüyle baş etmek için aynı kesim yeterli olmadı. Uçlara saklanan zayıf bir ipucunun doğruluğu da ek ölçüm gürültüsünde 160'tan 86'ya düştü.

**Önerilen karar** ham sesi kalıcı olarak biriktirmeden frekanslar boyunca kısa bir iz tutmak, okuma anında güvenilir kanallara ağırlık vermek ve değişim alarmıyla kalıcı yazmayı ayrı ayrı değerlendirmek. Hızlı uyarı ile gecikmeli yazma ayrı bir yapay görevde yararlı oldu. Sonuçlar bu bileşenleri tek bir çalışır öğrenciye bağlamıyor. Eski sistemlerin dosyalarında değişiklik yapılmadı.

[Frekans deneyi](frekans/RAPOR.md) · [Deney planı](PLAN.md) · [Kaynaklar ve atıflar](veri/VERI.md)

| Tur | Soru ve bulgu | Yöntem |
|---|---|---|
| T01 | 16 bayta sığan 80 ayrı ses kodu yeniden okundu. | [Ortak ses sınaması](karar/RAPOR.md) |
| T02 | Alt, üst, çift ve dar filtre altı ayrı parazitte sınandı. | [Özel frekans araştırması](frekans/RAPOR.md) |
| T03 | Doğru ilk aday ile güvenle kabul edilen anı ayrıldı. | [İşitme sayımları](frekans/sonuc.json) |
| T04 | Uçtaki faydalı ton da zayıfladı. | [Sinyal işleme](frekans/hazirla.py) |
| T05 | İki işaretlik değişimi ağ ortalama 4,99 adımda, kural 5,83 adımda yakaladı. | [Zamansal bellek](degisim/RAPOR.md) |
| T06 | Sekiz ek ölçüm beklemek yeni ve eski kaydı birlikte korumaya yardım etti. Uzun yanıltma sürüyor. | [Bellek sayımları](degisim/sonuc.json) |
| T07 | Görsel ağ tekrar bakılacak bölgeyi ödülle seçti. Güçlü basit kuralla arada yalnız 44/16.384 fark vardı. | [Görme](gorme/RAPOR.md) |
| T08 | Aynı sensördeki kalıcı kusur yeni bilgiyle karıştı. Diğer sensör kontrolü hatayı azalttı. | [Görme sayımları](gorme/sonuc.json) |
| T09 | 16 baytlık ses ağında 240 eski örnekten 191'i ilk sırada, 93'ü doğru kabul. Hedef kaçtı. | [Ağ sayımları](karar/sonuc.json) |
| T10 | Öğrenilmiş 120 ek ölçüm tercihinin net katkısı sıfır. Eşiğe yakınlık iki net doğru kazandırdı. | [Ayrı okuma](karar/secim.json) |

**Ek denetimler** · [Yeni seslere aktarım ve kayıt boyutu](aktarim/RAPOR.md). Ayrı kişilerde kanal seçimi ile 16, 32 ve 64 baytlık galeri karşılaştırıldı. Bu kontroller ana sonuçlar görüldükten sonra eklendi. 16 baytlık iki tasarım aynı değildir. Değişim ve görme sentetik, işitme gerçek rakam seslerine gürültü eklenerek ölçüldü. Bu bir konuşmayı anlama, cihazda pil ömrü veya insan işitme eşiği deneyi değildir.

## Yeniden çalıştırma

Deneyler Linux üzerinde Python 3.12.16 ile CPU’da sınandı. Komutları bu belgenin bulunduğu dizinde çalıştırın. İlk çalıştırmada betik FSDD v1.0.10 arşivini GitHub’dan indirir. Gereken 800 ses kaydının Git özetlerini doğrular ve bu açık kayıtları kullanıcı önbelleğinde tutar. Çevrimdışı kullanımda `FSDD_RECORDINGS` ortam değişkenine özgün WAV dosyalarının bulunduğu `recordings` dizininin tam yolunu verin. Bu değişken tanımlandığında eksik veya farklı dosya varsa işlem durur.

```sh
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

Betik varsa SHA256SUMS listesini doğrular. Üç NPZ ölçüm tablosunu geçici çalışma dizininde üretir ve dizilerin özetleriyle kaynak ayrımını denetler. Yedi JSON çıktısını geçici dizine yeniden hesaplayıp bayt düzeyinde karşılaştırır. Farklı matematik kitaplıkları ve işlemciler son basamakları değiştirebilir. Özgün açık ses dosyalarıyla ölçü dizilerini yeniden kurmak için [veri notunu](veri/VERI.md) izleyin. Önceki modeller, eğitilmiş ağırlık dosyaları, özel klasör adresleri, oturum bilgileri ve ham kayıtlar pakette bulunmaz.
