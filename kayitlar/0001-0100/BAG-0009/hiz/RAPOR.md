# T05–06 · Hız farkı varsa eski kararı değiştirmek

**Öğrenci olağan sesteki kararları korudu. Hız değiştiğinde eski otomatik arama daha çok anıyı buldu.** Önceden incelenen 4. grupta, %1 uzatmada yeni öğrenci 240 eski sorgunun 89'unu doğru kabul etti. Değişiklik yapmayan okuyucuda bu sayı 1, eski otomatik aramada 179'du. Yeni bir sesi eski sanma sayıları sırasıyla 6, 5 ve 18 oldu. Doğru kabul hedefi 192, yanlış yeni kabul sınırı 12 idi.

[Plan](PLAN.md) · [Kod](deney.py) · [Sayımlar](sonuc.json) · [Modeli üret](../tekrarla.py)

## Hangi kararı koruyoruz?

BAG-0008'in dar alt bantlı okuyucusu ve 16 baytlık ses izi aynı kaldı. Bu okuyucu bir anıyı kabul ettiyse ana yöntemde kararı kesinleşiyor. Reddettiyse iki küçük ağ ikinci bir değerlendirme yapıyor. Ek dinleme yok. İlk sorgunun 4.096 yarım desibel basamaklı frekans ölçüsünü yeniden kullanıyoruz. Ölçek düzeltmesinin kendisi yeni bir ses kaydı oluşturmuyor. Her adayın tepe adresinin, sorguda ortak bir frekans kaymasıyla ne kadar iyi uyuştuğunu hesaplıyor.

**T05.** Sorgunun ilk sekiz frekans bandında 128, sonraki dört bandında 256, son dört bandında 512 ölçü var. Bir frekansın kendi bandındaki genlik sırası r, bant genişliği w örnek olmak üzere destek w / (1,7 × r²). Eşit genlikler sırayı paylaşıyor. Merkezin ağırlığı 0,58. Sağa ve sola bir adımın her biri 0,18, iki adımın her biri 0,03. Bant dışından örnek alınmıyor. Ağırlıklı ortalamanın 0,65 katına 0,35 eklenip doğal logaritma alınıyor. Bunlar elle belirlenmiş katsayılar.

Her arşiv kaydında 0,97–1,03 arasında 0,0005 adımla 121 frekans oranı sınanıyor. Bandı terk eden tepe oy vermiyor. Çift numaralı sekiz bant bir oran öneriyor. Tek numaralı sekiz bantta önerilen oranın puanı hesaplanıyor. Tekten çifte de aynı işlem yapılıyor. İki grubun kullandığı frekanslar ayrık. Kaynakları aynı dalga olduğu için sonuçlarını bağımsız iki gözlem saymıyoruz. Son ağ ayrıca tüm frekansların ortak en iyi oranını ve değişiklik yapılmadığındaki desteği görüyor.

**T06.** Grup 0'da birinci ağ 16 özellikten 12 gizli birimle adayları sıralıyor. Her eski sorguda doğru adres, bütün sorgularda en güçlü dört yanlış adres kullanılıyor. Grup 1'deki ikinci ağ 18 özellikten 10 gizli birimle ilk adayın doğruluğunu tahmin ediyor. İki ağ da normal ve hızı değişmiş örneklerle, iki galeri yönünde eğitildi. Ağlara gerçek hız, konuşmacı, rakam, parazit türü ve kayıt sırası verilmedi. Önceki modelin olasılığı ve eski adresle uyuşma güven ağında kullanıldı. İki grubu birbirine doğrulatan altı özelliği çıkaran ayrı bir kontrol de eğitildi. Bu kontrol tüm bantların ortak en iyi puanını kullanmaya devam ediyor.

## Ana sonuçlar

Her hücrede ilk sayı 240 eski sorguda doğru kabul, ikinci sayı 240 yeni sorguda yanlış kabuldür. Her satır aynı 160 kaydın uç, orta ve beyaz gürültü karışımlarını kullanır. Bu üç karışım farklı kişi sayısını artırmaz. Ters yönde önceki dört kaydın yerine aynı kişi ve rakamın diğer dört söyleyişi arşivlenir.

