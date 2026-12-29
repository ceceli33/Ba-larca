# Ek okuma • Frekansın yerini saklamak

**Dar alt bantlı sürüm, ayrılmış 160 kayda ait üç gürültüde 240 eski sorgunun 203'ünü doğru kabul etti. 240 yeni sorguda üç yanlış kabul vardı. 80 temiz eski ve 80 temiz yeni sorgunun tümü doğruydu.** 80 arşiv kaydının her biri 16 bayt. Net sonuç 440/480. Ana 8×8 öğrenci ve ilk eşit bantlı ek yöntem bu hedefi kaçırdı.

[Plan](PLAN.md) · [Sinyal işlemi](hazirla.py) · [Ağ](deney.py) · [Son sınama](../sinama.py) · [Sayımlar](sonuc.json)

## Bir kaydın adresi nasıl bulunuyor?

Aynı sesin tamamı pencereye sığdığında konumun yer değiştirmesi, sessizlik uzayıp kısalsa bile Fourier dönüşümünün büyüklüğünü korur. Burada sabit dönüşüm uzunluğu ve aynı dalga kullanıldı. Gürültü eklenince bu eşitlik korunmak zorunda değil. Temiz arşiv ve sorgu ayrı kazançlara sahiptir. Tüm dosyalarda maksimuma göre ölçeklenmiş temiz büyüklükler arasındaki fark 1e−10'dan küçüktü. Sabit örnekleme hızında frekans bilgisi saklanırken dalganın başının ve sonunun zamanı kayboluyor.

Birinci düzen 16 eşit 250 Hz aralıktır. İkincisi 0–1.000 Hz arasında sekiz adet 125 Hz, 1.000–2.000 arasında dört adet 250 Hz ve 2.000–4.000 arasında dört adet 500 Hz aralıktır. Her aralıkta en güçlü bileşenin yerini bir baytla sakladık. 128 konumlu alt bantta her konum iki kez yer alıyor, ilk kopya kazanıyor. Bu yeni bilgi üretmiyor. Üst bantlarda komşu iki bileşenden güçlüsü alınarak 256 konuma iniliyor. Her kayıt tek bir düzen kullanıyor. İki kod birleştirilmedi. Bant sınırlarını araştırmacı seçti.

Öğrenilen kısım adayın işaret ettiği her konumun gürültü içindeki güvenilirliği. Ağ kendi bandındaki sıra ve log sıra, tepeden uzaklık, ortancaya uzaklık, tüm sese göre dB kaybı, tepe ve ortanca farkı, tepe, bant konumu ve 1, 3, 6 konum uzaktaki iki komşuya göre farklarla toplam 14 giriş kullanır. 12 tanh birimi, iki sınıf, Adam 0,005, 18 geçiş, en fazla 512 satır. 0. grupta her sorgu için doğru arşiv örneği, aynı kişi ve rakamın üç farklı söyleyişi ve başka gruplardan seçilen iki olumsuz örnek kullanılır. Olumsuz iki örnek aynı gruptan da gelebilir. Dört koşul, 61.440 bant sunumu. Bir kaydın 16 bantta aldığı log olasılık oranlarını toplarız. Güven ağı 1. grubun iki galeri yönünde ilk adayın gerçekten doğru olmasını öğrenir. Üst aday puanının kendisi, ikinci, beşinci ve ortancaya farkları, adres puanlarının dağılımı, seçilen adresteki en düşük ve yüksek değerler, en yüksek dört katkının toplamı, ortanca ve standart sapma. On girdi, on tanh birimi, 25 geçiş, Adam 0,005. Ağırlıklar, ölçekler ve eşik 1.552 bayt.

2. gruptaki temiz ve gürültülü yeni hatalarını aynı koşullarla sınırladık. Eşit sürüm 194 doğru eski, 4 yanlış yeni verdi. Ardından altı daha dar bölen ikinci düzen ayrı ek kontrol olarak seçildi. Ayardaki sayımı 204 doğru, 12 yanlış, eşiği 0,5202708405 oldu. 4. grubun sonuçları açılmadan bu modeller kaydedildi. Önceki dalga izlerine kıyasla sorguda 4.096 frekans ölçümü var. Birinci 8×8 kolu da 13 olası konum hesaplıyor. Bellek bütçesi aynı ama girdiler ve hesap yükü farklı.

