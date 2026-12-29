# T05–06 · İkinci ölçüme ne zaman güvenilebilir?

**Geçmiş 5. grupta denetim, bağımsız ikinci ölçümle kazanılan altı doğruyu korudu.** Parazitin çoğu ortak olduğunda veya ikinci kez farklı bir kayıt geldiğinde eski yöntem birer doğru kararı bozdu. Denetim bu iki durumda da ilk kararları korudu. Yanlış söyleyişlerden biri denetimden geçti. Sonraki eşleştirici onu kabul etmedi.

Bu sayıların tümü daha önce görülmüş 160 kayda ait. Yeni gruplar üst deneyde ayrıca değerlendiriliyor. Her koşulda aynı 80 eski ve 80 yeni sorgunun uç, orta ve beyaz parazitteki karşılıkları kullanıldı. 480 karar bağımsız insan veya ses sayısı değildir.

## T05 · İki ölçüm arasındaki ilişki

Arşivdeki 80 iz, iz başına 16 bayt ve ilk gözlemle yeniden dinleme seçimi BAG-0009 ile aynı. Sadece ilk kararda reddedilmiş ve ek gözlem için seçilmiş sorguların ikinci spektrumuna bakılıyor. Dört sınama, aynı ilk kararları ve aynı istekleri paylaşıyor.

- **Bağımsız.** Aynı sayısal dalga yeni bir parazit çekimi ve yeni bir pencere başlangıcıyla ölçülüyor. Sözcüğü bir kez daha söyleme gerektirmiyor.
- **Ortak parazit.** İkinci ölçümde aynı dalga ve aynı pencere konumuna, ilk parazitin 0,9 katı ile bağımsız parazitin yaklaşık 0,436 katı karıştırılıp tekrar ölçekleniyor. 5. gruptaki üç gürültüde ortalama benzerlikler 0,9004, 0,8997 ve 0,9001. 0,9 genlik katsayısıdır, ortak enerji payı yaklaşık %81'dir.
- **Kopya.** İlk spektrum değişmeden veriliyor. Birebir kopyayı engelleme kuralı önceki sistemde de vardı.
- **Farklı söyleyiş.** Aynı kişinin aynı rakamı diğer yedi söyleyişinden biri seçiliyor. Arşive kayıtlı olup olmadığına bakılmıyor.

Ağ iki adet 4.096 bileşenli spektrumu karşılaştırıyor. Yarım dB birimindeki kayıp ölçüleri dB'ye çevriliyor. 16 eşit bölgede altı değer çıkarılıyor. Bunlar iki profilin korelasyonu, komşu farklarının korelasyonu, en güçlü sekiz yerin örtüşmesi, yerel düzey farkı çıkarıldıktan sonraki ortalama mutlak ayrılma, aynı ayrılmanın güçlü yerlerdeki değeri ve komşu farklarının yön uzlaşması. Eşit kuvvetteki tepe adayları aynı anda seçilebildiği için sekizden fazla yer olabilir. Her ölçünün beş yüzdeliği ile tüm spektrumun korelasyonu ve iki spektrumun dB farklarının standart sapması toplam 32 girdi yapıyor. Bu 16 eşit bölge yalnız iki gözlemi karşılaştırmakta kullanılıyor. Arşiv ve adres arama eski dar bant düzeninde kaldı.

Grup 1'de 480 × 4 örnekle 12 tanh birimi ve dört çıkışlı ağ eğitildi. Öğretim hedefi, simülatörün hangi eşleştirmeyi ürettiği. Ağ sayısal örtüşme katsayısını ölçmüyor. Gözlem çiftinin bağımsız bir tekrara ne kadar benzediğini tahmin ediyor. Eğitimde 30 geçiş, 64 satırlı gruplar ve 0,004 adımlı Adam kullanıldı. Grup 2'deki dört kaynakta eşik bir kez seçildi. Bağımsız gözlemi reddetme oranı ile üç istenmeyen gözlemi geçirme oranı ortalamasının dört katını topladık ve bu toplamı en aza indirdik. Eşik 0,744556. Her kaynakta 480 eşten sırasıyla 474, 0, 0 ve 3 geçti. Bu ayarda arşiv adresleri ve sonuç doğruluğu kullanılmadı.

