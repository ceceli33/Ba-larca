# Bağlarca · Türkçede “oraya” hangi yeri gösteriyor?

**DK2-T02 ve DK2-T03** · Sınırlı bir hareket sözlüğü · Python 3.12 · CPU

“Oraya gideceğim” sözünden konuşan kişinin gelecekte bir yere gitmekten söz ettiğini çıkarabiliyoruz. Hedef için aynı söz yetmiyor. Deneyde cümle çözümlendiğinde yer belirsiz olsa bile kişi, zaman, yön, eylem ve olumsuzluk korunuyor. Hiç çözülemeyen cümle için ise kayıt oluşturulmuyor.

| Girdi | Önceki bilgi | Kaydedilen yer | İki bayt, onaltılık |
|---|---|---|---|
| Oraya gideceğim. | Yok | Bilinmiyor | `00 81` |
| Oraya gideceğim. | Park işaretlendi. | Park | `01 85` |
| Oraya gitmeyeceğim. | Park işaretlendi. | Park | `01 07` |
| Oraya gideceğim. | Söz parkı, işaret okulu gösteriyor | Bilinmiyor | `00 81` |

İlk ve son satırın kodu eşit. Bu kısa biçim, belirsizliğin nedenini kaybediyor. Kaynaklar arasındaki çatışmanın sonradan incelenmesi için ayrıca bir neden veya olay bağlantısı gerekir. “Gideceğim” bir gelecek zaman ifadesidir. Bu eylemin gerçekleştiğini kanıtlamaz.

## DK2-T02 · Aynı ifade farklı yerlerde

Düz yazı, HTML paragrafı, kalın Markdown alıntısı, JSON alanı, CSV sütunu, HTML tablo hücresi ve zaman damgalı kısa mesaj için birer kalıp tanımlandı. Kaynak biçimi çağrıda bildiriliyor. Bazı kaplara karşıt anlamlı bir ek alan kondu. Yalnız seçilen alan okunuyor. Çevrim içi içerik, serbest sayfa düzeni veya genel Türkçe sınanmadı.

- 360 rol bileşiminin yedi gösterimi, **2.520/2.520** kez aynı temel rolleri geri verdi. Tüm kapları düz söz gibi ele alan sürümde bu sayı 360 oldu. Üretici ve ayrıştırıcı aynı sözlüğü kullandığından ilk sonuç bir yazılım tutarlılık sınamasıdır.
- Döngü dışında elle yazılan 16 Türkçe örneğin 12’si doğru, 4’ü yanıtsız kaldı. “Yarın oraya gideceğim” ve “Oraya gidecem” reddedilen örneklerden. Çelişki, soru, alıntı, çoklu yer veya tekrarlı alan içeren 12 kapsam dışı örnek de reddedildi. Bu küçük liste için ayrı bir eğitim yapılmadı.
- Olumsuzluk kaldırıldığında **180 karşıt çiftin tamamı** aynı koda düştü. Kişi kaldırıldığında 360 ayrı durum 120’ye indi.

### İki bayt neleri kapsar?

360 temel önerme, beş yer durumu (park, okul, iskele, istasyon, bilinmiyor), iki yön (bir yere, bir yerden), iki eylem (git, gel), üç tekil kişi, üç zaman ve iki kutuptan oluşur. Bu kapalı kümede her önermeye benzersiz ve sabit uzunluklu bir kimlik vermek için en az 9 bit gerekir. Dört somut yer için dörder kanıt türü ve bir bilinmeyen durum, 17 yer/kanıt seçeneği verir. Yedi kaynak biçimiyle birlikte 17 × 72 × 7 = 8.568 durumun ayrımı en az **14 bit** gerektirir. Tümü tek tek paketlenip geri açıldı.

Alanları ayıran uygulama, düşük bitten başlayarak yere 3, yöne 1, eyleme 1, kişiye 2, zamana 2, olumsuzluğa 1, yer kanıtına 2, biçime 3 ve çift eşlik denetimine 1 bit ayırıyor. Toplam 16 bit. Yer kanıtı açık ad, önceki söz, hazır işaret veya ikisinin uyumudur. Yer bilinmiyorsa kanıt alanı sıfırdır. Bu bedel yalnızca satır içindir. Sözlük, çözümleyici, kaynak adresi, saat, konuşanın kimliği, oturum ve ham içerik dahil değildir. Daha geniş bir dünyada aynı sınır geçerli olmaz.

## DK2-T03 · Bağlam ne zaman yanıltır?

72 farklı “oraya/oradan” ifadesinin her biri dört aday yerle ayrı ayrı sınandı. İşaret, hangi yerin gösterildiğini bildiren **hazır sembol** olarak geldi. Kamera veya jest algılama yapılmadı. Önceki söz için “X işaretlendi” kalıbı kullanıldı. Aynı oturumdaki en çok iki adım yaşındaki ipucu geçerli sayıldı. Bu eşik deney tasarımıdır.

| Koşul | Sorgu | Doğru yer | Bilinmiyor | Yanlış yer |
|---|---:|---:|---:|---:|
| Yer adı cümlede açık, dış işaret farklı | 288 | 288 | 0 | 0 |
| Önceki söz, temiz işaret veya ikisi uyumlu | 864 | 864 | 0 | 0 |
| Bağlam yok | 72 | 0 | 72 | 0 |
| Çelişki, eskimiş ipucu, başka oturum veya iki aday | 1.152 | 0 | 1.152 | 0 |
| Tek işaret güncel görünüyor ama yanlış | 288 | 0 | 0 | 288 |

Dört yerin eşit sayıda sunulduğu temiz işaret grubunda hep parkı seçmek 72/288 doğru verir. Hazır işareti kullanmak yer bilgisini taşır. Tek kanıt hatalıysa hata da aynen taşınır. İşaretin adı doğru olduğunda alınan tam puan, işareti kendi başına algılayabildiği anlamına gelmez.

Bir önceki önermeyi aynen kopyalayan kontrol, tekrarda 72/72 doğruydu. Yeni sözün yalnız olumsuzluğu değişince **0/72** doğruya indi. Güncel sözü yeniden çözen kural iki koşul toplamında 144/144 doğruydu.

**Bozulma deneyi.** 288 işaretli kaydın her biri için tüm tek ve çift bit değişimleri denendi. Eşlik denetimi 4.608 tek bit değişiminin tamamını saptadı. 34.560 çift değişimin 22.184’ü denetimden geçti. Bunların 17.864’ünde temel önerme değişti. Küçük bir ortak kod tek başına bozulmalara dayanıklılık sağlamıyor.

## Tekrar ve kaynaklar

Bu dizinde yalnız standart Python kütüphanesi ile çalışır.

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

İki çalıştırma aynı çıktıyı üretti. Örnekler ve karşılaştırma koşulları `deney.py` dosyasında, sayımlar `sonuc.json` içindedir.

- [Oflazer, 1993](https://aclanthology.org/E93-1066/) Türkçenin eklerle kurulan biçimbilimini inceler. Burada yalnız 36 çekimli fiil biçimi elle listelendi.
- [Watanabe ve arkadaşları, 2026](https://aclanthology.org/2026.acl-srw.106/) görsel bağlamdaki mekânsal gösterim ifadelerini değerlendirir. Buradaki sentetik sonuçlar kendi ölçümlerimizdir.
