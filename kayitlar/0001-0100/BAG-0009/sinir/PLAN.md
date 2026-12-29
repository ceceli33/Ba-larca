# T02–03 · Frekans sınırları geçmiş hatalardan seçilebilir mi?

Yerel plan. BAG-0008'de 16 sabit eşit ve alt frekansları daha sık bölen 16 sabit dar aralık sonuçları biliniyor. Yeni yöntemde de her arşiv izi 16 bayt. Tek gözlemde aynı 4.096 frekans büyüklüğü ve aynı iki küçük sınıflandırıcı kullanılacak. Önceki 3 ve 4. gruplar geliştirme sürecinde görülmüş kontrol grupları. Ayrı 5. grup yalnız ağırlıklar, eşikler ve kod sabitlendikten sonra üst çalışmada sınanacak.

## T02 · Alt ve üst sınırı deneyimden seç

Yalnız 0. gruptaki 160 temiz galeri izi ve sorguların üç parazitli ölçümü kullanılacak. Tam 4.096 konumun tamamını boşluk ve örtüşme bırakmadan 16 aralığa ayır. Aday sınırlar 32 konumluk ızgarada. Aralıkların genişliği 64 ile 1.024 konum arasında. Eşit ve dar düzen bu arama uzayında bulunacak. Dönüşümde her bölgeyi 256 adrese sığdır. Gerektiğinde tekrarla veya yakın frekanslar arasında en güçlüyü al. Her aralıkta temiz sesin en güçlü adresini bir baytla kaydet.

Her aday aralık için aynı dalganın bozulmuş halinde doğru adresin sırasını aynı konuşmacının aynı rakamı diğer yedi söyleyişinin işaret ettiği adreslerle karşılaştır. Kazanç, yanlış adresin log sırası eksi doğru adresin log sırası. Sıra hesabında eşit değerler ortalama sıra alır. En yüksek toplam kazancı veren 16 aralığı dinamik programlamayla seç. Tek bir parazit türünün başarıyı sürüklemesini önlemek için en zayıf parazit türüne ek ağırlık veren tekrarlı arama uygula. Öncelik üç türün en düşük ortalama kazancına. Eşitlikte üç türün ortalamasına bak. Özellikle beyaz gürültüde geçmişten yeni örneklere aktarımı ayrı say. Bu bir aralık seçimi kuralı, frekans sınırlarını her sorguda yeniden seçmeyecek.

## T03 · Aynı ağla kontrollü karşılaştırma

Ana yöntemle aynı aramayı bir de geçmişteki doğru eşleri aynı kişi ve rakam içinde karıştırarak yap. Bu kontrolde aralıklar dışındaki eğitimler doğru eşlerle devam etmeli. Öğrenilmiş sınırlar için ayrıca bant ağı hedefleri karışık bir kontrol kullan. Sabit eşit ve sabit dar sınırlar için BAG-0008'de kayıtlı ağları aynı kodla aç ve sayımları denetle. Bant ağı geçmiş 0. grupta, güven ağı 1. grupta kurulur. Eşiği 2. grupta belirle. Diğer gruplarda sınır, ağırlık ve eşiklere dokunma.

Önceki bütçe korunacak. Her grupta 80 eski, 80 aynı kişi ve rakamdan farklı söyleyiş var. Birincil sayım, üç parazitteki 240 eski ve 240 yeni sorgu. Doğru ilk adres ve doğru kabul ayrı. Hedef en az 192 doğru eski, en fazla 12 yanlış yeni ve temizde en fazla 4 yanlış yeni. Ana ve ters arşiv, beyaz parazitte ilk sıra, doğru kabul, yanlış yeni ve eşleştirilmiş kazanım ve kayıp. Ters arşiv aynı sesler üzerinden bir duyarlılık denetimi. Ek konuşma ve ağır beyaz koşulları bu deneyde kullanılmayacak. Sınır seçimi için öğrenilen 15 değer ortak model alanına eklenecek.
