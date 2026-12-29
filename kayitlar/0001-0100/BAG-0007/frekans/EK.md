# Ek denetim · 16 baytlık hücre yöntemi başka iki kişide

## Sonuçlardan önceki plan

Kayan aralık sonuçları görüldükten sonra eklenen keşif. T08–10 okuma mekanizmasını aynı ölçüye sahip yeni modelle dene. Önceki ağın ağırlıklarını taşıma. FSDD 23–30 eğitim, 31–38 eşik, george ve nicolas 39–46 ana ve ters kontrol. Her yöntemde 13 koşulun her biri için eşik grubunda yeniye yanlış kabul en çok 4/80 olacak şekilde tek eşik. Temiz, 0 ve +10 dB ayrı. T02–03'ün 64 baytlık kayan altılı ve değişken altılı yöntemlerini aynı sorgularda referans al.

Her 250 Hz kanal çiftinin ölçülmüş logaritmik güçlerini doğrusal güçte ortala. Sekiz kanala ve sekiz zamana inen izi iki bitlik temiz hücre hedeflerine böl. 16 bayt olarak gerçekten paketle ve geri aç. Gürültülü sorgu ölçümünden temiz hücre dağılımını öğren. Adayları her hücre için ağın tahmini ile eğitimdeki önsel olasılığın logaritmik farkını toplayarak sırala. Bu puanın kendisiyle ve T08–10'un on göstergeyle karar veren güven ağıyla ayrı kabul ölç. Güven ağı için eğitim grubundaki 160 söylenişi ikiye böl ve dönüşümlü olarak kalan yarıda eğitilen hücre modelinden puan al. Her sorguda 80 aday olsun. Gerçek ve ters arşiv rolleri üzerinden güveni eğit. En son hücre ağını 160 eğitim kaydının tamamıyla kur. Karşılaştırma için doğrudan iki bitlik uzaklık ve hedefleri karıştırma. Üç başlangıç. Başlangıçlar ve ters arşiv aynı seslerin tekrarlarıdır.

## Sonuç

**Yöntem doğru izi çoğu kez ilk sıraya taşıdı. Onay kararı aynı ölçüde taşınmadı.** 16 baytlık ağ, ilk başlangıçta gürültülü 480 eski sorgunun 387'sinde doğru adresi öne aldı. Bunların yalnız 188'ini onayladı. Kalan 199 doğru ilk adayı geri çevirdi. Aynı sorgularda 64 baytlık kayan altılı ilk sırada 361 kez doğru adrese ulaştı, 284'ünü onayladı. İki yöntemde hem kod hem okuyucu değiştiği için bu farkı yalnız kayıt alanına bağlayamayız.

Altı ayrı 0 dB karışımı. Her yöntemde aynı 80 eski ve 80 yeni kayıt altı kez sorgulandı. İlk dört sayı 480, son üç sayı 960 üzerinden. Ters sütununda arşive giren söylenişler değişti, eşik değişmedi.

| Yöntem | İlk | Doğru eski | Yanlış adres | Yanlış yeni | Toplam | Ters | +10 dB |
|---|---:|---:|---:|---:|---:|---:|---:|
| 16 bayt, kod uzaklığı | 210 | 66 | 2 | 3 | 543 | 547 | 647 |
| 16 bayt, log oranı | 387 | 217 | 1 | 34 | 663 | 648 | 723 |
| 16 bayt, oran ve güven | 387 | 188 | 0 | 7 | 661 | 642 | 727 |
| 64 bayt, değişken altılı | 383 | 284 | 0 | 22 | 742 | 732 | 773 |
| 64 bayt, kayan altılı | 361 | 284 | 0 | 15 | 749 | 737 | 770 |

Güven ağı yeni söylenişleri yanlış kabul etme sayısını 34'ten 7'ye düşürürken 29 doğru kabul kaybetti. Altı karışımda net iki doğru kaybı var. Temiz kayıtta oran tek başına 53 doğru eski, 18 yanlış yeni verirken güvenli okuma 47 doğru eski ve 2 yanlış yeni verdi.

| Oran ve güven, 7007 | Temiz | Alt | Üst | İki uç | Orta | Beyaz | Konuşma |
|---|---:|---:|---:|---:|---:|---:|---:|
| İlk / 80 | 74 | 56 | 80 | 76 | 67 | 61 | 47 |
| Doğru eski / 80 | 47 | 29 | 73 | 58 | 23 | 4 | 1 |
| Yanlış yeni / 80 | 2 | 3 | 2 | 2 | 0 | 0 | 0 |

Üç başlangıçta sırasıyla 387, 408, 403 doğru ilk aday, 188, 220, 205 doğru eski kabulü, 7, 15, 8 yanlış yeni kabulü ve 661, 685, 677 toplam doğru. İlk ve üçüncü başlangıçta sınamanın 13 koşulunda da en fazla 4/80 yanlış yeni kabulü görüldü. İkinci başlangıçta +10 dB iki uçta sınır aşıldı. Karıştırılmış hücre hedeflerinde doğru ilk aday 6/480'e düştü. Bu bozuk ağın eşik grubundaki çok düşük kabul sınırı (0,00263) aktarım grubunda 480 yeni sorgunun tamamının yanlış onaylanmasına yol açtı.

## Uygulama notu

T08–10 ile aynı kodlayıcı mantığı, hücre ağı ve aday okuması kullanıldı. 4 dB basamaklı ölçüleri önce doğal logaritmik güç ölçeğine taşıdık. Bu ölçüler her örneğin kendi en yüksek düzeyine göreli. Komşu kanalların birleştirilmesi ve dört bitlik ölçüm hassasiyeti yeni koşullar. Ana T08–10 deneyinden farklı olarak güven ağı eğitim içindeki iki ayrı yarıda yapılan tahminlerden öğrendi. Hücre hedefleri karıştırılan kontrolde yalnız hücre eğitimi bozuldu. 80 ayrı 16 baytlık arşiv izi gerçek baytlara çevrilip geri açıldı. Ortak ağ, ölçekler, hücre eşikleri ve önseller 3.200 bayt. Kabul sınırı, sorgu, geçici adaylar ve adres alanı ayrıca yer tutar. Testte ikinci okuma yapılmadı. Yeniden eğitimin katkısı ile konuşmacı değişiminin etkisi ayrı ayrı ölçülmedi.

[Uygulama](ek.py) · [Tüm sayımlar](ek.json) · [Ölçü kaynağı](../kaynak/veri/VERI.md)

Ölçümleri üretmek ve deneyi tekrarlamak için bir üst dizinde `python3 -B tekrarla.py` komutunu kullanın. Kod [ortak okuyucuyu](../ortak/deney.py), bu dizindeki deney.py dosyasını, 64 bayt karşılaştırması için sonuc.json dosyasını ve geçici dizinde yeniden üretilen ölçüleri kullanır.
