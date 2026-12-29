# T04–05 · 16 baytlık ses izinde güven

**Gürültülü 240 eski kayıtta doğru kabul 93'ten 158'e çıktı. Temiz 80 yeni kayıtta yanlış kabul 50'den 3'e indi.** Beyaz gürültüde yalnız 3/80 eski kayıt doğru kabul edildi. Ana koşulda 192 doğru kabul hedefi kaçtı. Birinci adayın sırası büyük ölçüde güven kararını sınırlıyor.

[Plan](PLAN.md) · [Hesap](deney.py) · [Sayımlar](sonuc.json) · [Veri kaynağı](../kaynak/veri/VERI.md)

## T04 · Eşiği yükseltmenin bedeli

BAG-0006 T09'un 16 baytlık kodlayıcısı ve sekiz gizli birimli aday ağı kullanıldı. Her satırdaki ilk üç sayı 0 dB uç, orta ve beyaz gürültünün toplamı. 240 eski ve 240 yeni kayda dayanıyor. Son iki sayı 80 eski ve 80 yeni temiz kayda ait. Aynı 160 kayıt dört ayrı koşulda kullanıldı.

| Eğitim ve eşik | İlk doğru | Doğru kabul | Yeniye yanlış | Temiz doğru kabul | Temiz yeniye yanlış |
|---|---:|---:|---:|---:|---:|
| Gürültülü, eski eşik | 191 | 93 | 11 | 80 | 50 |
| Gürültülü, ortak eşik | 191 | 43 | 1 | 59 | 2 |
| Karma, eski eşik kuralı | 186 | 74 | 5 | 44 | 0 |
| Karma, ortak eşik | 186 | 74 | 5 | 44 | 0 |
| Karma, her koşula sınırlama | 186 | 64 | 4 | 36 | 0 |

Eski eşik kuralı ayar grubundaki 240 gürültülü yeni kaydın 13. en yüksek puanını aşmayı gerektiriyor. Ortak kuralda temiz 80 yeni kaydın 5. en yüksek puanı da aşılmalı. Son kuralda dört ayrı koşulun her birindeki bu sınırların en yükseği alındı. Sınamada her yöntemin tek eşiği var. Gürültü türü çalışma anında verilmedi.

İlk satırdaki kararı aynı eğitimle yalnız eşiği 0,47149'dan 0,75506'ya çıkararak sıkılaştırınca 50 doğru gürültülü anı daha kaybedildi. Karma eğitimde her kaydın altı gürültülü görünümünden biri temiz görünümle değiştirildi. Güncelleme sayısı ve eğitim örneği sayısı aynı kaldı. Karma modelin eski kural ve ortak kural eşiği 0,56601 oldu. Böylece temiz hataları sıfırlarken 36 temiz eski kaydı da reddetti.

## T05 · Kod hangi frekansta tutuyor?

Aynı karma ağın birinci adayını sabitleyip ayrı bir ağla güvenini ölçtük. Ek ağ kendi grubunda birinci adayın doğruluğunu öğrendi. İlk iki aday puanının logit değerleri, farkı, birinci adayın sekiz kanal benzerliği ve sekiz zaman değişimi toplam 19 girdi verdi. Tam sürümde iki ayrı uyum ölçüsü sekiz frekansta hesaplandı. İlk ölçü, sorgu aynı yöntemle iki bite indirildiğinde sekiz zaman noktasının kaçında saklı kodla anlaştığı. İkinci ölçü, bir değerin adayın iki bitlik aralığına ne kadar yaklaştığı. Aralığa uzaklık karelerinin kanal ortalaması E için oy exp(−E/0,01). Ek ağ toplam 35 girdiyi sekiz tanh biriminden tek lojistik çıkışa aktardı. Ağın eğitiminde geçmiş doğru yanıtlar kullanıldı.

| Karar | İlk doğru | Doğru kabul | Yeniye yanlış | Toplam doğru / 480 | Temiz doğru / yanlış kabul |
|---|---:|---:|---:|---:|---:|
| Karma, en yüksek puan | 186 | 74 | 5 | 309 | 44 / 0 |
| İlk iki logit farkı | 186 | 72 | 2 | 310 | 61 / 3 |
| 19 girdili güven ağı | 186 | 97 | 6 | 331 | 70 / 3 |
| **35 girdili güven ağı** | **186** | **158** | **8** | **390** | **80 / 3** |
| Güven hedefleri karışık | 186 | 9 | 8 | 241 | 0 / 4 |
| Değişken ağırlık, kendi adayı | 201 | 54 | 2 | 292 | 79 / 5 |
| Yumuşak oy toplamı, kendi adayı | 181 | 80 | 0 | 320 | 80 / 3 |

