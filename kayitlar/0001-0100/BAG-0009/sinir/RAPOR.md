# T02–03 · Öğrenci frekans aralıklarını nerede daralttı?

**Öğrenci 16 aralığın 11’ini ilk 906,25 Hz’e ayırdı.** Özellikle 250–687,5 Hz arasına yedi dar bant yerleştirdi. Önceki elle seçilen düzende ilk 1.000 Hz’e sekiz bant ayrılmıştı. Öğrencinin seçtiği sınırlar beyaz gürültüde daha çok eski sesi öne getirdi. Kazancın tamamı onay kararına yansımadı.

Her sorgu için ayrı sınır seçilmedi. Önceki deneyimden ortak bir bölme öğrenildi ve sonraki bütün kayıtlarda aynı sınırlar kullanıldı. Bu bölüm 3. ve 4. gruplardaki bilinen sesleri inceliyor. Yeni 5. grup bu sayımlara ve model seçimine girmedi.

## T02 · Önceki deneyim nasıl kullanıldı?

Tek bir kaydın 4.096 frekans büyüklüğü var. Fiziksel örnekleme 8 kHz. İlk bileşen 0,9765625 Hz, son bileşen 4.000 Hz. Her aralığa sol sınırın üzerindeki ve sağ sınır dahil bileşenler giriyor. Aday sınırlar 31,25 Hz adımlı. En dar aralık 62,5 ve en geniş aralık 1.000 Hz. Bu sınırlar ve toplam 16 aralık tasarım kararıydı. İçteki 15 sınırı deneyim belirledi.

0. grupta 160 kaydın üç parazitli gözlemi kullanıldı. Her bir aralıkta temiz dalganın en güçlü bileşeninin yerini sakladık. Sorguda o yerdeki büyüklüğün bant içindeki sırasını aldık. Aynı kişi aynı rakamı yedi kez daha söylediğinde bu diğer kayıtların işaret ettiği yerler de rakip oldu. İyi aralık, doğru yerin sırasını bu yedi rakibin önüne geçiriyor. Sayısal yarar, rakiplerin ortalama log sırasından doğru yerin log sırasını çıkararak hesaplandı. Eşit büyüklükler ortalama sıra aldı.

Toplam 3.472 aralık değerlendirildi. Üç parazit türü için farklı ağırlıklar denenerek her ağırlıkta dinamik programlamayla 16 bitişik aralık seçildi. Ağırlıklar önce üçgen bir ızgaradan, sonra 96 adımda en zayıf türe ek pay verilerek üretildi. Ana eğitimde 59 ayrı bölme bulundu. Bunlar arasından en zayıf parazitteki toplam yararı en yüksek olan bölme alındı. Bu bir aday araması. Bütün olası sınır dizileri arasında küresel en iyiyi garanti etmiyor.

| Geçmişteki toplam log sıra farkı | Uçlar | Orta | Beyaz |
|---|---:|---:|---:|
| Eşit bant | 45,54 | 35,28 | 13,04 |
| Elle daraltılan | 46,85 | 27,87 | 17,03 |
| Öğrenilen | 45,58 | 29,34 | 20,60 |
| Eşleri karıştırarak seçilen sınırlar | 45,87 | 34,98 | 15,15 |

Bu değerler doğru karar sayısı değil. Üç tür içinde en düşük puanı beyaz gürültü verdiği için seçimde ağırlığı arttı.

**Öğrenilen sınırlar, Hz**  
0 · 156,25 · 250 · 312,5 · 375 · 437,5 · 500 · 562,5 · 625 · 687,5 · 781,25 · 906,25 · 1.125 · 1.781,25 · 2.375 · 3.218,75 · 4.000

Her aralık tek baytlık 256 konuma çevrildi. Kısa aralıkta komşu konumlar aynı ölçüyü tekrarlar. Uzun aralıkta komşu bileşenlerden en güçlüsü alınır. Kayıt başına 16 bayt, 80 kayıt için 1.280 bayt kullanılır. Ortak ağlar ve eşik 1.552 bayt, 15 iç sınır ayrıca 30 bayt. Çalıştırma sırasında sorgu, adres listesi ve hesap dizilerinin alanı bunlara dahil değil.

## T03 · Sınır öğrenmenin katkısı

BAG-0008'deki 14 girdili ve 12 gizli birimli bant ağı, aynı örnekleme ve eğitim ayarlarıyla 0. grupta yeniden eğitildi. 1. grup iki arşiv yönünde 10 girdili ve 10 gizli birimli güven ağını eğitti. 2. grup eşiği belirledi. Öğrenilen yöntemin eşiği 0,387931. Eşik grubunda 200 doğru eski, 7 yanlış yeni ve temizde sıfır yanlış yeni görüldü.

