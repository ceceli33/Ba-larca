# T07–08 · Yanılan iki ölçeri başka bir sonuçla denetlemek

**Yeni grupta yanlış kalıcı kayıtlar 877'den 41'e indi.** Aynı 1.024 başlangıcın yararlı olayla eşlenmiş sürümünde 874 doğru kayıt yerine 863 doğru kayıt kaldı. İlk iki ölçerin yanılgısı gecikmeli kaynağı da tamamen etkileyince 866 hata oluştu. Kazancı sağlayan bilgi, eylemin başka yoldan ölçülebilen etkisiydi.

[Plan](PLAN.md) · [Deney](deney.py) · [Sayımlar](sonuc.json) · [BAG-0009 kodu](../onceki/bellek/deney.py)

## T07 · Aynı eylemin sonradan görülen etkisi

64 bitlik eski kayıt A saklanıyor. İki biti farklı B bir kez görülüyor. İlk alarm, üç ek duyarga ölçümü, geçici aday ve dönüş okuyucusu önceki sürümden. Adayın bulunması ile yararlı olup olmadığı ayrı sorular. Bu yapay görev ses eşleştiriciden bağımsız.

İlk karar için sekiz deneme var. Her denemede rastgele bir ihtiyaç yönü ve bir eylem yönü seçiliyor. Yararlı dünyada ortalama ilerleme, yönler uyuşursa +1, uyuşmazsa −1. Yararsız dünyada ilerlemenin işareti eylemden bağımsız. Ortak kusur halinde ilk iki sonuç ölçeri yararsız dünyada da eylem başarılıymış gibi yanıt veriyor. İlk kararı olumlu olan aday için **aynı eylemlerin** etkisini başka bir büyüklük üzerinden sonradan gözleyebildiğimizi varsaydık. Eylemleri tekrarlamadık.

- **Gecikmeli kaynak.** Üç kaynağın da gördüğü fiziksel dalgalanma normal dağılımlı, standart sapması 0,42. İlk ölçerlerin kendi rastgele hataları 0,80 ve gecikmeli kaynağınki 0,55. Ana koşulda ilk ikisini etkileyen sistematik kusur gecikmeli kaynağa ulaşmıyor. Bu nedenle ölçümlerin tümü istatistiksel olarak bağımsız sayılmıyor.
- **Öğrenme.** Geçmişteki 12.288 örneğin her birinde, sonradan yapılan 32 ayrı uygun yönlü eylemin gerçek ortalama ilerlemesinin 0,5'i geçmesi eğitim hedefi oldu. Ağ, ilk iki ölçerin ortalaması ile gecikmeli ölçümün ihtiyaç ve eylem işaretleriyle çarpılmış dizilerini görüyor. İki dizi ortalaması, gecikmeli sonuçların ve iki dizi farkının standart sapmaları da girdide. Yirmi giriş, sekiz tanh birimi ve bir lojistik çıkış. Dört ve sekiz deneme için ayrı ağlar var. Dörtlüde giriş genişliğini korumak için dört değer iki kez sıralandı.
- **Karar.** İlk olumlu karardan dört adım sonra gelen sonuç açılıyor. Eğitim dışında 2.048'er ayar örneğinde, sıradan dalgalanma ve iki ölçerin birlikte yanıldığı koşulların her birinde tüm akışların en fazla %5'inde yanlış kalıcı yazmaya izin veren en gevşek eşiği seçtik. Eşikler sınamada sabit. Doğru kayıt için 64 bit tam olacak, B devam ederken yazılacak ve geri alınmayacak. Gecikmeli kaynak, doğru adresi, gerçek olay türünü, bitiş anını veya ilerideki testlerin başarısını bildirmiyor.

### Eşlenmiş sonuçlar

Her satırda yararlı ve yanıltıcı dünya ayrı ayrı 1.024 akıştan oluşuyor. İki dünya aynı başlangıcı ve rastgele çekilişleri paylaşıyor. Her hücrede ilk sayı BAG-0009, ikinci sayı dört adım bekleyen yeni ağ.

