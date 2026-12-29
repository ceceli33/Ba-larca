# T02–04 · Doğru adresi bulunca ne kadar güvenmeli?

**Önceki 5. grupta hız değiştiğinde 95 doğru kabulden 160'a çıktık.** Eski ilk adrese yeni bir güven puanı vermek tek başına 158 doğru kabul sağladı. Adayları yeniden sıralamak iki doğru daha kazandırdı. Normal hızda doğru kabul 207'den 203'e indi. Değişen hızda 192 doğru kabul hedefi hâlâ karşılanmadı.

[Plan](PLAN.md) · [Kod](deney.py) · [Sayımlar](sonuc.json) · [Modeli üret](../tekrarla.py)

## T02 • Eşiği gevşetmek

Aynı kişinin aynı rakamı başka bir defa söylemesi yeni kayıt sayılıyor. Eski sorgular arşivdeki dijital dalganın bozulmuş biçimi. Grup başına 160 ayrı kayıt var. Aynı 80 eski ve 80 yeni kayıt üç farklı parazitle tekrar edildi. Böylece olağan veya değişmiş hızda 240 eski ve 240 yeni sorgu oluştu.

| 5. grup, değişen hız | İlk doğru | Doğru kabul | Yanlış eski adres | Yanlış yeni kabul | Toplam doğru |
|---|---:|---:|---:|---:|---:|
| BAG-0009 korumalı karar | 207 | 95 | 1 | 1 | 334 |
| Yalnız ek eşiği gevşet | 207 | 202 | 6 | 47 | 395 |
| BAG-0009 ek eşik çifti | 207 | 124 | 0 | 3 | 361 |
| Önceki kaba ölçek araması | 207 | 185 | 3 | 20 | 405 |
| Kaba arama, eşik yeniden ayarlı | 207 | 165 | 1 | 5 | 400 |
| Önceki ilk adrese yeni güven | 207 | 158 | 0 | 4 | 394 |
| **Yeni aday sırası ve güven** | **219** | **160** | **0** | **3** | **397** |

Klasik gevşetme, ayar grubunun ana yönünde hem olağan hem değişen hızda 192 doğru eskiye ulaşan en sıkı ek eşiği 0,13541 olarak seçti. 5. grup hız sınamasında 202 eski kaydı kurtarırken 47 yeni kaydı yanlış kabul etti. Normal hızda 59, temiz 80 yenide 28 hatası vardı. Önceki ek eşik çifti 0,91070 ve 0,87074 olarak korundu.

Kaba arama kendi eşiğinde toplam 405 doğruyla yeni ağın üstünde kaldı, 20 yanlış yeni kabulüyle 12 sınırını aştı. Aynı hata bütçesiyle ayardaki eşiğini 0,87551'e çıkardığımızda 400 doğru ve beş yanlış yeni kabulü verdi. Bu koşulda yeni ağdan üç fazla toplam doğrudur. Olağan hızda ise bu ayarlı arama 192 eski, dört yanlış yeni ve 428 toplam doğru elde etti. Yeni ağ 203 eski, dört yanlış yeni ve 439 toplam doğru verdi.

## T03 • Yeni güveni nasıl öğrendi?

- Orijinal 16 baytlık kodun her frekans bandındaki tepe adresi değişmiyor. Her sorguda 80 adayı tek tek karşılaştırıyoruz. Olay başına yalnız bir ölçüm var.
- İlk puanları önceki dar frekans okuyucusundan aldık. Ardından 61 olası frekans oranını deneyen kaba aramayla aynı okuyucuyu tekrar çalıştırdık. Ayrı bir hesapta önceki 121 oranlı karşı bant doğrulamasını kullandık.
- Yeni ölçü, her adayın tepesine yakın frekansların sıra ve genlik kaybını, aynı banttaki en güçlü frekansla karşılaştırıyor. Medyan ile en güçlü frekans yakınsa o banttaki küçük farklara daha az ağırlık veriyor. Yakındaki iki komşu frekansın desteğini de katıyor. 121 oranın en güçlü değeri, ortalama desteği ve kaymasız değeri ayrı tutuluyor. Bu ölçülerin katsayıları değerlendirme öncesinde seçildi.
- Aday başına 52 girdiyle 16 gizli birimli ağ, eski yanıtın yanı sıra altı puana göre en güçlü iki yanlış adresin birleşimini gördü. Aynı adayın tekrarları o sorguda tek sayıldı. Aday eğitimi grup 0, her iki arşiv yönü, olağan, değişmiş ve temiz sorgularla yürüdü. 24 geçiş, en çok 192 örneklik gruplar ve 0,0035 Adam adımı kullanıldı.
- Grup 1'de 69 girdili, 12 gizli birimli iki güven ağı eğitildi. Biri önceki korumalı sistemin, diğeri yeni sistemin ilk adayını değerlendirdi. İkisi de diğer adaylarla farkı ve eski puanların uzlaşıp uzlaşmadığını görüyor. Hedef, seçilen adresin doğru olmasıydı. Yeni kayıtların hedefi sıfırdır. 27 geçiş, en çok 96 örneklik gruplar ve 0,003 Adam adımı kullanıldı.

