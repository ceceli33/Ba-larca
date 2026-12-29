# Kaynak, ölçüler ve ses ayrımı

Jakobovski ve Free Spoken Digit Dataset katkıcıları, [Free Spoken Digit Dataset v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282). Revizyon d6938f9bf1545aa66d8489fc9f1385a7abd64282. Özgün İngilizce rakam kayıtları ve bu dizindeki değiştirilmiş ses verileri [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamındadır. Uyarlamalar aşağıda anlatılıyor. Proje kodu için bu pakette yeni lisans konulmadı. Kayıtlar mono, 8.000 Hz, 16 bit PCM. Ham WAV dosyaları paketlenmedi. Veri sağlayıcının rakam sınıflandırma protokolünden farklı bir kayıt eşleme görevi kullanıldı.

| Grup | Kişiler | Sıra | Kullanım | BAG-0006/7 içindeki 800 kayıtla ortak |
|---|---|---|---|---:|
| 0 | lucas ve yweweler | 15–22 | Hücre ve frekans güvenilirliği eğitimi | 160 |
| 1 | lucas ve yweweler | 7–14 | İlk adayın güvenini öğrenme | 0 |
| 2 | george ve nicolas | 31–38 | Eşik ve ek model seçimi | 0 |
| 3 | jackson ve theo | 39–46 | İlk değerlendirme | 0 |
| 4 | jackson ve theo | 23–30 | Ek modeller belirlenirken ayrılan grup | 0 |

Her satır 160 ayrı söyleyiş, toplam 800 farklı PCM özeti. 640'ı önceki iki sürümdeki ölçülerin dışında. Grup 4 ile grup 3 aynı iki konuşmacının farklı söyleyişleri. Grup 4'ün yanıt sayımları, model ve eşikler belirlendikten sonra hesaplandı. Sonradan eklenen hız aramasında bu grup tekrar kullanıldı. Her CSV satırı hedef dosya adı, PCM SHA-256 özeti ve arka plan denetimindeki dosya adını taşır. Arka plan konuşması 0. gruptan farklı rakamla, döngüsel uzatılarak sabit bir sırada eşlendi. Hedefin sekizli içindeki sırasını korur. Rastgele bağımsız konuşmacı örneklemesi değildir. Bu ek koşul eğitim ve eşik seçimine dahil edilmedi.

Her kişi ve rakam için ilk dört söyleyiş arşivde, diğer dördü arşiv dışında. Ters kontrolde roller değiştirildi. Galeri ve sorgular karışık sırada. Eski sorgu aynı dalga, yeni sorgu aynı rakamın aynı kişi tarafından farklı söylenişi. Her gürültüde aynı 160 kaydı kullandık. 480 karar bağımsız 480 kayıt anlamına gelmez. Altı koşulun sırası temiz, iki uçtaki gürültü, orta gürültü, beyaz, rakip konuşma, −5 dB beyaz. Üç ana gürültünün tümü 0 dB. İki uç 35–105 ve 3.400–3.900 Hz, orta 500–2.200 Hz.

## Dönüşüm

Ses eşitlendikten sonra her iki uca 120 ms sessizlik eklendi. Aynı süreye parazit uygulandı. 0 dB, dolgu öncesi sesin ve dolgu dahil gürültünün ayrı kare ortalama köklerinin eşitlenmesidir. Kırpılan gözlemdeki oran tam 0 dB olmak zorunda değildir. Arşiv ve sorgu pencerelerinin her biri özgün kayıt uzunluğuna ek olarak iki yanda 30'ar ms içerir. Düzeneğin etkinlik süresini bildiği varsayılır. Başlangıç kaymaları grup 0–4 için sırasıyla ±16, ±20, ±21, ±24, ±24 ms içinde birbirinden bağımsız seçildi. Arşiv kazancı ±3, ±4, ±5, ±6, ±7 dB, sorgu kazancı bu aralıkların 1,5 katı. Kazanç karışımın bütününe uygulanır. Dalga başına ses ve parazitin oranını değiştirmez. Galeri ve sorgu farklı kazanç alır. Gerçek kazanç ve konumlar karara girmez.

grup dosyaları 8×8 log enerji tablolarını içerir. FFT 256, Hann 200 örnek, adım 80 örnek. Frekans kenarları 0, 180, 400, 700, 1.050, 1.500, 2.100, 3.000, 4.000 Hz. Zaman sekize bölünür. query aynı gürültülü dalganın 13 konumudur. archive temiz merkezi kayıt, unity kazançsız karşılığıdır. meta kayma ve kazançları doğrulamak içindir. Yalnız grup 0'da eğitim için ±4 ms içinde arşiv konumuna yakın örnekler bulunur.

tepe dosyaları, tam dalganın 16.384 noktalı dönüşümünden sıfır hariç iki katsayıda bir seçilmiş 4.096 Fourier büyüklüğü üzerinden üretilir. Her sesin en güçlü bileşeninden itibaren 0,5 dB basamakla kayıp tutulur. Arşiv kodları yuvarlama öncesi elde edilir. Dar alt bantta alttaki 128 yer tekrarlanır, bu yeni çözünürlük sağlamaz. Yüksek frekansta komşu çiftlerin güçlü olanı kullanılır. 4. grupta aynı gürültü tohumu ile yeniden çekilen parazit, doğrusal ara değerleme ile %1 uzama ve iki uçtan %10 kesme eklenmiştir. Süre değişirse gürültü dizisi de değişir. hiz.npz 3. grubun %0,2–2,5 aralığında rastgele işaretli yeniden örneklenmiş izleridir. Ses süresiyle birlikte perde de değişir. Bu dönüşümler gerçek cihazda ölçülmedi.

## Kaynak kayıtlardan ölçüm üretme

Bu sürümün [ana kılavuzundaki](../../../README.md) komutları kullanın. [Tekrar betiği](../../../tekrarla.py) sabit FSDD revizyonunu kullanır. Ses dosyaları kullanıcı tarafından belirlenen kayıt dizininden veya yerel önbellekten okunur. Ölçüm dizileri ve ağırlıklar geçici çalışma alanında üretilir. Kaydın içinde yalnızca kod, sonuçlar, kaynak listeleri ve doğrulama özetleri bulunur.

Tepe adresleri, enerji tabloları, hız ölçümleri ve beş kaynak listesi yeniden oluşturulur.
