# BAG-0010 • Kaynak ve ölçüm yöntemi

[Free Spoken Digit Dataset v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) · Jakobovski ve FSDD katkıcıları · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Buradaki seslerden türetilmiş sayısal veriler aynı koşullarla sunulmaktadır. Özgün kayıtlar İngilizce rakamlar, 8 kHz, 16 bit mono. WAV dosyaları dağıtılmadı. Bu çalışmada kod için yeni bir lisans ilan edilmedi. Türetilmiş ses değerlerine anonimlik garantisi verilemez.

## Hangi sesler yeni?

Önceki paketlerde toplam 1.600 farklı PCM özeti var. FSDD'nin sabit revizyonundan alınan 320 özgün dosyanın Git nesne özeti doğrulandı. Ham PCM özetiyle ilk 1.600 ve yeni iki grup arasında tekrar bulunmadı. Dört kişi de geçmişte yer almıştır.

| Grup | Kişiler | Kayıt sırası | Görev |
|---|---|---|---|
| 0–1 | lucas, yweweler | 15–22 ve 7–14 | Adres ve güven eğitimi |
| 2 | george, nicolas | 31–38 | Olasılık ve eşik ayarı |
| 3–5 | jackson, theo | 39–46, 23–30 ve 7–14 | Geçmiş kontroller |
| 6 | jackson, theo | 15–22 | Yeni birinci grup |
| 7 | george, nicolas | 7–14 | Yeni ikinci grup, ayardaki kişiler |

Her satırdaki bir grup 160 ses içerir. Her kişi ve rakam için sekiz söyleyişin ilk dördü galeride, diğer dördü yeni. Ters yönde değişir. Arşiv ve sorgu sırası karıştırılır. Aynı sözün farklı kaydı yeni kabul edilir. Her kaydı üç parazitle ölçmek 480 karar üretir. Bunlar bağımsız 480 söyleyiş sayılmaz. Model sözcüğün anlamını ya da kişinin kimliğini sınıflandırmıyor.

## Ölçümlerin hazırlanması

Önceki [ölçüm yöntemi](../onceki/veri/VERI.md) korunur. Galeride sırasıyla 8 × 125 Hz, 4 × 250 Hz, 4 × 500 Hz. Her aralıkta en yüksek genliğin konumu 1 bayt. Sorgu ise tepeye göre yarım desibellik kayıplarla 4.096 ölçü. 9_theo_16.wav 18.262 örnekle önceki 16.384 sınırından uzun çıktı. Hiçbir kısmı kesmeden Fourier dönüşümünü sıfır ekleyerek 24.576 noktaya uzattık. 8.000/8.192 Hz aralıklı aynı 4.096 katsayıyı almak için iki yerine üç katsayıda bir okuduk. Diğer dalgalarda önceki dönüşüm korunur.

İlk ikisi bant sınırlı, üçüncüsü beyaz üç parazit var. Uçlarda 35–105 ve 3.400–3.900 Hz, ortada 500–2.200 Hz. Nominal 0 dB için dolgusuz sesin ve dolgu dahil parazitin kare ortalama kökleri eşitlenir. Sorgu penceresinde oran değişebilir. Baştan ve sondan 120 ms dolgu, özgün uzunluğa toplam 60 ms ek pencere, en çok 24 ms merkez kayması. Gerçek olay süresini düzenek biliyor. Hızda her dalga boyu ±%0,2–2,5 içinde rastgele değişti. Bu yeniden örnekleme perdeyi de değiştirir. İlk hız ve normal gürültü çekimleri farklıdır. Aynı koşuldaki bütün yöntemler aynı sorguları kullanır.

- tepe6–7 normal, temiz ve arşiv. hiz6–7 değişen hız. ek6–7 bağımsız çekilen ikinci parazit. Önceki gruplar önceki dizinlerden okunur.
- ortak1, 2, 5, 6 ve 7 ilk gürültü ile bağımsız bir parazitin 0,9 ve karekök(0,19) katsayılı, tekrar normalize edilen birleşimi. 0,9 genlik katsayısı yaklaşık %81 ortak güç demektir. Aynı pencere ve aynı temiz dalga kullanılır. Bağımsız parazitte pencere ayrıca değişebilir. Kopya ilk ölçümün aynısıdır. Başka kayıtta aynı kişi ve rakamdan diğer yedi söyleyişten biri rastgele seçilir. En yakın arşiv adresi bu seçimde kullanılmaz.
- tekrar2, 5, 6, 7 değişen hızda ek parazitlerdir. Hız ilkinden farklılaştırılmaz. Ham sesin tekrar ölçülebilir olduğu varsayılır. Gerçek bir ortamda bu imkân olmayabilir.
- ara.npz ana sonuçlar sonrasında 124 istek için dondurulmuş denetleyiciye uygulanan hassasiyet çalışmasıdır. Aynı iki parazit farklı ağırlıklarla karıştırılmıştır. Ek pencere 16 ms ötelenir. Bu dosya model ayarı için kullanılmaz.

## Kaynak kayıtlardan ölçüm üretme

Bu sürümün [ana kılavuzundaki](../README.md) komutları kullanın. [Tekrar betiği](../tekrarla.py) sabit FSDD revizyonunu kullanır. Ses dosyaları kullanıcı tarafından belirlenen kayıt dizininden veya yerel önbellekten okunur. Ölçüm dizileri ve ağırlıklar geçici çalışma alanında üretilir. Kaydın içinde yalnızca kod, sonuçlar, kaynak listeleri ve doğrulama özetleri bulunur.

Ek parazit kontrolü için önceki seçici ölçüm modeliyle aynı 124 istek seçilir. Bu aşamada 16 ölçüm tablosu ve iki kaynak listesi üretilir.
