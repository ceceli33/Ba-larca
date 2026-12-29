# T04–05 · Tek olayda yeniden dinleme kararı

**Ağ artık her sorgu geldiğinde tek başına karar verebiliyor.** Bir ek ölçüme 0,05 doğru karar karşılığı maliyet verdiğimizde 480 olayda dört ek ölçüm istedi. Tek yanlış yeni kabulü düzeltti. Net kazancı 0,80 puan oldu. Arşiv rolleri ters çevrildiğinde üç ölçüme rağmen fazladan doğru çıkmadı. Net sonuç −0,15 puandı. Fark birkaç olaya bağlı.

[Plan](PLAN.md) · [Kod](deney.py) · [Sayımlar](sonuc.json) · [Önceki öğrenci](../onceki/dinle.py) · [Kaynak](../onceki/kaynak/veri/VERI.md)

## T04 • İsteğe bağlı ek ölçüm

Öğrencinin ilk adayını hatırlama, kaydı yeni sayma ve ek ölçümle doğru karar verme puanları var. Üçüncü puandan ilk ikinin büyüğünü çıkardık. Fark varsayılan maliyeti aştığı anda bir defa daha dinledik. Bu işlemde yalnız o olayın ölçüleri ve arşiv var. Sonraki olayları görmüyor. Her ek gözlemde aynı dalgadaki aynı tür parazitin ikinci çekilişini açtık. İki enerji ölçümünü doğrusal alanda ortalayıp kayıtlı hücre eşiğiyle son karar verdik.

BAG-0007'nin 3.216 baytlık öğrenci ve 920 baytlık eylem dosyası özetleri denetlendi. Ağırlıklar sabit. Her ses izi 16 bayt, arşiv 80 ses. İlk ve ters düzende aynı kişi ve rakamların farklı dörder söyleyişi arşivde. Diğer dörder söyleyiş yeni. Her 160 kayıt üç farklı 0 dB parazitte geçti. 480 sorgu 160 özgün sese dayanıyor. Model sesin anlamını tahmin etmiyor.

| Ana arşiv | Ek ölçüm | Doğru eski | Yanlış eski adres | Yeniye yanlış | Doğru / 480 | Düzelen / bozulan | Net puan |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hiç isteme | 0 | 235 | 1 | 4 | 471 | 0 / 0 | 0 |
| Fayda maliyetten yüksek | 4 | 235 | 2 | 3 | 472 | 1 / 0 | +0,80 |
| Geçmişten ayarlı fayda | 0 | 235 | 1 | 4 | 471 | 0 / 0 | 0 |
| Geçmişten ayarlı kuşku | 19 | 237 | 2 | 6 | 471 | 3 / 3 | −0,95 |

Dört ek gözlemin tamamı beyaz gürültüdeydi. Bir eski kayıtta ret yerini yanlış adrese bıraktı. İkisi de hatalı sayıldığı için bu değişim net kazanca yansımadı. Kalıcı yazma gibi yanlış adresin daha pahalı olduğu bir görevde bu maliyet hesabı yeterli olmayabilir.

Net puan, ek ölçümle düzelenlerden bozulanlar ve toplam ölçüm maliyeti çıkarılarak bulundu. 0,05 değeri yirmi ölçümü bir doğruya eşit tutan varsayımdır. Cihaz tüketimi ölçülmedi. Ana karar, iki geçmiş eşiği ve kuşku kararı hem sabit hem ters olay sırasında tekrarlandı. Seçilen olay kimlikleri ve kararlar değişmedi. Bu denetim arşiv rollerini değiştirmekten ayrıdır.

**Geçmiş ayarı.** Güven eşiği için daha önce kullanılmış 31–38 grubundaki iki arşiv yönünde 960 karar için ikinci gözlemin sonucuna bakılabildi. 0,005 aralıklı sınırlar arasında net puanı en yüksek yapan değer seçildi. Eşitlikte daha az istek, sonra daha sıkı sınır kullanıldı. Geçmişte fayda sınırı 0,29 tek ölçümle +0,95 puan kazandı. Kuşku ölçüsü birden ilk iki eylem puanının mutlak farkının çıkarılmasıydı. 0,415 sınırı geçmişte 41 ölçümle +4,95 getirdi. Bu kazançlar 39–46 grubuna taşınmadı. Bu son grup BAG-0007'de de kullanılmıştı.

| Ters arşiv | Ek ölçüm | Doğru eski | Yeniye yanlış | Doğru / 480 | Düzelen / bozulan | Net puan |
|---|---:|---:|---:|---:|---:|---:|
| Hiç isteme | 0 | 232 | 5 | 467 | 0 / 0 | 0 |
| Fayda maliyetten yüksek | 3 | 232 | 5 | 467 | 0 / 0 | −0,15 |
| Geçmişten ayarlı fayda | 0 | 232 | 5 | 467 | 0 / 0 | 0 |
| Geçmişten ayarlı kuşku | 23 | 236 | 10 | 466 | 4 / 5 | −2,15 |

