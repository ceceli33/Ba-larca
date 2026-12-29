# T08–09 · Bir kez görülen olayın sonraki yararı

29 Aralık 2026. İlk sonuçlardan önce yerel plan. Harici ön kayıt yok. Yalnız yapay ölçümler, ses ağıyla ayrı.

**Soru.** Adayı tekrar ortaya çıkana kadar bekletmek tek seferlik değerli olayları kaçırıyor. Geçici aday açıkken bir eylemin gözlenen etkisi daha sonraki ihtiyacı karşılayıp karşılamayacağını öngörebilir mi? Süre, tekrar sayısı veya örneğin sınıfı yeni yazma kapısına verilmeyecek.

**T08.** BAG-0008'in ilk alarmı, üç ek duyarga okuması, 64 bit A ve 64 bit aday, dönüş okuyucusu ve yavaş geri çekme kontrolü kullanılacak. Aday erişime açılırsa birbirinden bağımsız rastgele yönlü ihtiyaçlar ve eylemlerle en fazla sekiz deneme yap. Bir ortamda eylem ihtiyaca uygun yöndeyse ortalama ilerleme, ters yöndeyse gerileme yaratsın. Diğerinde aynı büyüklükteki dalgalanmalar eylemden bağımsız olsun. İki ölçer sonucu gürültülü görecek. Birinci ölçerin kendi başına eylemle uyumlu görünen bir kusuru da olsun. Geçmiş örneklerdeki daha sonraki ayrı ihtiyaç denemelerinin ortalaması eğitime hedef sağlar. Son sınamada gelecek sonuç, doğru adres, altta yatan durum, bitiş anı, hata türü girdiye girmeyecek.

Öğrenilmiş kapı, iki ölçerdeki yönlendirilmiş ortalamaların küçüğü, tek ölçer, eylem bağlantısı kaldırılmış giriş, hedefleri karıştırılmış ağ. Eski +24 yazma ve BAG-0008 tekrar şartı da aynı ilk gözlemlere uygulanacak. Eğitim ve ayar tohumları farklı. Ayar grubunda sıradan dalgalanma ve tek ölçer kusurunun her birinde en çok %5 yanlış kabul ölçütüyle eşiği seç. Dört denemeden sonra kolay örneklerde durma ile sekiz denemelik sabit bütçeyi ayrıca göster. Asıl sayım bağımsız tohumlar 90621–90628, sekiz grupta 128'er akış. Önceki ses görevinden veri gelmeyecek.

**T09.** Aynı görünür B'nin 28, 30, 32 ve 48 adımlık tek olaylarını eşleştir. Her sürede hem değerli olay hem de uzun yanıltma var. Ana koşul 32 adım ve %5 bit hatası. %12 ek zorlama. Başarı B sürerken 64 bitin tamamen doğru yazılması ve A'nın geri okunabilmesi. Gerçekten yararsız olayda her kalıcı yazma hata. Erken yanlış yazma, geçici okuma, yazma gecikmesi, ölçüm ve eylem maliyeti ayrı gösterilecek. Kopyalama ve iki ölçerin aynı sistematik yanılgıyı paylaşması denetimlerini çalıştır. Bütün ölçümler aynı görünürse kararlar da aynı olmalı. Güçlü basit kuralın üstünde zorunlu üstünlük beklentisi yok.

## İlk sayımlardan sonra eklenen denetimler

Ana sayımlar alındı. Bu aşamada basit ortalama kuralının yanında simülatör gürültü parametrelerini tam bilen bir olabilirlik oranı da eklenecek. Bütün sonuçları birebir aynı olan ölçer çiftini bağımsız onay saymayan ek korumanın sınırı küçük kopya gürültüsüyle gösterilecek. İlk grubun sayımlarından ayrı bir defa daha, 90721–90728 tohumları ile 32 adımlık B ve %5 hata koşulu sınanacak. Aynı öğrenme ve eşikler korunacak. İlk sunumdaki eski iki yazma yönteminin okuma ölçülerini de kendi özgün okuyucularıyla göstereceğiz.

## İkinci ek denetim

Sayısal eşitlik sınaması küçük fark eklenmiş kopyayı kaçırdı. İki ölçer arasındaki farkın kareli ortalama kökü için yalnız ayardaki yararlı örneklerin yüzde birlik alt sınırını kullanarak ek bir uyarı sınanacak. İki kaynağın birlikte aldanması ve daha hassas iki gerçekten ayrı ölçerin haksız reddi de raporlanacak. Ek bağımsız grup 90821–90828. Bu denetim, bağımsızlık ispatı değildir.