| Grup | Yararlı olayda doğru kayıt | İki ölçer yanıldığında yanlış yazma | Sıradan dalgalanmada yanlış yazma |
|---|---:|---:|---:|
| Önceki grup, yeniden çalıştırma | 873 → 859 | 876 → 50 | 37 → 19 |
| Yeni ana grup | 874 → 863 | 877 → 41 | 33 → 14 |
| Ayrı yeni grup | 881 → 872 | 882 → 51 | 29 → 16 |
| Ana başlangıçlar, %12 bit hatası | 785 → 770 | 844 → 40 | 32 → 14 |
| Ana başlangıçlar, 48 adımlık B | 874 → 863 | 877 → 41 | 33 → 14 |

Ana durumda B 32 adım ve bit hatası %5. Tohumlar sırasıyla 90621–90628, 100621–100628 ve 100721–100728. Eski grubun ilk kararları ve ölçüleri kayıtlı JSON ile aynı çıktı. Ana grupta yeni ağ 866 kayıt açtı. Yararlı dünyada üçünün içeriği yanlıştı. Doğru yazma ortalama 20,99'uncu adımdan 24,99'uncu adıma kaydı. Tam ve zamanında yazma, B'nin son adımında doğru davranış ve dönüşten sekiz adım sonra A'yı okuma birlikte 858 kez gerçekleşti.

| Ana grupta dört adım sonra uygulanan yöntem | Doğru kayıt | Ortak kusurda yanlış | Sıradan dalgada yanlış |
|---|---:|---:|---:|
| Gecikmeli sonuçların yönlendirilmiş ortalaması | 813 | 66 | 15 |
| Öğrenilmiş doğrulama | 863 | 41 | 14 |
| Ortam dağılımını bilen olabilirlik oranı | 867 | 42 | 24 |
| Eğitim hedefleri karıştırılmış ağ | 6 | 54 | 2 |
| Önce dört veya sekiz eylem seçen ağ, sonra öğrenilmiş doğrulama | 805 | 38 | 12 |

Olabilirlik hesabı ilk iki ölçerle ortak fiziksel dalgalanmayı kestiriyor, ardından gecikmeli sonucun eylemle ilişkili olması ile rastgele işaret alması olasılıklarını karşılaştırıyor. Hesapta simülatörün gürültü parametreleri var. Öğrenilmiş yöntemin tüm ölçütlerde üstünlüğü gözlenmedi.

Üç ana dünyaya eşit ağırlık verilince sabit sekizli 24.528 eylem ve 14.296 gecikmeli değer okudu. İlk kararı dört veya sekiz eylemle veren kol 19.900 eylem ve 12.476 gecikmeli değer okudu. Ana yararlı grupta seçici kol 58 daha az doğru kayıt verdi.

### Gecikmeli kaynak da yanılırsa

İlk iki ölçerde ortak kusur varken gecikmeli kaynağın her eylemde bu kusura %50 olasılıkla katılması 298 yanlış yazmaya yol açtı. İlk sonuç ölçerini aynen kopyalayınca 804 hata görüldü. Kusur her denemede yeni kaynağa da ulaştığında 866 yanlış yazma vardı. Bu son durumda yararlı ve yararsız dünyanın bütün gözlemleri, ilk kararları ve onayları birebir eşleşti. Eş gözlemden bu iki nedeni ayıracak bir veri kalmadı.

## T08 · Beklemek ve geri almak

İlk olumlu kararın verildiği andan başlayarak, B sürerken okuyucunun adayı kullanabileceği her adımı saydık. Adayın içeriği tam ve etkisi yararlıysa bir kullanım fırsatı, yanıltıcı dünyada boşa giden bir adım. Buradaki maliyet birimi, kararın uygulanabileceği bir zaman adımıdır.

| Ana grup, dört adım gecikme | Yanıltıcı dünyada ilk yazma | Geri alma | Son hata | Boşa giden adım | Yararlı dünyada yararlı adım |
|---|---:|---:|---:|---:|---:|
| Denetimsiz yaz | 877 | 0 | 877 | 10.465 | 10.440 |
| Önce yaz, gerekirse geri al | 877 | 836 | 41 | 3.806 | 10.350 |
| Geçici kullan, onaylanınca yaz | 41 | 0 | 41 | 3.806 | 10.350 |
| Kullanmayı da onaya bırak | 41 | 0 | 41 | 320 | 6.874 |