Her yöntemde ortak eşik kuralı uygulandı. Her zaman ret 240/480 doğru eder. Tam ağda ilk 186 doğru adaydan 28'i reddedildi. Karma puana göre 90 hata düzeldi, dokuz doğru bozuldu. BAG-0006'daki ilk yönteme göre 76 hata düzeldi, sekiz doğru bozuldu. Temiz grupta bu son karşılaştırma 48 düzeltme ve bir bozulma verdi.

| Tam ağ | İlk doğru | Doğru kabul | Yanlış eski adres | Eski ret | Yeniye yanlış |
|---|---:|---:|---:|---:|---:|
| Uçlar | 80 | 79 | 0 | 1 | 3 |
| Orta | 76 | 76 | 0 | 4 | 3 |
| Beyaz | 30 | 3 | 3 | 74 | 2 |
| Temiz | 80 | 80 | 0 | 0 | 3 |

Beyaz gürültü 80 eski kaydın 50'sinde daha ilk adayda kaybettiriyor. Kalan 30 doğrunun 27'si reddediliyor. Yalnız güveni değiştirerek karma modelde 186 sınırının üstüne çıkılamaz.

## Dayanıklılık

Ters rollerde tam ağın 167 doğru ilk adayı, 148 doğru kabulü, 6 yanlış eski adresi, 10 yanlış yeni kabulü ve 378/480 toplam doğrusu var. Temizde 79 doğru kabul, bir yanlış eski adres ve 6 yanlış yeni kabul var. Bu son sayı 4 sınırını aşıyor. Beş başlangıçta ana rol için doğru kabul 155–161, yanlış yeni kabul 7–13, temiz yanlış kabul 2–4 oldu. Ters rollerin temiz yanlış kabulleri 5–8 aralığında. Aynı 160 örnek yeniden kullanıldığı için bunlar bağımsız doğrulamalar sayılmaz. Eşit puanda ilk adres seçildi. 61002'de gürültülü ağın ters grupta üç, 61004'te karma ağın ana grupta bir eşitliği vardı. Ana başlangıç 61001'de hiç eşitlik yoktu. İlk kod denetimindeki koşulsuz tek aday varsayımı bu nedenle eşitlikleri sayan denetimle değiştirildi.

**Sonuçlar görüldükten sonra eklenen kontroller.** Aynı 35 girişin son 16'sı mevcut özelliklerin kopyası olunca 106 doğru kabul ve 8 yanlış yeni kabul görüldü. Yalnız aynı kod oranı çift girilince 153 ve 10, yalnız yumuşak oy çift girilince 157 ve 5 oldu. Tam güven ağı önceki gürültülü adaylarla 155 ve 9, değişken ağırlıklı adaylarla 165 ve 13 verdi. Değişken ağırlıklı adaylarda 6 temiz yanlış kabul de vardı. Ayrı bir veri grubunda seçim yapılmadan bu varyantlardan birini ana sonuç yerine koymuyoruz.

## Tekrar

Aday grubu 15–22, güven grubu 23–30, eşik grubu 31–38 ve sonuç 39–46. Her grupta aynı kişiler ile rakamların başka söyleyişleri var. Eski sorgu, kaydın aynı zaman yapısındaki bozulmuş kopyası. Temiz kopya dijital olarak aynı. Arşivdeki ses izlerinin toplam alanı 80 × 16 = 1.280 bayt. İki ağın ağırlık ve ölçekleri toplam 624 adet float64, 4.992 bayt. Eşik, program ve hesap tamponları buna dahil değil. Ek ses veya ikinci ölçüm kullanılmadı. Güven ağı eşik ayarından önce seçilen adresi değiştirmez. Otomatik kalıcı yazma sınanmadı.

Ölçümleri üretip sonuçları denetlemek için bir üst dizinde `python3 -B tekrarla.py` çalıştırın.

JSON içinde runs → 61001 → coded ana güven ağıdır. İlk ölçüm runs → 61001 → noisy → noisy yolunda. Ek kontroller posthoc altında. İki tam CPU çalıştırmasında aynı JSON üretildi.
