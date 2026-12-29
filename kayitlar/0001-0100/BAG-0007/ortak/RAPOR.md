# T08–10 • Sesi tanıma, güven ve eylem

## Deney birimi

[Plan](PLAN.md) · [Kod](deney.py) · [Ana sonuçlar](sonuc.json) · [Denetim](../karar/denetle.py) · [Ek plan](EK_PLAN.md)

Önceki çalışmadaki iki konuşmacının 640 sesini kullandık. Kişi ve rakam başına kayıt numaraları 15–22 hücre eğitimi, 23–30 güven eğitimi, 31–38 eşik, 39–46 son sınama. Son sekizlinin ilk dört sesini arşivledik. Ters sınamada son dördünü arşivledik. Adres ve sorgu sıralarını karıştırdık. Bir ses, herhangi bir parazit olmadan önce aynı kişi tarafından aynı rakam söylense bile farklı bir kayıtsa yeni sayıldı. Her galeri 80 adresten oluştu. Eski sorgu temiz arşivdeki aynı dijital dalganın gürültülü biçimi. Her sorguda 8 frekans × 8 zaman diliminin logaritmik enerji ölçüleri var. Kaynakta seslerin genliği kare ortalamasının kareköküyle eşitlenmiş. Her yeni ölçüm aynı dalgaya aynı türde, bağımsız örneklenmiş parazit eklenerek üretildi.

Her üç parazitte aynı 80 eski ve 80 yeni kayıt kullanıldı. Uçlarda 35–105 Hz ile 3.400–3.900 Hz, ortada 500–2.200 Hz, üçüncü durumda beyaz gürültü. Her birinde sinyal ve toplam parazit eşit güçte. Dolayısıyla 480 kararı 480 ayrı kayıt gibi yorumlamıyoruz. Temiz kontrol bunların aynı 160 özgün ses üzerinden gürültüsüz sorgulanmasıdır. 0006'daki ölçüleri kullanarak yöntem geliştirdik. Son grup eğitimden ayrı ama eski rapordan biliniyordu.

## T08 • 16 baytın içeriği

BAG-0006 arşivi her bandı kendi içinde ölçekleyip şekli saklıyordu. Burada eğitimdeki 160 temiz sesteki her frekansın %45, %72 ve %90 yüzdeliklerini kullanarak her anın log enerjisini dört sınıftan birine çevirdik. Üç sınır mühendislik tercihi. 64 adet iki bitlik hücreyi baytlara yazıp açtık. Galeride 80 farklı iz ve 1.280 bayt var. Sorgu tarafında daha hassas enerji ölçüleriyle hesap yapılıyor.

Hücre ağı 19 girdiden 24 tanh birimine ve 4 olasılığa gider. Ham düzey, banttaki en küçük iki değerin ortalaması, ortalama, standart sapma, tepe, üç fark, göreli taban ve taban çıkarılmış log enerji ile üç sınırın her biri için üç uzaklık kullanılır. Eğitimde her sesin temiz ve iki kez üç gürültülü hali aynı temiz kodu tahmin eder. 71.680 hücre sunumu, 26 geçiş, en çok 512 örneklik gruplar, Adam adımı 0,007. Çıkış bir hücrenin temiz kayıtta dört düzeyden hangisine ait olabileceğini tahmin eder.

Adayın her hücresinde tahmin edilen olasılığın, temiz eğitimde o sınıfın o banttaki sıklığına oranının doğal logaritması toplanır. Bu, ortak görülen sınıfların baskınlığını azaltan bir puandır. Hücreler bağımsız olmadığından toplam puan doğrudan bir doğruluk olasılığı sayılmaz. En yüksek puan adresi seçer. Güven ağı, en iyi aday puanı, ikinci ve beşinci adayla fark, puanın beklenen düzeyden sapması, standartlaştırılmış sapma, beklenen değer ve standart sapma, en düşük hücre puanı, en zayıf bant sapması ve ortalama mutlak bant sapmasını alır. On girdi, sekiz tanh birimi ve iki çıktı. Geçmişte ilk adayın doğru olmasını öğrendi. İki galeri yönü ve farklı gözlemler dahil 3.200 örnek, 25 geçiş, en çok 128 örneklik gruplar, Adam adımı 0,006. Her iki ağda ölçekleme yalnız eğitimden. Parametreler float32, hesaplar float64.

Güven sınırı ayarda en fazla 12/240 gürültülü ve 4/80 temiz yeni yanlışı veren gevşek sınırdır. Eşitlikte ret. Hedef en az 192 doğru kabul ile bu iki sınırı birlikte tutturmaktı. Ana tohum 7007.