İlk yazma ve geri almayı birer kayıt yuvası işlemi sayarsak yanıltıcı dünyada 1.713 işlem yerine 41 işlem yeterli oldu. Geri alma geçmişteki kullanımı silemedi. Geçici erişimi de kilitlemek 3.486 boşa giden adımı önledi ancak 3.476 yararlı fırsatı kaldırdı. Yararlı dünyada hemen yazıp geri alma kolu 11 doğru izi de sildi.

**Geç ve eksik yanıt.** İlk karardan sonra 12 adım içinde cevap gelmiyorsa aday kapanıyor. 16 adımda gelen yanıt da hiç gelmeyen de bu kuralla 877 olumlu önerinin tamamını düşürdü. Süreyi 20'ye uzatınca 863 doğru içerik kayda geçti ancak hepsi olay bittikten sonra geldi. Önceden yazılmış 863 tam kaydın 16 adım sonra geri alınmaması da zamanında doğrulama anlamına gelmez. Yanıtın %50 olasılıkla dört adımda, %25 olasılıkla 16 adımda geldiği, %25 olasılıkla hiç gelmediği karışık koşulda 445 yanıt yetişti. 436 doğru kayıt ve diğer dünyada 21 yanlış kayıt oluştu.

### Sonradan eklenen denetim · Her sonucu okumak gerekir mi?

100821–100828 tohumlarıyla ayrı bir grupta ilk sekiz eylem ve ilk öneri sabit kaldı. Buradaki seçim yalnız gecikmeli değer sayısını değiştiriyor. İlk dört değerden sonra belirsiz kalan örneklerde dört adım daha bekleyip kalan dört değeri istedik. Aşağıdaki okuma sayısı iki dünya toplamı. Doğru ve yanlış kayıtlar farklı dünyalarda 1.024'er akış üzerinden.

| Dönen değer sayısı | Toplam okuma | Zamanında doğru | Ortak kusurda yanlış | Doğru yazma adımı |
|---|---:|---:|---:|---:|
| Her zaman dört | 7.208 | 586 | 47 | 24,98 |
| Her zaman sekiz | 14.416 | 885 | 51 | 24,99 |
| Önce dört, gerekirse sekiz | 10.876 | 869 | 43 | 28,26 |

Seçim %24,6 daha az değer okudu. Yararlı dünyada doğru kayıtlardan biri olay sonrasına kaldı. İkinci paket istendiği halde hiç gelmezse 158 zamanında doğru kayıt kalıyor. Aynı sekiz sonucun ait olduğu eylemleri bir basamak döndürerek yanlış eşleştirmek 885 doğru kaydı 31'e düşürdü. Bu, sonuç ile eylem arasındaki bağa duyarlılığı gösteriyor.

## Tekrar ve denetim

A ve aday iki sekiz baytlık yuvaya paketlendi. Geri alma 64 bit A'yı koruyor. Her yeni doğrulama ağı 177 parametre ve 40 ölçek sayısıyla float32 karşılığı 868 bayt. Önceki modelin maliyeti, geçici kayıt, ölçüm geçmişi, bekleme sayaçları ve eylem kimlikleri ayrıca yer tutuyor. Kod işlem sürelerini enerji tüketimine dönüştürmüyor.

İki tam çalıştırmanın JSON çıktısı bayt düzeyinde eşleşti. Yalnız erişilebilir geri bildirimler bırakıldığında hesaplanan kararlar, sinyal ve sonuçları adım adım açan kontrolde 2.304 akış sürümünde doğrulandı. Aktif ve geri alınan kayıtların içerikleri karşılaştırıldı. Bu kontrolde aynı temel diziler farklı koşullarda yeniden kullanıldı. Bu dizinden `python3 -B deney.py --output yeni.json` çalıştırılabilir. JSON içinde `grup/ana/ortak/ag8/ag_dort_12_acik` ana yanıltıcı koşul, `yarar` yararlı koşul, `ek` sonradan eklenen denetimdir.
