# BAG-0011 · Deney planı

BAG-0010’un gecikmeli denetiminden geçmiş kayıtlar başlangıç noktasıdır. Amaç önce hatayı fark etme, sonra gerçekten düzeltme ve sağlam kayıtlara verilen zararı ayrı ölçmektir. Kayıt silmeye izin verilmez. İçerik ve etki beklentisi birlikte doğru olduğunda bir kayıt tam doğru sayılır.

## İlk karşılaştırmalar

| Tur | Düzenek |
|---|---|
| T01 | Üç eşleştirilmiş dünyada aynı 1.024 başlangıç üzerinden BAG-0010 kararlarını yeniden üret. |
| T02 | Önceki kabul puanının düşüklüğüyle yanlış etki beklentisine alarm ver. |
| T03 | 4, 8 ve 16 eylemde öğrenen ağı, ortalamayı ve eğitim hedefleri karıştırılmış ağı karşılaştır. Ayar grubunda yararlı görünenlerin en çok %5’ine alarm ver. |
| T04 | 64 bitlik içeriği yeniden oku. Basit çoğunlukla iki ayrı yarıdaki oyları karşılaştır. |
| T05 | Gecikmiş sonucu zaman, sıra veya tek kullanımlık eylem kimliğiyle bağla. |
| T06 | Kopya, eksik, geç ve yanlış kimlikli yanıtların etkisini ölç. |
| T07 | İçerik onarımını kopya okumalar ve iki ölçüm paketinde de aynı yanlış bit ile sına. Eski A’yı koru. |
| T08 | İlk sekiz eylemden sonra alarm verenlere sekiz eylem daha uygula. Ana kolda iki pakette de alarm varsa ve ikinci paket kopya değilse yarar beklentisini 1’den 0’a çevir. İçeriği ayrı sekiz, gerekirse sekiz ek okumayla denetle. |
| T09 | İkinci paketi aynen veya küçük gürültüyle kopyala. Ortak sistematik hata ve yararsız eylemin başarılı görünmesini de sına. |
| T10 | İkinci arşiv, yeni kontrol ve 12 yeni grupta yöntemleri karşılaştır. Ayrı 32 gelecek sonuçta öngörü hatasını ölç. Belleği geri oku ve önceki duruma dönüşü doğrula. |

T08–T10 karşılaştırmaları ilk bileşen deneyleri görüldükten sonra, birleşik sonuçlar hesaplanmadan seçildi. Ana 8 + 8 yöntemi tek onay, 4 + 4, 4 + 8, basit ortalama ve ilk ağ alarmından sonra ortalama kullanan yöntemlerle karşılaştırıldı. Eylemlerle 64 bitlik duyusal okumalar ayrı maliyetler olarak sayıldı.

## İlk sonuçlardan sonra eklenen T10 doğrulaması

İlk 12 yeni grupta iki ayrı alarm 819 başlangıç hatasından sonra 97 son hata verdi. Her kaydı 16 eylemle ölçüp ağ puanında 0,5 eşiğini kullanınca 9 hata kaldı. Bu sonucu gördükten sonra daha az eylem kullanacak bir yöntem için ayrı 12 grup oluşturduk. Ağırlıklar ve önceden belirlenen alarm eşikleri sabit kaldı.

- Grup ofsetleri 23.100’den 24.200’e kadar 100’er artar. Eylem gözlemlerinin tohumları 321001–321012, içerik gözlemlerinin tohumları 322001–322012’dir.
- İlk dört veya sekiz eylemden sonra alarm veren kayıtları 16 eyleme tamamla. Tüm sonuçlarla hesaplanan ağ puanı 0,5’i geçerse etkiyi değiştir.
- İlk bölümle aynı uzunluktaki sonraki bölümlerin her birini karşılaştır. Herhangi bir çiftte farkların karelerinin ortalamasının karekökü 0,2 veya altındaysa kopya olabileceği için etkiyi değiştirme.
- Tüm kayıtlara 8 ya da 16 eylem ve 0,5 eşiği kullanan yöntemlerle, iki ayrı alarm verip yazan ana yöntemle ve 16 sonucun basit ortalamasıyla karşılaştır.
- İkinci pakette küçük gürültülü kopya ve iki pakette ortak sapmayı ayrıca sına. İçerik için sekiz ve gerekirse sekiz ek gözlem kuralı değişmesin.

Ana soru, sekiz eylemle başlayıp gerekirse 16’ya tamamlamanın herkese 16 eylem uygulamaya göre kaç hata ve kaç ek deneme getirdiğidir. Eylem sayısı toplam hesap yükünü veya enerji tüketimini ölçmez.