| Yöntem | İlk doğru | Doğru eski | Yanlış adres | Eski ret | Yanlış yeni | Doğru / 480 | Temiz yanlış yeni / 80 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0006 ağ ve eski eşik | 191 | 93 | 2 | 145 | 11 | 322 | 50 |
| Yeni kod, doğrudan kare uzaklık | 92 | 0 | 0 | 240 | 0 | 240 | 2 |
| Hücre hedefleri karışık | 0 | 0 | 3 | 237 | 0 | 240 | 3 |
| Yalnız hücre kanıtı | 238 | 237 | 1 | 2 | 12 | 465 | 2 |
| Hücre ve güven ağı | 238 | 238 | 2 | 0 | 14 | 464 | 2 |

**Ana ağ yeni hata sınırını iki örnekle aştı.** Güven ağı eklenmeden ana yönde hedef tutuldu ama ters yönde 235 doğruya karşı 16 yanlış yeni çıktı. Güvenli ana yöntem ters yönde 238 doğru ve 17 yanlış yeni buldu. Beş başlangıçta 238 doğru değişmedi, yanlış yeni 9–14 arasında. Eşik grubunda izin verilen yanlış sayısı sınama grubuna taşınmadı. Adresleri ters sırayla tarayınca sonuçlar korundu.

## T09–10 • Ek gözlem ve süre hassasiyeti

En yüksek adayın doğru olma puanı 0,5'e en yakın 120 sorguyu seçtik. Ölçümden önce yalnız ilk sorgu kullanıldı. Yeni ölçümü doğrusal enerji uzayında ilk ölçümle ortalayıp tekrar puanladık. İlk grupta 3 düzeltme, 6 bozulma ve 461/480 doğru. Eski kabul 239, yeniye yanlış 18. Kopyalama fark yaratmadı. Rakip farkıyla seçim 462, eşiğe yakınlık 458, tümüne ek ölçüm 460, eşit sayıda kura beklentisi 463 doğru. Kura beklentisi, her ölçümün değişime katkısının 120/480 kadarıyla hesaplandı. Beş başlangıçta kuşku seçiminin net değişimi −3, −4, −1, −3, −6 oldu. Ters grubun ilk tohumunda net +1 görüldü. Seçim kuralını biz belirledik.

Her hücrede güç düzeyinin %75'i ile önceki hücrenin %25'ini karıştırınca doğru ilk aday 222, doğru kabul 110 ve yanlış yeni 12 oldu. Bu, gerçek bir kayıt kaymasının ancak yapay bir benzetimidir. [Ayrı okuma](../karar/denetim.json), ana ağın eğitim ve hücre hesaplarını paylaşarak farklı arşiv kodlaması ve aday hesabıyla 2.560 ilk sorgu ile 360 ek okumayı doğruladı.

## Ek 1 • Eşik ve iki ölçümün uzlaşması

İlk sonuçlar görüldükten sonra [ek hesap](ek.py) ile ayarda toplam doğruyu en yüksek yapan eşiği seçtik. Hata sınırları aynı. Eşitlikte daha az yeni yanlış, ardından daha yüksek eşik seçildi. Ağları değiştirmedik. Ana tohumun güven eşiği 0,075959'dan 0,3171'e çıktı. Gürültüde 237 doğru eski, 8 yanlış yeni ve iki yanlış adresle 469 doğru. Temiz 80 eski kabul, 1 yeni yanlış. Ters 236 doğru ve 9 yeni yanlış. Doğru eski ile yanlış yeni hedefleri ve temiz sınır beş başlangıçta iki yönde de korundu.

Eşiğe yakın 120 sorguda aynı adres ve her iki puan da sınırı aştığında kabul etmek 237 doğruyu korudu, yanlış yeniyi 6'ya indirdi. Ters yönde iki doğru eski ve iki yanlış yeni birlikte azaldı. İlk yöndeki beş başlangıcın net kazanımları +2, 0, 0, +2, −2. Bu kontrol tek başına kalıcı kazanç göstermedi. [Sayımlar](ek.json)

## Ek 2 • Komşu zaman ve genlik

Aynı kod, iki ek komşu girdi, tek hücre ağı ve yalnız hücre puanı ile yapılan ayrı deneyde eğitim verisini iki kez sunduk veya ikinci gösterimde ±1 dB kazanç ve rastgele %0–40 komşu karışımı uyguladık. İkisinin de ayar eşiği olağan ölçümle seçildi. Çeyrek zaman karışımında doğru kabul 81'den 129'a çıktı, olağan koşulda ise 237'den 183'e düştü. Buradaki ağlar üç eylemli sürüme dahil değil.

## Ek 3 • Öğrenen eylem seçimi