| Grup ve koşul | Donmuş | Eski arama | Ana yöntem | Doğrulama girdileri yok | Ek eşik çifti |
|---|---:|---:|---:|---:|---:|
| 3 olağan | 205 / 4 | 205 / 13 | 205 / 4 | 205 / 4 | 197 / 2 |
| 3 olağan, ters | 203 / 5 | 199 / 14 | 203 / 5 | 203 / 5 | 197 / 2 |
| 3 rastgele hız | 4 / 1 | 183 / 14 | 90 / 1 | 89 / 1 | 125 / 3 |
| 3 rastgele hız, ters | 5 / 3 | 171 / 11 | 93 / 3 | 92 / 3 | 127 / 3 |
| 4 olağan | 203 / 3 | 205 / 11 | 203 / 3 | 203 / 3 | 192 / 2 |
| 4 olağan, ters | 210 / 5 | 207 / 13 | 210 / 5 | 210 / 5 | 200 / 3 |
| 4 rastgele hız | 4 / 2 | 177 / 13 | 90 / 2 | 88 / 2 | 122 / 2 |
| 4 rastgele hız, ters | 1 / 4 | 174 / 16 | 96 / 4 | 93 / 4 | 128 / 4 |
| 4 sabit %1 uzatma | 1 / 5 | 179 / 18 | 89 / 6 | 88 / 5 | 131 / 3 |
| 4 sabit %1 uzatma, ters | 3 / 4 | 184 / 10 | 100 / 4 | 95 / 4 | 136 / 6 |

3 ve 4 daha önce kullanılan seslerden oluşuyor. Bu betik 5. gruba erişmiyor. Rastgele süre oranı her kayıtta iki yönden birine %0,2–2,5 değişiyor. Doğrusal yeniden örnekleme perdede de değişim yapıyor. 4. gruptaki sabit %1 deneyi BAG-0008'in ayrı parazit çekilişini kullanıyor.

## Kazanç nerede kayboldu?

4. grubun %1 uzatmasında ana yöntemde 195 doğru adres ilk aday oldu. Bunlardan 106'sı reddedildi. Kabul edilen 89 doğrunun 78'i uç, 10'u orta ve yalnız biri beyaz gürültüdeydi. Eski seslerden biri yanlış adrese bağlandı. Bütün sorgularda 88 karar düzeldi ve bir doğru karar bozuldu. Olağan koşulda iki grupta ve iki galeri yönünde de nihai kararların tamamı sabit kaldı.

Grup 2'de donmuş okuyucu olağan koşulda zaten 12 yanlış yeni kabulüne ulaşıyordu. Hiçbir kabulü geri almamak, yeni önerilerin bu koşulda tek bir yanlış daha eklememelerini gerektirdi. Ayarlanmış ek eşik bu yüzden 0,9870 oldu. Rastgele hızda 197 doğru ilk adayın yalnız 96'sı geçti. Hızı değişmiş geçmiş gruplarda ayrı doğrulamayı eklemek, buna ait altı girdiyi çıkarmaya göre 1–5 ek doğru kabul sağladı. %1 uzatmada bir ek doğru ile bir ek yanlış birlikte geldi. Büyük bir kazancı yalnız karşı bant doğrulamasına bağlayamıyoruz.

**İlk sonuçlardan sonraki ek kontrol.** Grup 2'de aynı iki ağla hem önceki kabulü hem ek kararı yeniden ayarladık. Önceki eşik 0,5203'ten 0,9107'ye çıktı. Ek eşik 0,8707'ye indi. Bu seçenek eski kabulü geri alabiliyor. Olağan durumda grup 4'te dört düzeltmeye karşı 14 bozulma, %1 uzatmada 133 düzeltmeye karşı bir bozulma verdi. Hız değişimini tolere etme ve olağan kararı koruma hedefleri burada çatıştı.

## Tekrar

İki tam çalıştırmada sayımlar ve ağırlık baytları aynıydı. Ana ağlar ve eşik için 2.048 bayt, doğrulama girdileri çıkarılmış kontrol için 1.424 bayt, ek iki eşik için 16 bayt olmak üzere ağırlık paketi 3.488 bayttır. Önceki okuyucunun sabit ağırlıkları, 1.280 baytlık galeri ve geçici işlem alanı ayrıca gerekir. Bir sorguda 80 aday, 121 oran ve 16 bandın toplam 154.880 adres karşılaştırması değerlendiriliyor.

Çalıştırmak için [ana kılavuzdaki](../README.md) `tekrarla.py` komutunu kullanın. Gerekli ölçümleri ve modelleri bu betik üretir.

Yükleyici, test(g, q, i, reverse, blob) ile aynı modeli verilen arşiv ve sorgularda çalıştırır. g dar alt bantlı 160 × 16 dizisi, q üç koşulun 160 × 3 × 16 × 256 ham spektrum ölçüsüdür. İki dizi de uint8 olmalı. Sıra ve rol, eski ayrım işleviyle hesaplanır. İlk aday, doğru adresi kabul, eski ret, eski yanlış adres ve yanlış yeni kabul JSON içinde ayrı sayılır. Veri kaynakları [önceki kayıt notlarında](../onceki/veri/VERI.md) belirtilmiştir.
