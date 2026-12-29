# T08–09 · Tek karşılaşmada hangi olay kalıcılaşmalı?

**İhtiyaçla uyumlu bir eylemin sonuçlarını izleyen ağ, 1.024 değerli olayın 873'ünü doğru zamanda ve doğru içerikle kaydetti.** Geçen turdaki tekrar şartı aynı akışlarda iki doğru kayıtta kaldı. Ağ, eylemin gerçek yarar sağlamadığı 1.024 olayın 37'sini de yazdı. Bir sonuç ölçeri bozulunca hata 52'ye çıktı. İki ölçer birlikte yanıltıldığında 876 yanlış kayıt oluştu.

[Plan](PLAN.md) · [Kod](deney.py) · [Sayımlar](sonuc.json) · [BAG-0008 bellek kolu](../onceki/bellek/RAPOR.md)

## T08 · Deneyde değer nasıl tanımlandı?

Her seferinde yalnız bir B olayı yaşanıyor. Görünüşü ve süresi aynı olan iki B'nin birinde eylemler ihtiyacı gideriyor, diğerinde sonuç kendiliğinden dalgalanıyor. Bu ilişkiyi deney ortamına biz koyduk. Ağ, bu ilişki hakkındaki gürültülü kanıtları kullanarak geçmişteki hangi örneklerin sonradan yarar sağladığını öğreniyor. Eylem seçimi rastgele. Gerçek bir ihtiyaç, duygu veya ses kaydı kullanılmadı.

- **Adayı bulma.** 160 adımın ilk 16–31 adımında bilinen 64 bitlik A var. İki bit değişerek B oluyor. Bit okuma hatası %5 veya %12. Önceki alarm ağı, sekiz adımlık çoğunluk ve alarmdan 6, 7, 8 adım sonra alınan üç ek duyarga ölçümü adayı hazırlıyor. İki kayıt toplam 16 bayta çevrilip geri açılıyor. A her zaman korunuyor. Yeni kolda BAG-0008'in hızlı okuyucusu ve yavaş geri çekmesi var. Dört gözlemlik okuyucu üst üste üç kez A derse henüz yazılmamış aday kapanıyor.
- **İhtiyaç ve sonuç.** Aday açıldıktan sonraki her denemede ihtiyaç ve eylem yönleri bağımsız olarak −1 veya +1 seçiliyor. Değerli olayda ortalama ilerleme, yönler uyuşursa +1, uyuşmazsa −1. Olağan yanıltmada bu işaret eylemden bağımsız kura. Sonuca 0,42 standart sapmalı ortak normal gürültü, iki sonuç ölçerine ayrıca 0,80 standart sapmalı bağımsız normal hata eklendi. İlk ölçer kusurunda yalnız bu ölçer uyuma göre etkileniyor. Ölçerler, A ve B'yi okuyan ilk iki duyargadan ayrı.
- **Öğrenme.** Her sonucu ihtiyaç ve eylem yönleriyle çarpıp iki ölçerin ayrı dizilerini, ortalama ve standart sapmalarını verdik. 20 giriş, sekiz tanh birimi, bir lojistik çıkış var. Dört ve sekiz deneme için ayrı ağlar eğitildi. Dört denemelik girişte aynı sayılar iki kez diziliyor. Geçmiş 12.288 eğitim olayının her birinde ihtiyaca uygun seçilmiş 32 sonraki eylemin gerçek ortalama ilerlemesi 0,5'i geçerse eğitim hedefi olumlu. 4.137 örnek bu sınırı geçti. Sınamadaki karar bu takip denemelerini, olay sınıfını, kalan süreyi, bozuk ölçerin kimliğini veya doğru şablonu görmüyor.
- **Eşik.** Eğitimden ayrı ayar grubunda her koşulda 2.048 örnek var. Sıradan dalgalanma ve tek ölçer kusurunun her birinde en çok %5 yanlış yazmaya izin veren en gevşek eşik alındı. Seçici kol ilk dört ölçümde güçlü kanıtla yazıyor, düşük puanda duruyor, aradakilere dört ek eylem ayırıyor. İlk aşamada %1 ve ikinci aşamada %4 yanlış yazma payı verildi. Alt sınır yararlı ayar örneklerinin üçüncü yüzdeliği. Yazma anında aday hâlâ açık olmalı.
- **Değerlendirme.** Her koşulda sekiz tohumdan 128'er akış var. Aynı başlangıç, gürültü ve eylem çekilişleri farklı senaryolarda tekrar kullanılıyor. Değerli olayda B sürerken 64 bitin tümü doğru yazılmalı. Zamanı veya içeriği yanlış yazma ayrıca sayılıyor. Yararsız B'deki her kalıcı yazma hata. Yanıltıcı olayların da geçici olarak görünmesi mümkün.