[Üç eylem](eylem.py) ve [ham sonuçlar](eylem.json). 7007 hücre ağı sabit, iki ölçüm sonrası hücre kanıtı eşiği 24,8617. Güven ağından bağımsız eylem ağı aynı on girdiyi 12 tanh birimine ve altı çıkışa taşır. Geçmişte ilk adayın doğru olması, sesin yeni olması veya eski ama yanlış aday seçilmesi üç farklı durumdur. Bunlardan her biri, ek sorgu sonrasında doğru veya yanlış karar ile birleşince altı sınıf olur. 23–30 grubu için kişi ve rakam başına dört rastgele arşiv örneğiyle 12 galeri, iki kanal yönü ve üç parazit kullanıldı. 11.520 eğitim satırı 160 ayrı sesin türevleridir. Eğitim 24 geçiş, en çok 128 örneklik gruplar, Adam 0,005. Ağ, yeni seslerin kullanım anındaki doğru yanıtlarını görmedi. Gözleme ait hangi eylemin başarılı olduğu geçmişte tam bilgiyle simüle edildi.

Ağ ilk adresi kabul, yeni diye reddet ve ek gözlemle karar için üç başarı puanı üretir. İlk ikisinin büyüğüne göre ek ölçümün beklenen farkı pozitifse en yüksek 120 farka öncelik verilir. Bütçe kuralı ve ikinci ölçüm birleşimi elle verildi. Tüm grubu sıralamak gerekiyor. Eylem seçiminde ayrı yanlış kabul maliyeti yok. İlk ağ başlangıcı 7121.

| Eylem | Ek | Doğru eski | Yanlış yeni | Yanlış adres | Doğru / 480 |
|---|---:|---:|---:|---:|---:|
| Tek gözlem | 0 | 235 | 4 | 1 | 471 |
| Öğrenilmiş ek fayda | 120 | 236 | 3 | 1 | 473 |
| Kopya ile son karar kuralı | 0 | 235 | 4 | 1 | 471 |
| İki doğrudan eylem puanı yakın | 120 | 238 | 10 | 1 | 468 |
| Hücre eşiğine yakın | 120 | 238 | 9 | 1 | 469 |
| Hepsine yeni ölçüm | 480 | 238 | 10 | 1 | 468 |

Kura beklentisi 470,25. Kopya, son kararı veren kural değiştiği için bir doğruyu ve bir yanlışı yer değiştirdi. Öğrenilen seçici uç, orta ve beyaz gürültüye 9, 35 ve 76 ek ölçüm ayırdı. Beş karar değişti. Üç hata düzeldi, bir doğru bozuldu, bir eski sorgu reddedilirken bu kez yanlış adrese bağlandı. Ters yönde 234 doğru eski, 5 yanlış yeni, 469/480. Temiz tek ölçüm her iki yönde 160/160. Eylem ağının beş başlangıcında net katkı ana yönde +2, 0, +1, +1, +2 ve ters yönde +2, 0, 0, +1, −1. Hücre ağı bu beş koşuda aynı. Öğrenme hedefleri karıştırıldığında toplam 158/480 oldu. Ek okuma faydası küçük ve koşula bağlı.

## Ek 4 • Kaydedilen ağ ve sınırlar

[Hızlı çalışma](../dinle.py) ve [sağlamlık kontrolü](../saglamlik.py). Sonradan 15, 30 ve 60 ek ölçümde ana sonuç 474, ters 469 oldu. 120 ölçümde 473 ve 469. Kalıcı bütçe seçimi için yeni kayıtlar gerekiyor. Adresler rastgele sıralanıp doğru yerine çevrilince karar ve seçilen sorgu sırası korundu. Son ağda aynı güç kayması iki gözleme de eklendiğinde +2 dB'de 51/240, önceki dilimden %25 karışımda 71/240, sonraki dilimden %15 karışım ve +0,8 dB'de 66/240 doğru eski kaldı. Bunlar RMS eşitlemesinden sonra sayısal enerji tablosuna eklenen bozulmalar. +2 dB, ham sesin mikrofon öncesi genliğini artırıp baştan normalleştirme işlemiyle aynı şey değildir. [Bütçe ve hassasiyet sayımları](saglamlik.json)

Tekrar sırasında geçici dizinde oluşturulan ağırlık dosyaları little-endian float32 parametre ve ölçeklerden oluşur. ogrenci.bin içinde hücre sınırları, önseller, hücre ağı ve güven ağı için 3.200 bayt, sonunda iki float64 eşik için 16 bayt var. eylem.bin 920 bayt. Eylem sürümü hücre ağından ve ikinci eşikten yararlanır, ilk güven ağını karar için kullanmaz. Bu dosyaların yanında geçici hesap alanı ve arşiv gerekir. Temiz kopyada tekrar betiği 10 JSON çıktısının bayt eşitliğini ve iki geçici dosyanın SHA-256 özetlerini kontrol eder.
