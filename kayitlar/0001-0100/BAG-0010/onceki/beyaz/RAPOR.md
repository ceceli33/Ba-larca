# T04 • Bir daha dinlemek nerede işe yaradı?

**Ayrılan grupta 480 sorgunun 60'ı yeniden ölçüldü, altı hata düzeldi ve doğru karar kaybı olmadı.** İlk okumadaki dört yeni sorgu hatası ile iki yanlış eski adres kaldı. 50 ek gözlem beyaz gürültüdeydi. Düzelmelerin tamamı bu koşulda geldi. Diğer on ek gözlem bu örnekte yarar sağlamadı.

İlk yol BAG-0008 dar aralıkları ve kayıtlı ağı kullanır. 80 aday için 16 ayrı kanıt puanı, adres sırası ve güven üretilir. Yalnız reddedilen sorgularda karar ağı ilk ölçümden elde edilen on değere bakar. Grup 1'deki iki arşiv yönünde eğitim hedefi, iki ayrı parazit çekimindeki bant puanları toplandığında ilk adresin doğru olup olmamasıdır. Son ağ toplam kanıta, iki ilk adayın ortak kazananla uyumuna ve puan farklarına bakar. İki ağda da 10 gizli birim ve ikili çıkış bulunur. Birincide 10, ikincide 21 girdi var. Önceki kabulü geri alma yok. Kopyayı saymama kuralını biz koyduk. İlk ölçüyle aynı sayıları ikinci kanıt saymamak bu deneyde öğrenilmiş bir beceri değildir.

Grup 2'de en yüksek doğru artışı eksi 0,05 × ek gözlem gideri için iki eşik seçildi. En fazla 96 ek okuma ve 12 yanlış yeni hedefi bu ayar grubunda uygulanıyor. İlk eşik çevrimiçi her sorguda ayrı kullanılır. Kesin kota garantisi yoktur. Temiz ölçümün tekrarı özdeş olup kabul değiştirmez. Karşılaştırma betiği alternatifleri değerlendirmek için tüm retlerin ikinci okumalarını da hesaplar. Ayrı online yolu yalnız seçilen satırları puanlar ve sayımlar aynı çıkar.

| Grup 5, ana yön | Ek okuma | Doğru eski | Yanlış yeni | Toplam | Maliyet sonrası fark |
|---|---:|---:|---:|---:|---:|
| Tek ölçüm | 0 | 207 | 4 | 443 | 0 |
| Yalnız eşiği ayarla | 0 | 207 | 4 | 443 | 0 |
| Aynı sayıda rastgele seçim | 60 | 209 | 4 | 445 | −1 |
| Bütün retlerde ek ölçüm | 267 | 213 | 4 | 449 | −7,35 |
| Seçici ağ | 60 | 213 | 4 | 449 | +3 |
| Kopya, sabit engel | 60 | 207 | 4 | 443 | −3 |

Rastgele karşılaştırma tek kura ve sonradan eşitlenen bütçedir. Bütün retlerin altı düzeltmesi arasından 60/267 oranında rastgele örneklemenin beklenen kazancı yaklaşık 1,35'tir. Ters arşivde 48 yeniden ölçümle 436'dan 440'a çıkıldı. Ana ve ters arşivde ayrı 160 temiz sorguda üçer gereksiz istek oldu, ikisinde de 160 karar doğru. Bu giderler donanım enerjisi değildir.

**Ek parazit denetimi.** İlk sonuçtan sonra ağları ve 60 seçimi sabit tuttuk. 12 yeni parazit çekiminde toplam 445–451 doğru ve ortalama 447,33 elde edildi. Başlangıca göre artış ortalama 4,33 ve en düşük 2 idi. Gider sonrası ortalama 1,33 puan, 8 artı, 2 sıfır, 2 eksi. Tekrarların aynı birinci gözlemi ve aynı dosyaları paylaşması genellemeyi sınırlar.

**Ek birleştirme.** Sınırlar öğrenilmiş halde aynı iki ağı ayrı eğitmek eski grupta 37 reddin 22'sini kurtardı. Bunların 17'si zaten yalnız yeni sınırlarda kurtulmuştu. Önceki 203 doğru eskiden 3'ü kaybedildi, böylece 222 doğru eski ve 7 yanlış yeni elde edildi. Tek başına sabit aralıklarda tekrarın geri aldığı beş ile yeni sınırların geri aldığı 17'nin dördü ortaktı. Yeni grupta iki yöntemi birlikte kullanmak 220 eskiye ulaştı fakat 15 yeni sorgu hatasıyla 12 sınırını aştı. Tersinde 216 ve 5. Bu yöntem varsayılan yapılmadı.

Ana sonuçlar [son dizininde](../son/main.json), geriye dönük kontrol [past.json](../son/past.json), ek parazit deneyi [teyit.json](teyit.json). interval_by_clip, aynı kaydın üç kararını birlikte tutan 5.000 tekrarlı yüzdelik örneklemede toplam doğru farkının %2,5 ve %97,5 noktalarıdır. Aynı galeriyi ve iki kişiyi sabit tutar. Öğrenilmiş aralıklar için fark sabit dara göre, ek gözlemler için fark her kolun kendi tek gözlemine göredir.
