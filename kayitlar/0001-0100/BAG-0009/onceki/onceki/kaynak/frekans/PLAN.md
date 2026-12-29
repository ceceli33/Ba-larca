# BAG-0006 · T02–04 · Mustafa'nın alt ve üst frekans sınırı önerisi

29 Aralık 2026. Deneye başlamadan alınan yerel kararlar. Harici zaman damgalı kayıt yok. Birincil soru, 180 Hz altını ve 3.000 Hz üstünü birlikte bastırmanın, hiçbir süzme yapmamaya göre aynı olayın gürültülü kopyasını tanımayı artırıp artırmadığı. Bunlar 8 kHz örneklemenin içinde seçilmiş mühendislik sınırları. İnsan işitmesinin alt ve üst eşiği olarak yorumlanamaz.

## Ayrım

FSDD v1.0.10, lucas ve yweweler, 0–9 İngilizce rakamlar. Kişi ve rakam başına 23–26 numaralı sesler ayarlama galerisi, 27–30 yakın yeni örnek. 31–34 son galeri, 35–38 yeni örnek. Önceki BAG-0005'teki sesler, yeni bozulmalar ve yeni ölçü. Her grupta 80 eski, 80 yeni. Aynı konuşmacılar ve rakamlar. Bir tekrarda farklılık örneklerin arasındadır. Farklı koşullar aynı kayıtları kullanır. Etiketi, dosya adını, sıra ve konuşmacı kimliğini eşleyici görmez. Sıralar karıştırılır. Eski ve yeni rolleri tersine çeviren ek kontrol yapılacak.

## T02 · Sınırlar ve gürültü

Girişler filtresiz, yalnız alt sınır, yalnız üst sınır, ikisi birlikte, ayrıca içeride çok dar bant (800–1.600 Hz). Sınırlar altıncı derece Butterworth filtreleriyle uygulanacak. Galeri ve sorgu aynı dönüşümden geçer. Temiz kontrol, 35–105 Hz, 3.400–3.900 Hz, bu ikisinin toplamı, 500–2.200 Hz, beyaz gürültü ve başka bir insanın farklı bir rakamı. Gürültü/konuşma gücü 0 dB'de eşit. Ek ölçüm +10 dB hedef lehine. Her sinyale aynı karışım verilir. Temiz sinyal ile gürültünün filtre sonrası güç oranı sadece ölçüm içindir.

## T03 · Yanlış kabul ve bellek

Sabit 8 zaman × 16 frekans enerjisi, düşük bitli logaritmik kayıt, kosinüs benzerliği. Ana ölçü 0 dB'de gürültüsü iki uçta birden olan 80 eski örneğin kaçının birinci adayının doğru olduğu. Yeni örneği eski sayma ayrıca sınanır. Her yöntemin tek eşiği, ayarlamadaki 80 yeni örnek için her koşulda (temiz ve iki güç düzeyi dahil) en fazla dört yanlış kabul verecek en gevşek sıra sınırı. Eşikler son gruba bakmadan belirlenir. Eski yanlış adresi kabul, doğru adresi kullanma, ret ve yeni yanlış kabul ayrı. Aynı kişi ve rakamın başka söylenişleri özellikle zorlayıcı kontrol. Hedef, çift uç gürültüsünde en az 8 ek doğru birinci adres, son grupta çift uçta en çok 4 yanlış yeni kabul. Her tür gürültüde aynı etkiyi beklemiyoruz.

## T04 · Yararlı zayıf sesi kesme bedeli

160 son temiz konuşmanın her birine ayrı ayrı, kendi gücünün 24 dB altında, hangi frekansta olduğu iki seçenekten rastgele seçilmiş bir ton ekle. Altta 65 ve 105 Hz, ortada 1.200 ve 1.500 Hz, üstte 3.500 ve 3.750 Hz. Ton tanıma için iki frekanstaki sinüs ve kosinüs yanıtını karşılaştır. İkinci ölçümde girişteki özgün konuşma düzeyine göre sabit, düşük düzeyli bir okuma gürültüsü filtreden sonra eklensin. Filtre hem gerçek konuşmayı hem de ipucunu azaltabileceği için tonun tek başına uğradığı güç kaybı da verilir. Sentezlenmiş bu işareti algılama, insan deneği veya doğal konuşma anlam testi değildir.

Ana ölçümlerden sonra seçilen ek yöntemler varsa ayrıca etiketlenecek.

### Uygulama ayrıntıları

Girişler kök ortalama kare genliğine göre eşitlenir. Konuşma karıştırıcısı aynı veri kümesinden diğer kişiye ve bir sonraki rakama ait, 15–22 arasından bağımsız dosya. 23–30 için yalnız 15–18, 31–38 için yalnız 19–22 arasındaki dört ayrı karıştırıcı kullanılacak. Kısa gelirse döngülenip uzun gelirse kesilecek. T04'te ek okuma gürültüsü beyaz, gücü girişteki konuşmanın 24 dB altında. T02–03 kaydı 128 adet 4 bit log enerji ölçüsü (en yüksek değerden 0–60 dB aşağıda, 4 dB adımlı), toplam 64 bayt. Doğrudan arama için kayıt ortalamasını çıkar. Sinyalin ham uzunluğu kayıt vektörüne eklenmez.