## T06 · Son karar

Grup 5 ana arşivinde 480 ilk kararın 443'ü doğruydu. 207 doğru eski, 4 yanlış yeni, 2 yanlış adres ve 31 eski ret vardı. Aynı 60 ikinci gözlem isteği her koşulda korunuyor. **Geçen** sütunu yeni denetimin geçerli bulduğu isteklerdir. Bunların her biri için eski eşleştiricinin kabul şartı da gerekir.

| Ek gözlem | Geçen / 60 | Eski yöntem doğru / 480 | Denetimli doğru / 480 | Denetimli doğru eski | Yanlış yeni | Değişen karar |
|---|---:|---:|---:|---:|---:|---:|
| Bağımsız | 60 | 449 | 449 | 213 | 4 | 6 |
| Ortak parazit | 0 | 442 | 443 | 207 | 4 | 0 |
| Kopya | 0 | 443 | 443 | 207 | 4 | 0 |
| Farklı söyleyiş | 1 | 442 | 443 | 207 | 4 | 0 |

Basit kontrol yalnız dB farklarının standart sapmasına baktı. Eğitilen kabul aralığı yaklaşık 4,585–7,659 dB idi. Bağımsız 60 isteğin 34'ü geçti ve üç hata düzeldi. Karışık hedeflerle eğitilen ağda üç istek geçti, hiç düzelme olmadı. Bunlar ölçüm sayısını azaltmıyor. Denetim seçilmiş ikinci ölçüm geldikten sonra çalışıyor.

### Ters arşiv ve bedeli

İlk doğruluk 436/480. Aynı 48 ek gözlem isteğinden 48 bağımsız, sıfır ortak, sıfır kopya ve iki farklı söyleyiş geçti. Denetimli toplamlar sırasıyla 440, 436, 436 ve 436.

Ortak parazitte eski yöntem iki doğru kayıt kazandı ve bir yeni sorguyu eski sandı. Denetim bunların üçünü de durdurdu. Toplam doğru 437'den 436'ya indi. Farklı söyleyişte ise eski sistem yanlış adrese bir kayıt bağladı. Bu değişim bir yanlışın başka bir yanlışa dönüşmesiydi. Toplam doğru sayısı bunu tek başına göstermiyor. Bu yüzden çıktıda değişen karar, düzelme ve bozulma ayrı sayılıyor.

İlk kararı koruma, ortak parazitli her tekrarın yararsız olduğu anlamına gelmiyor. Ortak ölçümün bağımsız kanıt gibi sayılmaması için seçilen bu kural yararlı değişiklikleri de engelleyebilir. Ayrıca ortak parazit ve bağımsız tekrar üretimlerinde pencere konumu aynı biçimde seçilmedi. Görülen ayrımın hangi bölümünün bundan kaynaklandığı bu deneyle ayrılmadı.

## Bellek ve yeniden çalıştırma

Yeni ağın 512 float32 değeri ve bir float64 eşiği 2.056 bayt. Karışık hedef denetimi ve basit kural eşikleriyle ağırlık dosyası toplam 4.128 bayt. Önceki okuyucu ve seçici tekrar ağları ayrıca yüklenir. Geçici spektrum ve çalışma belleği iz başına 16 bayta dahil değildir.

Çalıştırmak için [ana kılavuzdaki](../README.md) `tekrarla.py` komutunu kullanın. Gerekli ölçümleri ve modelleri bu betik üretir. İkinci çalıştırmada iki çıktı bayt düzeyinde aynıydı. Grup 5'te bağımsız tekrarın ana ve ters sayımları önceki dosyayla eşleşti. Eğitim ve değerlendirmede eşleştirme türünün adı yalnız hedef üretimi ve sonuç tablosu için kullanılır. Çalışma anında geçerlilik işlevi yalnız iki sayı dizisini ve dondurulmuş ağırlıkları alır.

[Plan](PLAN.md) · [Kod](deney.py) · [Modeli üret](../tekrarla.py) · [Sayımlar](sonuc.json) · [Ölçüm üretimi](../veri/kaynak.py)
