# T08–10 • Genlik ve zaman değişimi

**Ana model 240 eski sorgunun 215'inde doğru adresi ilk sıraya taşıdı. 170'ini doğru kabul etti. 31 yeni sorguyu arşivdekilerle karıştırdı.** Önceden belirlenen 192 doğru ve en çok 12 yanlış yeni kabulü hedefi tutmadı. 80 temiz yeni sorguda dört yanlış kabul vardı. Sonraki frekans deneyi farklı bir gösterim kullanıyor.

[Ön plan](PLAN.md) · [Öğrenci](deney.py) · [Sayımlar](sonuc.json) · [Bağımsız denetim](../akis/denetle.py) · [Soru ve ses ayrımı](../veri/VERI.md)

## Yöntem

Tüm yöntemler galeride her ses için iki bitlik 64 hücreyi gerçekten 16 bayta paketleyip açtı. Galeri 80 adres, cihazdan alınan sorgu daha yüksek hassasiyette. Öğrenmede 0. grubun 160 galeri izinde her bandın %45, %72 ve %90 yüzdelikleri düzey sınırlarını belirledi. Galeriye yazarken eldeki temiz dalgaya da bağımsız seviye ve zaman değişimi uygulanmıştı.

Göreli gösterim her tek pencereyi kendi doğrusal ortalama enerjisine bölüyor. Logaritmik ölçümde bu, tüm 64 hücreden aynı log gücü çıkarmak demek. Mutlak sürüm bu adımı atlıyor. İki modelin hücre ağları ayrı eğitildi. Önceki 19 girdili mimaride her banttaki iki zayıf ölçü taban tahmini veriyor. Ağdaki 24 tanh birimi üzerinden her hücrenin temiz koddaki dört düzeyine ait olasılık öğreniliyor. Eğitimde 160 ses × 4 koşul × 64 hücre, 32 geçiş, Adam 0,006, en fazla 384 satır. Eğitimde eşleşmenin yaklaşık konumu biliniyor. Sınamada bilinmiyor.

Bir adayın puanı, tahmin edilen 64 olasılığın her birini geçmişteki ilgili sınıf sıklığına bölüp doğal logaritmalarını toplayarak hesaplanır. 13 konumlu yöntemde aynı gürültülü ölçüm üzerinde −48 ile +48 ms arasında 8 ms arayla farklı zaman pencereleri var. Her adayda en yüksek puanlı konum seçilir. Sıralamada rakip adresin farklı bir kayıt olması gerekir. Her adresin karşılaştırma sayısı 13 katına çıkıyor. Tek sorguda 80 yerine 1.040 adres ve konum çifti. Tek dinleme, eşit işlem maliyeti demek değildir.

Güven ağı 1. grupta her iki galeri yönünü kullanarak ilk adayın doğru olup olmadığını öğrendi. En yüksek puan, ikinci ve beşinciyle fark, beklenen değer ve standart sapma, beklenen değerden sapma, ölçekli sapma, en düşük hücre katkısı, en düşük bant sapması ve ortalama mutlak bant sapması. On girdi ve on tanh birimi ile iki çıkış. 30 geçiş, en çok 96 satır, Adam 0,004. Grup 2'de 240 gürültülü yenide en çok 12 ve 80 temiz yenide en çok dört hata koşulu altında toplam doğruyu en yüksek yapan ortak eşik seçildi. Ana ağın eşiği 0,567541125. Her kolda o kolun kendi eşiği kullanıldı.

## İlk değerlendirme • Grup 3

| Yöntem | İlk doğru | Doğru eski | Yanlış eski adres | Ret | Yanlış yeni | Toplam / 480 |
|---|---:|---:|---:|---:|---:|---:|
| Eski üç eylemli ağ, tek ölçüm | 81 | 18 | 5 | 217 | 10 | 248 |
| Eski ağ ve 47 profil, tek ölçüm | 172 | 81 | 9 | 150 | 11 | 310 |
| Mutlak düzey, 13 konum | 129 | 27 | 3 | 210 | 10 | 257 |
| Göreli düzey, merkez | 163 | 59 | 4 | 177 | 10 | 289 |
| Göreli, 13 konum, yalnız puan | 215 | 8 | 1 | 231 | 0 | 248 |
| **Göreli, 13 konum ve güven** | **215** | **170** | **14** | **56** | **31** | **379** |
| Hücre eğitimi karıştırılmış | 3 | 0 | 0 | 240 | 0 | 240 |

47 profil, eski temiz arşiv ve sorgudaki yeni kazancı birlikte ele almak için her ikisine uygulandı. Yeni veri üzerinde önceki ağ hiç yeniden eğitilmedi. Seviye bölümündeki aynı profil kontrolünde önceki galeri zaten kayıtlıydı. Farklı deneylerdir.

Ana model merkez okumaya göre 117 hatayı düzeltti ve 27 doğruyu bozdu. 31 yanlış yeninin 25'i jackson, 6'sı theo sorgularında gerçekleşti. Doğru eski ve yanlış yeni sayıları uçlarda 69/6, ortada 59/9 ve beyazda 42/16 oldu. Ters arşivde 170/19. Ana yönde üç başlangıç 170/31, 161/25 ve 153/27 verdi. Bağımsız denetim 0–3. grupların 640 PCM özetini, eğitimden üretilen model dosyasını ve farklı hesapla karar sayılarını doğruladı. Merkez kolundaki chosen dizisinin ilk hanesi merkez anlamına gelir. 13 konum taramasında ilk hane −48 ms'dir.

## Ek denetim ve ayrılan grup

[Ek plan](EK_PLAN.md) · [Kod](ek.py) · [12 aday](ayar.json) · [Son değerlendirme](../tepe/sonuc.json)

Her bantta düşük iki değerden kestirilen tabanı doğrusal güçten çıkarıp kalan toplamı tahmin ettik. 32 girdili hücre ağı, bu tahmine ek olarak düzeltmeden önceki enerjiyi ve frekanslar arası değerleri de gördü. Galeriyi geçmişte altı kez değiştirerek 19 girdili güven ağına daha çok yanlış aday gösterdik. 0 ve 1. gruplar eğitim, grup 2 aday ve eşik seçimi. Dört kodlama ve üç önsel ağırlığı arasından geçmiş yüzdelikler ve tam önsel düzeltmesi seçildi. Esas model 3.312 bayt, ek 6.464 bayt. Adres başına alan değişmedi.

Ek yöntem 3. grupta 166 doğru eski, 25 yanlış yeni verdi. Ayrılmış 4. grupta ana model 164 doğru eski ve 14 yanlış yeni, ek yöntem 178 doğru eski ve 18 yanlış yeni. Galeriye ve her sorguya bağımsız sabit log güç farkı eklemek ek yöntemin kararlarını değiştirmedi. Bu sonuç, eşitlenmiş gözlemde genel kazanca dayanmayı gösterir. Frekansa göre farklı kazanca veya kayıt kırpılmasına dayanıklılık göstermez.