## Ana sınama

32 adımlık tek B ve %5 bit hatası. Her koşulda 1.024 dizi var. Son iki sütun ayrı olumsuz koşullar. Yıldızlı yöntem ilk sayımlar sonrasında eklendi.

| Yöntem | Doğru kayıt | İçerik veya zaman hatası | Dalgalanmada yazma | İlk ölçer bozukken yazma |
|---|---:|---:|---:|---:|
| Aday açılınca yaz | 1.021 | 3 | 1.024 | 1.024 |
| BAG-0007, +24 | 1.020 | 3 | 1.023 | 1.023 |
| BAG-0008, tekrar ara | 2 | 0 | 2 | 2 |
| Eğitim hedefleri karışık | 4 | 0 | 19 | 54 |
| İhtiyaç ve eylem yönleri gizli | 56 | 0 | 44 | 10 |
| Tek sonuç ölçeri | 57 | 0 | 0 | 57 |
| İki yönlendirilmiş ortalamanın küçüğü | 628 | 3 | 14 | 43 |
| Dört eylemli ağ | 472 | 2 | 30 | 33 |
| Sekiz eylemli ağ | 873 | 3 | 37 | 52 |
| Dört veya sekiz eylemli ağ | 824 | 3 | 31 | 38 |
| Olabilirlik oranı* | 891 | 3 | 32 | 52 |

Sekiz eylemli ağ B16'da 1.016 doğru verdi. O anda çoğu aday hâlâ geçici. Zamanında kalıcı kayıt, B'nin son anını ve dönüşte A'nın sekizinci anını doğru okuma birlikte aranırsa 868 dizi kaldı. Doğru yazma ortalama 20,98'inci adımda gerçekleşti. İlk ölçer kusurunda 52/1.024, yani %5,08 yanlış yazma var. Ayardaki %5 sınırı aşılmış oldu.

**Maliyet.** Üç ana senaryoya eşit ağırlıkta, her yöntemde 3.072 akış, her akışta 160 temel ve üç ek duyarga ölçümü var. Önceki yazma yöntemlerinde ek eylem yok. Sekiz eylemli ağ 24.576 eylem, seçici ağ 18.000 eylem kullandı. Her eylemde iki sonuç okundu. Seçici yöntem %26,8 daha az eylem kullandı. Bunun karşılığında doğru kayıt sayısı 49, yanlış yazma sayısı 20 azaldı. Bir doğruya +1 ve bir yanlış yazmaya −1 verilirse eylem giderinden önce puanlar 781 ve 752. Eylem başına 29/6.576, yaklaşık 0,0044 doğru karşılığı giderde başa başlar. Bu değerler örnek maliyet hesabı. Sabit ağ 177 parametre ve 40 ölçekleme sayısıyla float32 karşılığı 868 bayt. Seçici kol iki ağ kullanıyor. Alarm, okuyucu, geçici çalışma belleği ve eşikler ayrıca yer tutuyor.

