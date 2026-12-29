# Bağlarca • BAG-0010 • Güven ve anı doğrulama

29 Aralık 2026. Yerel çalışma planı. Önceki sürüm sonuçları biliniyor. Haricî ön kayıt yok. Grup 6–7'nin sayısal ölçüleri hazırlanıyor, hiçbir yeni modelle henüz puanlanmadı. Önceki dosyalar onceki altında değişmeden duruyor. Hangi veriye güvenmek gerektiği ve bir kararı doğrulamak için ne kadar yeni kanıt gerektiği iki ayrı sorudur.

| Tur | Soru | Çıktı |
|---|---|---|
| T01 | Önceki dosyalar, 449/440 ve ayrılan 320 kayıt doğrulanıyor mu? | veri, onceki |
| T02 | Eski adayların kabul eşiğini gevşetmek yeterli mi? | guven |
| T03 | Aynı aday için ek özellikler ve yeni adres sıralaması nasıl ayrılır? | guven |
| T04 | Olasılıkların kalibrasyonu, yanlış kabul ve doğru ret arasında nasıl bir ilişki var? | guven |
| T05 | İkinci gözlemin bağımsız olduğunu kestirebilir miyiz? | kanit |
| T06 | Tekrarı, kopyayı ve değişen olayı ayırmak doğrulamayı iyileştiriyor mu? | kanit |
| T07 | Bir olayın gecikmeli sonucuyla ortak hatayı yakalayabilir miyiz? | ani |
| T08 | Geçici tutma ve yanlış kalıcı kaydı geri alma hangi bedelleri doğurur? | ani |
| T09 | Yeni eşleştirici, ikinci kanıtın geçerliliği ve ek gözlem maliyeti birlikte işe yarıyor mu? | ortak.py |
| T10 | Ağırlıklar ve eşikler sabitken iki yeni grupta ve ters rollerde sonuç korunuyor mu? | son |

## Ayrım

Daha önce hiç puanlanmamış dosyalardan iki yeni grup. 6. grup jackson ve theo 15–22, 7. grup george ve nicolas 7–14. Yedinci grubun konuşmacıları önceki eşik ayarındaki kişilerle aynı. Yeni konuşmacı iddiası yok. Kimlikleri kullanılan sesin PCM özetiyle karşılaştır. Öğrenim 0–1, eşik ve ayar 2. Grup 3–5 önceki çalışmalardan biliniyor. Kalıcı galeri kodu 16 bayt. Her grupta 80 eski ve 80 yeni söyleyiş. Bunlara aynı üç nominal 0 dB paraziti ekle. Ana ve ters galeriyi, değişmeyen ve rastgele değişen hızları ayrı raporla. Öğrenciye doğru adres, dosya, koşul, gerçek hız ya da konuşmacı verilmez. Kayıtların önceki öğrencilere hiç gösterilmediği, bu paketlerin kaynak özetleri kapsamında kontrol edilir.

Her ana sınamada eski 240 sorgudan en az 192 doğru adres kabulü, 240 yeni sorgudan en çok 12 yanlış kabul ve temiz 80 yeni sorgudan en çok 4 yanlış kabul. Ulaşıldı demek için sonuçları gruplar arasında ortalamayacağız. Zor koşullardaki kaybı ayrıca yaz. Aynı sorgu için adresi bulma ve güvenle kabul etme ayrı. Tüm ikincil yöntemleri kendi adlarıyla göster. İlk adayın reddedilmesi ile yanlış adrese gönderme birbirinin yerine kullanılamaz.

## T09 ortak kontrol

Temel iki koldan ayrı ek deney. İlk aday ve güveni T03 eşleştiricisinden al. Yalnız ilk kararda reddedilen ve güveni ortak bir alt eşikten yüksek adayda yeni kanıt iste. İlk kabulü koru. Sorgu ile tekrar arasındaki doğrulamayı T05 ağı yapsın. İkinci kez aynı kayıt adresi öne gelirse iki puanın logit toplamı üzerinden ortak karar ver. İki ölçümün tam bağımsızlığı garanti edilemediği için bu toplamı kalibre edilmiş olasılık diye yorumlama. Yanlış tekrarda ilk kararı korumayı hedefle. Varsa bağımsız, ortak ve kopya tekrar ile aynı kişinin aynı rakamı farklı söyleyişini, ilk kabulü ve doğrulama engeli kapatılmış kontrolü ayır.

Yalnız grup 2'de ana ve ters, normal ve değişmiş hızda aynı alt ve üst karar sınırını seç. Doğru sayısı artışı eksi her ek istekte 0,05 puan. Aynı 480 sorguda en çok 96 istek hedefi ve 12 yanlış yeni sınırı ayarda gözetilsin. İlk katmanın 12'yi aşması halinde yeni hatayı artırma. Hiç sormamaya izin var. İstekler grubun geleceğini görmeden yapıldığı için yeni veride kesin kota garantisi yok. Karar ve eşik değişikliklerinden önce ağırlık dosyalarını sakla. Ek okumayı, kopya kontrolünü ve ortak hatayı maliyetleriyle ayır. Bağımsız tekrar aynı dijital kaydın farklı parazitli ölçümüdür. Bu olanağın gerçek ortamda bulunması gerekmez.

### T09 ek kontrolü • 6 ve 7. grup puanlanmadan önce

Ana seçici yaklaşımın ayarda yalnız 3–8 sorguya ek ölçüm ayırdığı, geçmiş grup 5'te hız değişiminde 160 doğru eskiden 162'ye çıktığı görüldü. Kararın şüpheli olduğu aralıkta hem kabul hem ret geri alınabilirse ne değişir? Eşleştiriciyi ve geçerlilik ağını dondur. Yalnız grup 2'de ilk güven puanının alt ve üst istek eşiklerini ve iki logit toplamı eşiğini birlikte ayarla. İki adreste uyuşma ara. Uyuşma yoksa kabulü geri çek. Geçerlilik ağı ek kaynağı güvenilmez bulursa ilk kararı koru. Ayarda her yönde ve iki koşulda en çok 96 çağrı, 12 yanlış yeni, maliyet 0,05. Böylece önceki kabul kilidinin yarar ve bedelini ölç. Kararı değiştirme ve yalnız retleri açma yollarının eşikleri farklıdır. Ek kolu birincil deneyle karıştırma.

### T10 sonuçlarından sonra • Ortak gürültüye hassasiyet

Ana sonuçta 0,9 katsayılı ortak gürültü ile bağımsız gürültüyü ayırmak kolay göründü. Bu durumun ara değerlere aktarımını öğrenmek için 6 ve 7 ana arşivinde önceki yöntemin toplam 124 isteğini sabit tut. Her kayıtta aynı iki parazit vektörünü kullan. Katsayıları 0, 0,3, 0,6, 0,75, 0,9, 0,97 ve 1 yap. Bir kez aynı, bir kez kaymış pencerede karşılaştır. Ayar, model veya isteklerde değişiklik yapma. Hangi ara değerlerin kabul edildiğini betimle. Bu gözlemleri yeni kayıt ya da bağımsız kanıt sayma.