Yeni güven ağları önceki kaydın kabulünü geri çevirebilir. Aynı aday kolu da yeni aday ağının puanlarından yararlanıyor. Böylece adresi değiştirmeden ne kadar ilerlenebileceğini ölçüyor. Bu kol yalnız eski özelliklerle eğitim anlamına gelmiyor. Eski ağlar da daha önce grup 0 ve 1 ile eğitildi. Koşul adı, gerçek hız oranı, dosya, rakam, doğru adres ve diğer sorguların sonuçları öğrenilmiş karar için kullanılmadı.

## T04 • Güven puanının anlamı

Grup 2'de ilk aday doğruluğuna göre puanların logit değerine pozitif eğimli doğrusal dönüşüm ve ardından lojistik işlev uygulandı. Ana ağda eğim 0,62139 ve sabit −0,06971. Hata kısıtları her iki arşiv yönünde ayrı uygulandı. Olağan ve hız koşullarının her birinde en çok 12/240, temiz koşulda en çok 4/80 yanlış yeni kabulüne izin verildi. Toplam doğruyu en yüksek yapan ham eşik 0,70949 oldu. Kalibrasyon sonrası karşılığı 0,61896. Aynı eşik bütün sorgulara uygulanıyor. Pozitif eğimli bu dönüşüm kabul kararlarını değiştirmedi.

Brier kaybı, ilk adresin doğru olma tahmini ile gerçek sonuç arasındaki kare farkın ortalamasıdır. Daha düşük değer daha iyi. Önceki yöntemlerde kilitli adreslere verilen yapay 2 değeri yerine bu adresi seçen önceki ağın kendi olasılığını kullandık. Aday sırası değiştiğinde doğruluğu tahmin edilen olay da değişir.

| 5. grup | Olağan | Hız değişti | Temiz |
|---|---:|---:|---:|
| Önceki ilk aday | 0,0595 | 0,0908 | 0,0412 |
| Aynı ilk aday, yeni güven | 0,0475 | 0,0632 | 0,0051 |
| Yeni sıralama, ham güven | 0,0448 | 0,0842 | 0,0029 |
| Yeni sıralama, ayarlı güven | 0,0474 | 0,0807 | 0,0055 |

Kalibrasyon bu grupta hız değişirken Brier kaybını azalttı. Olağan ve temiz seste ters etki yaptı. Aynı adrese verilen yeni güven, hız değişiminde en iyi Brier değerini aldı.

### Ana yöntemin geriye dönük sayımları

Üçlüler ilk doğru, doğru kabul ve yanlış yeni kabulü gösteriyor. Son sütun 80 yeni temiz sesteki yanlış kabul sayısıdır.

| Grup ve yön | Olağan | Değişen hız | Temiz hata |
|---|---:|---:|---:|
| 2 ayar | 223 / 202 / 12 | 211 / 157 / 3 | 3 |
| 2 ayar, ters | 226 / 193 / 9 | 210 / 156 / 9 | 4 |
| 3 ana | 229 / 201 / 6 | 214 / 163 / 4 | 0 |
| 3 ters | 227 / 200 / 7 | 217 / 156 / 1 | 1 |
| 4 ana | 234 / 199 / 2 | 221 / 155 / 1 | 2 |
| 4 ters | 230 / 199 / 4 | 214 / 161 / 4 | 2 |
| 5 ana | 232 / 203 / 4 | 219 / 160 / 3 | 0 |
| 5 ters | 226 / 197 / 7 | 210 / 156 / 4 | 0 |

5. grup ana yönde, hız değişirken önceki korumalı yöntemin 67 hatası düzeldi, dört doğrusu bozuldu. 219 doğru adayın 59'u reddedildi. Bunların 22'si orta bantta, 37'si beyaz gürültüdeydi. Uç parazitinde 80 doğru adresin tamamı kabul edildi. Olağan hızda yedi hata düzelirken 11 doğru bozuldu. Ters roller aynı sesleri kullandığı için yeni kişi veya bağımsız dosya sayısını artırmaz. Buradaki bütün gruplardan daha önce sonuç alınmıştı. Ayrı yeni kayıt kontrolü paket kökündeki çalışmada yapılır.

## Tekrar ve uygulama

Çalıştırmak için [ana kılavuzdaki](../README.md) `tekrarla.py` komutunu kullanın. Gerekli ölçümleri ve modelleri bu betik üretir.

Ağırlık dosyası 12.052 bayt. Buna iki güven ağı, yeni aday ağı, kontrol eşikleri ve kalibrasyon parametreleri dahil. Önceki ağların dosyaları ve geçici hesap belleği ayrıca gerekli. 80 iz toplam 1.280 bayt. Sorgu başına 4.096 ölçü okunuyor. 121 oran, 80 aday ve 16 bantta 154.880 konuma iki ayrı destek hesabı uygulanıyor. Kaba arama ayrıca 78.080 konumu yokluyor. İki tam CPU çalıştırmasında sonuç ve ağırlık baytları aynıydı.

Uygulama işlevi deploy(raw, u, blob) arşivin baytlarını, her satırında 4.096 adet uint8 ölçü bulunan sorguları ve ağırlık dosyasının baytlarını alır. Sıfırdan başlayan adres, olasılık ve eşiği döndürür. Kabul için olasılık eşikten büyük olmalıdır. Grup 5 hız sınamasında 480 kararın sayımı, 70 sorguda arşiv ve sorgu sırasını değiştirme, 15 sorguda tek tek okuma kontrolleri geçti. Önceki korumalı karar, çift eşik ve kaba aramanın sayımları [eski sonuçlarla](../onceki/son/motion.json) aynıydı.
