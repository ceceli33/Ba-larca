# T02–03 · Sınırları sesi dinlerken seçmek

29 Aralık 2026. Bu yerel plan BAG-0007 sayımlarından önce yazıldı. BAG-0006'da sonuçları görülen ölçüler yeniden kullanılıyor. Yeni ses toplanmadı.

**Soru.** Tek bir aralığın alt ve üst sınırını sorguya göre seçmek işe yarar mı? Aynı sayıda kanal hakkıyla aralığı iki parçaya ayırmak, arada kalan parazitten kaçmaya yardımcı olur mu? Son olarak zayıf kanalları da azaltılmış ağırlıkla okumak yararlı mı?

**Ayrım.** FSDD ölçüleri, 64 baytlık izler. lucas ve yweweler 23–30 öğrenme, aynı kişiler 31–38 eşik, george ve nicolas 39–46 sınama. Her grupta 160 kayıt. Arşiv ilk dört söyleniş, son dört aynı kişilerden aynı rakamların farklı söylenişi. Karşı kontrol, sınamada arşiv rollerini değiştirip eşiğe dokunmamak. Arka plandaki diğer konuşmacı kayıtlarının bir kısmı eski gruplarla ortak.

**Öğrenme.** Her kanaldaki sekiz zaman değerinin ortalamasını çıkar, vektörü birim uzunluğa getir. Küçük ortak bir ağ, geçmiş karışımın her kanalının temiz karşılığıyla benzerliğini kestirsin. Sınamada yalnız sorguya ait kanal düzeyleri, zaman değişimi, komşu ölçüler ve frekans konumu kullanılabilir. Dosya adı, temiz eş, gürültü türü, doğru adres ve konuşmacı girdi olmayacak. Öğrenme denetiminde aynı hedefleri karıştır.

**Karşılaştırma.** BAG-0006'daki sabit 180–3.000 Hz dalga filtresi ve zamansal değişimi en yüksek altı kanal, özgün kosinüs kurallarıyla. Aynı yeni puanlamada ayrıca sabit altı iç kanal, zamansal altı, kayan altı, çakışmayan iki üçlü, serbest altı ve 16 kanalda yumuşak ağırlık. İlk seçimi yalnız sorgu belirler. Seçim ölçütü, beklenen benzerlik kareleri toplamı. Her adayda kanal benzerliğini beklenen güvenle ağırlıklandırıp yüksek güvenli kanalın uyumsuzluğunu cezalandır. Ağırlıksız veya basit değişkenlikten türetilen ağırlıklı ek kontrol kullan. İki üçlü aynı anda seçilir, ikinci bir ses kaydı alınmaz. Kanal sayısı eşitliği toplam hesap maliyeti eşitliği anlamına gelmez.

**Birincil sonuç.** Eşit güçte alt, üst, iki uç, orta, beyaz ve konuşma karışımlarında doğru kabul, yanlış yeni kabulü ve toplam doğru. Altı koşulda aynı 80 eski ve 80 yeni dalga var. Her yöntem için ayrı tek eşik, eşik grubundaki 13 koşulun her birinde en fazla 4/80 yanlış yeni kabulü. Ana karşılaştırma iki üçlü ile kayan altılı arasında. İkinci ölçüt tüm yumuşak kanallar ile değişken altılı. Her koşulda ayrıca ilk aday, yanlış adres ve ret. Temiz ve +10 dB ayrı. Kazanılan ve kaybedilen kararları aynı sorgular üzerinde say. Son grupta 4/80 sınırı aşılırsa belirt. Ters roller ve birkaç başlangıçla duyarlılığı göster. Bunlar bağımsız kişiler sayılmayacak.

## İlk ölçümlerden sonra eklenen kontrol

Yeni puanlama ile çok sayıda doğru ilk aday reddedildi. Seçilen aralığı aynen koruyup yalnız puanlamayı BAG-0006'nın ortak kosinüsüne döndür. Yumuşak okuma için ağırlık, beklenen benzerliğin karesi. Her kolda eşiği aynı ayrı grupta kur. Bu ek inceleme önceki sonuçlar görüldükten sonra tasarlandı.
