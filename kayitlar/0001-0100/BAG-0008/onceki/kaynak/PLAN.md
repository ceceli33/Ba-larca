# Bağlarca BAG-0006 · Gürültü, gerçek değişim ve yeniden ölçme

29 Aralık 2026. Önceki BAG-0005'te iki duyu birlikte değerlendirildiğinde 320 tanıdık anının 275'i kabul edildi. 320 yeni sesli eski görüntünün 21'i yanlış kabul edildi. Burada koşullar değişiyor. Sayılar doğrudan kıyaslanmayacak. Bu yerel yöntem defteri ölçümden önce yazıldı. Dış zaman damgalı ön kayıt yok. Sonradan eklenen denetimler ayrıca gösterilecek.

| Tur | Araştırma | Sorumlu ve düzenek |
|---|---|---|
| T01 | Ses ayrımlarını ve 16 baytlık yeni temsilin okumasını denetle | Ortak çalışma, karar |
| T02 | Gürültüye alt ve üst frekans sınırı ayrı ayrı ne yapar? | Mustafa'nın önerisi, frekans |
| T03 | Süzme sonrası eskiyi kaybetme ve yeniyi eski sanma | Frekans |
| T04 | Sınırın dışında kalan yararlı ve zayıf ipucu | Frekans |
| T05 | Geçici ve kalıcı farkın zaman içindeki kanıtı | Bellek, degisim |
| T06 | Yeni kayıt açarken eskiye dönüş, uzun yanıltma | Bellek, degisim |
| T07 | Görsel gürültüde değişen bölgeye ikinci bakış | Görme |
| T08 | Sabit algılayıcı hatası, farklı noktadan ölçüm | Görme |
| T09 | Yeni seslerde sabit sınır veya frekanslar arasında öğrenilmiş karar | Ortak çalışma, karar |
| T10 | Hangi ses için bağımsız ölçüm istemeli? Aynı ölçüm tekrar edilirse ne olur? | Ortak çalışma ve ayrı okuma |

T02–08 için ilgili dizinlerde ayrı planlar var. Alt ve üst kesim değerleri mühendislik denemesidir. İnsan beyninde zekânın yeri hakkında sonuç çıkarılmayacak.

## T01, T09 ve T10

FSDD v1.0.10'dan lucas ve yweweler, on rakam, her kişi-rakam için sekiz konuşma. Eğitim 15–22 ve 23–30, eşik ve model seçimi 31–38, son denetim 39–46. Son 160 PCM özeti önceki BAG-0003/4/5 ile çakışmamalı. Her sekizlinin ilk dördünü galeriye yaz. Kalanı aynı kişi ve rakamın farklı söylenişidir. Kişi, sıra ve etiket yalnız ayrım ve değerlendirmede. Galeri sırasını karıştır. Son grupta rolleri tersine çevirerek duyarlılık denetimi yap.

8 kHz, 8 zaman dilimi ve 8 frekans aralığı. Her aralıkta zaman içinde enerji değişimini iki bitlik işaretli seviyede tut. Olay başına 16 bayt, adresleme ve sınıflandırıcı hariç. Eski modelin yalnız alan hedefi korunuyor. Yeni bir ses izi kullanılacak. Sorguda sürekli enerji profillerini karşılaştır. İlk ve son frekans aralıklarını kesen 180–3.000 Hz kuralı, tüm aralıklar ve bölgesel benzerliklerden öğrenen sekiz gizli birimli bir ağ. Bu seçim, T02'deki dalga filtresinin aynısı değildir. Aday rakipler için tüm 80 adresi tara. Sorgu gürültüsünün türü ve gerçek ses sınıfı ağa verilmez.

Temiz kontrol ve üç eşit güçlü (0 dB) karışım. Uçlar, konuşma bandının içi, beyaz gürültü. Her ölçümde aynı 80 tanıdık ile 80 yeni kayıt. Birincil sonuç üç karışımın 480 kararında doğru eski adres artı doğru yeni reddi. Her yöntem için önceki grupta toplam en çok 12/240 yanlış yeni kabulü veren en gevşek sıra eşiği kullanılır. Başarı eşiği son grupta 240 eskiden en az 192 doğru adres ve en çok 12 yanlış yeni kabul. Her koşul ayrıca gösterilecek. Doğru birinci aday ile doğru kabul ayrı. Tekrarlar bağımsız kullanıcı sayılmaz.

T10. Ek bir kaynak aynı temiz dalganın farklı gürültülü gözlemini sağlayabilir. Sadece 480 ilk sorgunun 120'sinde bu ikinci ölçüm kullanılır. Kazanım, ikinci ölçümdeki benzerlikler ilk ölçümle ortalanınca değişen karar üzerinden sayılır. Aynı gözlemi ikinci defa kullanmak, ek kaynağı herkese açmak, kura, yakın iki aday, kabul eşiğine yakınlık ve geçmiş kararlardan ek yararı tahmin eden ağ. Seçim sadece ilk kanaldaki ölçülerle yapılır. Birinci eğitim grubunda eşleyiciyi eğitip ikinci eğitim grubundan ek yarar örnekleri üret. Eşik için ayrı grup. Aynı anda iki algılayıcı benzetimi ile sonradan aynı ifadenin yeniden söylenmesini ayır. Ek okuma denetimi, seçilen 120 dışındaki ikinci sorguları görmemeli. Her iki kanala ortak olan bozulmaları bağımsız sanma riski belirtilecek.
