# T04 ve T05 · Aynı ses izinde yanlış güven

29 Aralık 2026. Bu plan yeni hesaplamalardan önce yazıldı. BAG-0006 sonuçları daha önce görüldü. Bu çalışma yeni kayıtlarla kör sınama sayılmaz.

## Veri ve hedef

BAG-0006 T09'daki iki konuşmacının 640 kayıtlık enerji tablosu ve değişmeyen 16 baytlık kodlayıcı kullanılacak. 15–22 aday eğitimi, 23–30 ek güven eğitimi, 31–38 eşik ayarı, 39–46 son ölçüm. Aynı kişi ve rakamın ilk dört kaydı saklı, sonraki dördü yeni. Son ölçümü ters rollerle de çalıştır. Her grupta temiz ve 0 dB üç karışım. Eski sorgu tam aynı kaydın bozulmuş veya temiz biçimi. Aynı rakamın yeni söylenişi yeni kayıt kabul edilir. Model numara, kişi, gerçek adres ve karışım sınıfını sorgu girdisi olarak görmeyecek.

Ölçütler, karışımlardaki 240 eski sorgunun en az 192'sinde doğru kabul, 240 yenide en çok 12 yanlış kabul ve temiz 80 yenide en çok 4 yanlış kabul. Temiz eskide doğru kabul de ayrıca gösterilecek. İlk doğru aday, yanlış adres, ret ve reddedilen doğru aday ayrı sayılacak. Her zaman ret kuralı karışımlarda 240/480 doğru yapar. İlk çalışmanın ana tohumu 61001, duyarlılık için 61002–61005. Ters roller ve farklı başlangıçlar yeni sesler sayılmaz.

## T04 · Eğitim ile eşiği ayır

Aynı 24 girdi ve sekiz gizli birim. İlk eğitim kolu önceki altı gürültülü görünümü kullanır. Karma kolda her kaydın ikinci üçlüsünden yalnız birini temiz görünümle değiştir. Hangi gürültünün yerini alacağını etiketlerden bağımsız dengeli kura belirlesin. Örnek, güncelleme, güçlü yanıltıcı aday, ölçekleme ve başlangıç yöntemi korunur. İki ağda da en yüksek puanı kullan.

İki eşik kuralını çaprazla. İlki ayar grubundaki 240 gürültülü yeninin 13. en yüksek puanının aşılmasını ister. İkincisi bu değer ile 80 temiz yeninin 5. en yüksek puanının büyüğünü kullanır. Ek hassasiyet için dört koşulun her birinde 5. en yüksek puanın üstünde kalmayı sağlayan tek ortak eşik de verilecek. Bu son iki kural çalışma anında koşul bilgisini gerektirmez.

## T05 · Birinci adayın güvenini hangi kanıt değiştiriyor?

Karma ağın **aynı** ilk adayı üzerinde en yüksek puan, ilk iki logit farkı, ikinci bir ağla güven ve karıştırılmış güven hedeflerini karşılaştır. Ortak eşik gürültülü ve temiz sınırlarını birlikte koruyacak biçimde ayarlanacak. Ek ağ 23–30 grubunda adayın gerçekten doğru olup olmadığını öğrenecek. Girdiler üst puanlar ve fark, adayın sekiz benzerliği, sekiz zaman değişimi ve adayın iki bitlik kodlarıyla yeniden kodlanan sorgunun kanallardaki uyuşma ölçüleri. İki bitlik kodlama aralıklarına olan uzaklığı ayrıca dene. Eşit güven kullanımında aday sırasını değiştirme. Ek ağ için bu son iki kod özelliğini kaldıran denetim de kur.

Basit karşılaştırmalar, değişken ağırlıklı benzerlik ve her frekansın sekiz zaman ölçüsü aday koduna ne kadar uyuyorsa o kadar oy aldığı bir kural. Sonuncuda iki bitlik kutuya uzaklığın karelerinin ortalamasını E al ve sekiz kanalın exp(−E/0,01) değerlerini topla. Bu iki kural kendi adaylarını seçer. Eşit puanda ilk adres kullanılır. Sonuçlar görüldükten sonra eklenen kontroller ayrıca belirtilecek. Önceki ağ ile aynı veride gerçekleşen sayım yeniden doğrulanacak. Son grup ayar veya yöntem seçimi için kullanılmayacak.

### İlk sayımlardan sonra eklenen denetimler

Ana tabloda güven ağının 19 girdiden 35'e geçerken düzelmesi nedeniyle, eşit 35 girişle üç ayrı kontrol ekledik. Ek 16 sütun ya ilk sekiz benzerliğin ve zaman değişimlerinin kopyasıdır ya aynı kod oranı tek başına iki kez verilir ya da yumuşak kutu oyu tek başına iki kez verilir. İkinci soru, aynı güven ağının tüm 35 girdisiyle önceki gürültülü ağı ya da değişken ağırlık kuralını doğrulamasının yararlı olup olmadığı. Bu iki kontrolde ilk aday değişebilir. Değişken ağırlık ortalama kosinüs olduğu için logit dönüşümü uygulanmadan üst iki puan ile aralarındaki fark verilir. İlk ana model, eşikler ve başlangıçlar korunur. Bunlar son sonuçların görüldüğü veride keşif amaçlı karşılaştırmalardır.