Parazitler aynı 80 eski dalga ile aynı kişilerden aynı rakamların 80 farklı söyleyişine ayrı ayrı eklendi. Toplam 480 karar var. Aşağıdaki eski ve yanlış yeni sütunlarının her biri 240 üzerinden. Ters sütunları eski ve yeni olarak seçilen söyleyişlerin rolleri değiştirildiğinde toplam doğruyu gösteriyor.

| Yöntem | Grup 3 eski | Yanlış yeni | Toplam | Ters | Grup 4 eski | Yanlış yeni | Toplam | Ters |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Eşit aralık | 191 | 4 | 427 | 424 | 175 | 0 | 415 | 420 |
| Elle daraltılan | 205 | 4 | 441 | 438 | 203 | 3 | 440 | 445 |
| Öğrenilen | 206 | 7 | 439 | 446 | 215 | 4 | 451 | 441 |
| Sınır eğitiminde eşler karışık | 200 | 7 | 433 | 435 | 197 | 3 | 434 | 438 |
| Bant ağı hedefi karışık | 0 | 0 | 240 | 240 | 0 | 1 | 239 | 240 |

Sınırları karıştırma kontrolünde her kişinin her rakam için sekiz söyleyişi arasında rastgele eş kuruldu. Sonraki ağlar doğru hedeflerle yeniden eğitildi. Diğer kontrolde sınırlar korunup yalnız bant ağının hedefleri karıştırıldı.

Öğrenilen sınırlar, doğru eşleri görmeyen sınır kontrolünü dört karşılaştırmada da geçti. Elle daraltılan sınırlara göre 3. grupta 10 hata düzelip 12 doğru bozuldu. 4. grupta 19 hata düzelip 8 doğru bozuldu. Rolleri ters çevirince farkların yönü de değişti. Aynı sesleri tekrar değerlendirdiğimiz için bu dört sayım dört bağımsız sınama sayılmaz.

### Beyaz gürültüde sonuç

Her hücrede sırasıyla doğru ilk aday, doğru eski kabulü ve yanlış yeni kabulü var. Üçü de 80 üzerinden.

| Yöntem | Grup 3 | Grup 3 ters | Grup 4 | Grup 4 ters |
|---|---:|---:|---:|---:|
| Eşit aralık | 66 / 31 / 3 | 60 / 27 / 3 | 69 / 16 / 0 | 67 / 25 / 4 |
| Elle daraltılan | 74 / 45 / 3 | 69 / 43 / 4 | 73 / 43 / 2 | 71 / 50 / 5 |
| Öğrenilen | 75 / 47 / 6 | 78 / 51 / 4 | 76 / 55 / 4 | 77 / 49 / 6 |
| Eşler karışık | 69 / 40 / 7 | 71 / 39 / 3 | 65 / 39 / 3 | 69 / 40 / 2 |

İlk sıradaki doğru adaylar dört durumda da arttı. 4. grup ters arşivinde 77 doğru adayın yalnız 49’u kabul edildi. İlk sırayı iyileştirmek tek başına yeterli olmadı. Öğrenilen yöntem iki grupta iki yönde de üç gürültü için en az 192 doğru eski, en çok 12 yanlış yeni ve temiz kayıtta en çok 4 yanlış yeni hedefini tuttu. Temiz sorgularda 80 eski kaydın tamamı onaylandı. Tek yanlış yeni 4. grup ters arşivinde görüldü.

## Denetimler ve tekrar

İlk kod kontrolünde sıra tablosuna büyüklük yerine adresle bakıldığı saptandı. Dizin düzeltildi ve dört genişlikte doğrudan karşılaştırmayla birebir denetim eklendi. Sayımlar düzeltilmiş sürüme ait. Sabit eşit ve dar izler 0–4. gruplarda eski izlerle birebir eşleşti. Aynı okuyucu önceki 3. ve 4. grupların bütün ortak sayımlarını yeniden üretti. Eşit ve dar yöntemler baştan eğitildiğinde eski ağırlıklar bayt düzeyinde aynen elde edildi. Öğrenilmiş sınırlar için de ikinci çalıştırmada ağırlık dosyası ve sayımlar birebir aynı çıktı.

Çalıştırmak için [ana kılavuzdaki](../README.md) `tekrarla.py` komutunu kullanın. Gerekli ölçümleri ve modelleri bu betik üretir.

[Plan](PLAN.md) · [Kod](deney.py) · [Modeli üret](../tekrarla.py) · [Sayımlar](sonuc.json) · [Önceki yöntemin açıklaması](../onceki/tepe/RAPOR.md)