## Ek 160 kayıt • Grup 4

| Yöntem | Doğru eski | Yanlış yeni | Toplam | Ters toplam |
|---|---:|---:|---:|---:|
| 8×8 ilk model | 164 | 14 | 390 | 397 |
| 8×8 ek model | 178 | 18 | 400 | 393 |
| 16 eşit bant ve güven | 175 | 0 | 415 | 420 |
| Dar alt bant, basit sıra | 110 | 0 | 350 | 344 |
| Dar alt bant, ağ puanı | 183 | 0 | 423 | 429 |
| Dar alt bant ve güven | 203 | 3 | 440 | 445 |
| Dar alt bant, karışık hedef | 0 | 0 | 240 | 240 |

Doğru aday 233 kez ilk sıradaydı. Güven kararı bunların 30'unu reddetti. Yedi yanlış ilk adayın hiçbirini kabul etmedi. Toplam 37 ret var. 8×8 ilk modele göre 65 hata düzeldi, 15 doğru bozuldu. Ters yönde 210 doğru eski, bir yanlış adres ve 5 yanlış yeni. İlk değerlendirmede kullanılan 39–46 grubunda dar alt bant 205/4, tersinde 203/5 verdi. Ek kontrol iki kişide aynı kayıtların rollerini değiştirir. Ek konuşmacılar sağlamaz.

| Parazit | Doğru ilk / 80 | Doğru eski / 80 | Yanlış yeni / 80 |
|---|---:|---:|---:|
| Uçlarda 0 dB | 80 | 80 | 0 |
| Ortada 0 dB | 80 | 80 | 1 |
| Beyaz 0 dB | 73 | 43 | 2 |
| Ayrı konuşma | 75 | 41 | 0 |
| Beyaz −5 dB | 61 | 38 | 7 |

Başka konuşmacı karışımında aynı arka plan kaynaklarının kullanımı ve deterministik eşleme bağımsızlık kısıtıdır. Bu ek iki koşul üç parazitin toplamına girmez. Bir konuşmayı anlama veya rakamı farklı kişilerde tanıma sınaması yapılmadı.

## Zamanı uzatmak ve ek frekans araması

[Ek plan](HIZ_PLAN.md) · [Tarama](../hiz.py) · [Sayımlar](hiz.json)

Arşivdeki 16 konumu 61 olası ortak frekans çarpanı ile çarptık. 0,97–1,03 aralığı 0,001 adımlı. Yerel 128 konum içindeki sorgu sırasını puanladık. Sıfır düzeltmeye ln(61) ekledik. En güçlü adaya uyan tek çarpanı seçip sorguyu yeniden örnekledik ve kayıtlı ağla karar verdik. Hangi sorguda ne kadar değişiklik olduğunu vermedik. Bir sorguda 80 × 61 × 16 ek konum puanlanıyor. Aynı ölçümde birçok adayın aranması tesadüfi benzerlik yaratabilir.

| Koşul, ana arşiv | Doğru eski, önce → sonra | Yanlış yeni | Toplam doğru |
|---|---:|---:|---:|
| 4. grup olağan | 203 → 205 | 3 → 11 | 440 → 434 |
| Aynı süre, yeni parazit | 204 → 205 | 4 → 7 | 440 → 438 |
| İki uçtan %10 kesme | 188 → 188 | 3 → 7 | 425 → 421 |
| %1 uzatma | 1 → 179 | 5 → 18 | 236 → 401 |
| 3. grup rastgele %0,2–2,5 | 5 → 177 | 1 → 21 | 244 → 396 |

Uzatma yeniden örneklemeyle yapıldığı için perdenin frekansı da değişiyor. Zaman değiştiğinde parazit örneği de farklılaşıyor. Arama açıldığında yanlış yeni kabulünü sınırda tutamadık. Değişmeyen koşuldaki kayıp nedeniyle tarama hazır öğrencinin varsayılan yolu değil. Bu son denetimler görülen veriler üzerinden geliştirildi. 4. grup sonuçlarını yalnız önceki yöntemler açısından ayrılmış sayıyoruz.