### Eşit harcamayla karşılaştırma

Aynı sayıda ölçüm için 32 farklı sıradaki paralel kura akışı kullanıldı. Ana yöntem istediği anda kura akışı da kendi o anki olayına ek hak verdi. Kuranın ortalama net katkısı dört ek ölçümde −0,17 ve ters arşivde üç ölçümde −0,24 oldu.

Ayrı bir kontrolde her on olayda bir hak tanındı. Geçmişte en yüksek onda birin sınırını aşan ilk olay hakkı kullandı. Henüz harcanmamışsa onuncu olayda kullanıldı. Kura konumu dönem başında çekildi. Bu tek sıralı karşılaştırmada her yöntem 48 ölçüm yaptı.

| 48 ölçümlü kontrol | Ana doğru | Ana net | Ters doğru | Ters net |
|---|---:|---:|---:|---:|
| Fayda | 473 | −0,40 | 468 | −1,40 |
| Kuşku | 472 | −1,40 | 467 | −2,40 |
| Kura | 469 | −4,40 | 467 | −2,40 |

### Maliyet duyarlılığı

| Ölçüm bedeli | Ana istek | Ana doğru | Ana net | Ters istek | Ters doğru | Ters net |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 252 | 473 | +2,00 | 241 | 469 | +2,00 |
| 0,01 | 16 | 474 | +2,84 | 17 | 469 | +1,83 |
| 0,025 | 8 | 472 | +0,80 | 9 | 468 | +0,775 |
| 0,05 | 4 | 472 | +0,80 | 3 | 467 | −0,15 |
| 0,10 | 0 | 471 | 0 | 1 | 467 | −0,10 |
| 0,20 | 0 | 471 | 0 | 0 | 467 | 0 |

Her satırın ölçüm bedeli farklı olduğu için net değerler tek bir fiyat altında yarışmıyor. 0,01'deki 16 ve 17 istek, kota koymadan ortaya çıktı.

## T05 • Ek kaynak ne zaman değerli?

| Fayda kararı, ücret 0,05 | Ana istek | Ana net | Ters istek | Ters net |
|---|---:|---:|---:|---:|
| Bağımsız parazit | 4 | +0,80 | 3 | −0,15 |
| Kopya, son karar kuralına geç | 4 | −1,20 | 3 | −1,15 |
| Kopyayı anlayınca ilk kararı tut | 4 | −0,20 | 3 | −0,15 |
| İki ölçümde de +2 dB | 8 | +0,60 | 6 | −0,30 |
| Yaklaşık yarı erişim | 3 | +0,85 | 2 | −0,10 |
| Kaynak kullanılamıyor | 0 | 0 | 0 | 0 |

Aynı ölçü kopyalanırken son kural değişince iki yönde de birer doğru karar yitirildi. Tam kopyayı tanıyıp ilk kararı korumak bu kaybı önledi. Okuma ücreti kaldı. Erişim durumu o an biliniyorsa erişilemeyen kaynağa istek gitmedi. Yarı erişim tek bir sabit rastgele çekiliştir.

+2 dB her iki enerji tablosuna aynı yönde eklendi. Parazit çekilişleri bağımsız kaldı. Ağ iki arşivde de yalnız 50/240 eski kaydı doğru kabul etti. Ek ölçüm bu sayıyı değiştirmedi. Kuşku kuralı bu ayrı koşulda 41 ve 53 başvuruyla 63 ve 77 doğru eskiye çıktı. İlk ölçümden güvenilir bir karar çıkarmak zorlaştığında ölçüm seçiminin de dengesi değişti.

**İlk sonuçlardan sonra eklenen kontrol.** Aynı olayda iki parazit çekilişinden ikincisini önce sunduk. Tek okumada iki arşivde de 470 doğru çıktı. 0,01 bedelde ana arşivde 18 istek ve +0,82 puan, ters arşivde 20 istek ve −1,20 puan ölçtük. 0,05'te sırasıyla dört ve altı istek, +0,80 ve −1,30 puan çıktı. Hangi ölçümün önce geldiği küçük kazancı tersine çevirebildi.

## Yeniden çalıştırma

Çalıştırmak için [ana kılavuzdaki](../README.md) `tekrarla.py` komutunu kullanın. Gerekli ölçümleri ve modelleri bu betik üretir.

Simülatör enerji tablosunu belleğe alır. Öğrenciye yalnız ilk ölçü ve arşiv verilir. Aranan ikinci ölçüm seçildikten sonra tekil istekle açılır. Her kolun eriştiği olaylar ve karşılık verdiği olaylar karşılaştırılır. Etiketler akış yürütücüsüne verilmez. Sonuç dosyasında main ve reverse altındaki regular olağan deneyi, sensitivity binde bir puanla fiyatları, posthoc_swap ek denetimi gösterir. İki son koşu bayt düzeyinde eşleşti.