**Süre ve şiddet.** 28, 30, 32 ve 48 adım süren eşlenmiş olaylarda sekizli ağın 873 doğru, 37 ve 52 yanlış sayıları değişmedi. Yazma çoğunlukla olayların ayrıştığı andan önce bitiyor. +24 kuralının dalgalanmadaki yazmaları sırasıyla 855, 1.020, 1.023 ve 1.023. Bit hatası %12 olunca sekizli ağın 32 adımda doğru kaydı 781'e, etkinin büyüklüğü 1'den 0,55'e düştüğünde %5 bit hatasıyla 490'a indi.

## T09 · Ortak hata ve ek denetimler

**Kopya.** Kusurlu ilk ölçerin çıktısını ikinci ölçere aynen verince sekizli ağ 885 yanlış yazdı. İlk sonuçlardan sonra eklenen birebir eşitlik denetimi bunları sıfırladı. Kopyaya standart sapması 0,016 olan küçük ek gürültü karıştırılınca 888 yanlış yazma kaldı.

**Benzerlik bağımsızlığı gösterir mi?** Sonraki ek denetimde iki ölçer arasındaki farkın kareli ortalama kökü yararlı ayar örneklerinin ilk yüzdeliğinin (0,498) altındaysa yazmayı engelledik. Hem tam hem yakın kopyada yanlışlar sıfırlandı. Normal yararlı örneklerde doğru kayıt 873'ten 863'e indi. Ölçerlerin ikisi de sekiz kat hassaslaştırılınca, birbirinden bağımsız hatalarına rağmen 1.021 doğru kaydın tamamını engelledi. Bu koruma kalıcı kullanım için seçilmedi.

**Ortak hata.** Gerçek ilerleme rastgele olsa bile iki sonuç ölçerine birden aynı sistematik sapma eklenebiliyor. Ölçülen tüm sayılar ve yazma kararları yararlı dünya ile birebir aynı çıktı. Yararlı dünyada 876 yazmanın 873'ü doğruydu. Ortak kusurda 876'sı da yanlış. Bu iki dünyayı ayırmak için farklı kaynaktan kanıt gerekiyor.

**Ek karşılaştırma.** Üreticinin normal gürültü varyanslarını ve iki olumsuz senaryonun olasılık dağılımlarını bilen olabilirlik oranını ilk gözlemlerden sonra hesapladık. Gerçek sınıfı görmedi. Sekizli ağdan 18 fazla doğru kayıt verdi. Bu ayrıntılara gerçek ortamda erişilemeyebilir.

| Yeni tohumlar, %5 hata | Sekizli ağ | Seçici ağ | Olabilirlik |
|---|---:|---:|---:|
| 90721–90728 | 888 / 28 / 45 | 840 / 23 / 40 | 910 / 22 / 49 |
| 90821–90828 | 886 / 36 / 53 | 838 / 34 / 51 | 897 / 33 / 58 |

Sıralama doğru kayıt, dalgalanmada yanlış, birinci ölçer kusurunda yanlış. İlk 90621–90628 grubundan ayrılar. Aynı eğitim ve eşikler korundu. Daha sonraki gruplar aynı simülatörden geliyor.

## Doğrulama

Eş başlangıçlarda kararların zamanları, ortak kusurda tüm gözlemler ve kararlar karşılaştırıldı. Seçici kolun dört adımda durduğu olaylarda kalan denemeler erişime kapatılınca aynı kararlar çıktı. Önceki iki kolun geri okuma hesabı kendi okuyucularıyla yinelendi. Yazma sayıları değişmedi. Son iki tam tekrarın JSON dosyaları bayt düzeyinde eşleşti. `python3 -B deney.py --output yeni.json` komutunu bu dizinden çalıştırabilirsiniz. Python ve NumPy ile üst dizindeki `onceki` kaynakları gerekir. JSON'da `kosul` altında bit hatası, süre, ortam ve yöntem bulunur. `ag8`, `secici`, `olabilirlik`, `kopya_kontrol` ve `fark_kontrol` ayrı yöntemlerdir.
