# DK6-T05 ve T06 · Ne zaman yeni anı açılmalı?

29 Aralık 2026 · Kontrollü yapay deney · [Plan](PLAN.md) · [Kod](deney.py) · [Sayımlar](sonuc.json)

**Değişimi fark etmek ve onu kalıcı kayda geçirmek iki ayrı karar olmalı.** Ağ gerçek değişimi ortalama 4,99 ölçümde, basit kural 5,83 ölçümde buldu. O anda kaydedince hem yeni durumu hem de geri gelen eski durumu doğru okuyan dizi sayısı ağda 712, kuralda 933 oldu. Her iki yöntemde de sekiz ölçümlük yanıltıcı değişiklik 1.024 denemenin tamamında alarm üretti. Bu nedenle ilk uyarı tek başına yazma izni vermiyor.

## Ortam

Önceden bilinen A örneği 64 temiz ikili işaretten oluşuyor. Her ölçümde her işaret bağımsız olarak %5 olasılıkla tersine dönüyor. İlk 16–31 ölçümden sonra bir, iki veya dört işaretin gerçek değeri değişiyor. B dediğimiz bu durum 32 adım sürüyor ve A geri geliyor. Dizinin tümü 88 ölçüm. “Kalıcı” burada 32 adım anlamında. Karşı denemelerde aynı işaretler yalnız 1, 2, 4, 8, 16 veya 24 adım yanıltıcı biçimde ters kalıyor. Hiçbir işaretin değişmediği kontrol de var.

Her koşulda 60521–60528 tohumlarının her birinden 128, toplam 1.024 dizi var. Aynı başlangıçlar, aynı gürültü çekilişleri ve aynı işaret sırası kullanıldı. Bunun sonucu olarak süreleri farklı iki dizi, kısa olanın etkisi bitene kadar gözle görülür hiçbir fark taşımıyor. Aynı örneklerin farklı sürümlerini bağımsız denemeler olarak toplamıyoruz. Ana koşul iki değişen işaret ve %5 ölçüm hatası. %12 ölçüm hatası zor kontrol.

## T05 · İlk alarm

Ağ yalnız son 1, 2, 4, 8 ve 16 ölçümün A'dan farklarına bakıyor. Her süre için toplam farklı işaret sayısı, en sık ve ikinci en sık değişen işaretin kaç kez değiştiği ve zamanın yarısından fazlasında değişmiş işaret sayısı hesaplanıyor. Dizinin başında bulunmayan geçmiş A kabul ediliyor. Girdide doğru cevap, değişim zamanı, gerçek süre ve değişen işaretlerin numaraları yok.

Yirmi girdili ağda sekiz tanh birimi ve bir lojistik çıkış var. 2.048 eğitim dizisinin 1.009'unda B 32 adım sürdü. Diğerleri değişimsiz ya da 1, 2, 4 adımlık geçici olaylardı. Geçmişte hangi zamanların gerçekten 32 adımlık B içinde olduğu sonradan etiketlendi. Her diziden eşit aralıklı 22 an seçildi. Adam ile 24 geçiş, 256 örneklik gruplar ve 0,005 adım kullanıldı. Karşı ağda yalnız bu geçmiş hedefler karıştırıldı. Sınama sırasında ağlar sabit.

Eşik, 1.024 ayrı olumsuz geliştirme dizisinin en fazla 51'inde herhangi bir alarm çıkmasına izin verdi. Her dizinin en yüksek puanları arasındaki 52. yüksek değeri aşmak gerekiyor. Ağda bu sınır 0,8785813684 ve yanlış alarm sayısı 51. Basit kural için 4, 8, 12, 16, 24 adımlık pencereler kıyaslandı. Ayrı 1.024 kalıcı geliştirme dizisinde en düşük kaybı sekizli pencere verdi. **Son sekiz ölçümün en az altısında aynı işaret farklıysa alarm** kuralı 20 yanlış alarma yol açtı. Bu, önceden seçilen sekizli kural ile aynı yöntem. İzin verilen oranlar eşit, gerçekleşen yanlış alarm sayıları farklı.

İlk alarmdan sonra ikinci hak yok. Başarı B sürerken alarm vermek. Erken alarm, B bittikten sonra gelen alarm ve hiç alarm vermemek kaçırma sayılır. Gecikme yalnız yakalananlarda değişimin hangi adımında alarm verildiğini, kayıp ise kaçırılanlara 33 yazarak tüm dizilerdeki ortalamayı gösterir. Düşük değer daha iyi.

| Ana koşul | B sırasında | Erken | Geç | Alarmsız | Gecikme | Kayıp |
|---|---:|---:|---:|---:|---:|---:|
| Tek ölçümde en az 11 fark | 102 | 9 | 10 | 903 | 16,51 | 31,36 |
| Sekizde altı | 1.024 | 0 | 0 | 0 | 5,83 | 5,83 |
| Öğrenen ağ | 1.023 | 1 | 0 | 0 | 4,99 | 5,02 |
| Karışık hedefli ağ | 55 | 2 | 27 | 940 | 7,31 | 31,62 |

Öğrenen ağ sekiz başlangıcın tamamında sekizde altı kuralından düşük gecikme kaybı verdi. Ancak aşağıdaki tabloda görüldüğü gibi kısa yanıltmalara daha açık.

| Yanıltıcı etkinin süresi | 0 | 1 | 2 | 4 | 8 | 16 | 24 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ağ, herhangi bir yanlış alarm / 1.024 | 5 | 5 | 8 | 218 | 1.024 | 1.024 | 1.024 |
| Sekizde altı, yanlış alarm / 1.024 | 0 | 0 | 0 | 64 | 1.024 | 1.024 | 1.024 |

0, 1, 2 ve 4 adımlık koşullara eşit ağırlık verilirse ağ %5,76, kural %1,56 yanlış alarm üretti. Geliştirmedeki %5 sınırı sınamaya taşınmadı. Dört adım süren yanıltmada ağın 218 alarmının biri olaydan önce, 180'i sürerken, 37'si sonradan çıktı. Kalıcı B'nin ilk dört adımında da tam 180 alarm var. Kod bütün eş başlangıçlarda gözlemlerin, puanların ve o ana kadarki ilk kararların aynı olduğunu doğruluyor. **Ek bir ölçüm veya farklı bir ipucu olmadan iki eş başlangıcı kesin ayırmak mümkün değil.**

## T06 · Hızlı uyarı doğru kayıt demek mi?

Ana deneyde ilk alarm geldiğinde o an dahil son sekiz ölçümün bit çoğunluğu saklandı. Eşitlikte eski işaret kaldı. Okumada son dört ölçümle toplam bit farkı daha az olan kayıt seçildi. İki farklı kayda eşit uzaklıkta cevap verilmedi. Başarı için 64 işaretin tamamı doğru olmalı.

| Ana koşulda iki kayıtlı bellek | Ağ doğru / yanlış / ret | Sekizde altı doğru / yanlış / ret |
|---|---:|---:|
| B'nin 16. adımı | 711 / 307 / 6 | 933 / 88 / 3 |
| B'nin 32. adımı | 712 / 307 / 5 | 934 / 88 / 2 |
| A döndükten sonra ilk adım | 9 / 959 / 56 | 1 / 992 / 31 |
| A döndükten sonra 4. adım | 1.020 / 0 / 4 | 1.024 / 0 / 0 |
| A döndükten sonra 8. adım | 1.021 / 0 / 3 | 1.022 / 0 / 2 |
| A döndükten sonra 16. adım | 1.017 / 0 / 7 | 1.021 / 0 / 3 |

Ağ 712 doğru B, dört A kopyası ve 308 farklı hatalı iz yazdı. Erken alarmda sekiz ölçümlük pencere eski durumu da içeriyor. A saklandığı halde ilk dönüş ölçümünde son dört gözlemin üçü eski B döneminden geldiği için hemen okunamıyor.

**Çift başarı** B'yi 32. adımında ve A'yı dönüşünün sekizinci adımında doğru okuyan dizi sayısı. İki kayıtla ağ 712, kural 933. Eski kaydın üzerine yazınca her iki yöntem sıfır. Hiç yazmayan kontrol de sıfır, ama yalnız A sorulsa 1.024 doğru verecekti. Tek kayıt ve tek yazma ile iki farklı cevabı saklamak tasarım gereği imkânsız. Bu fark, ikinci bir yuvanın maliyetiyle birlikte değerlendirilmeli.

| Gürültü ve değişen işaret sayısı | Ağ çift doğru | Sekizde altı çift doğru |
|---|---:|---:|
| %5, bir | 987 | 991 |
| %5, iki | 712 | 933 |
| %5, dört | 421 | 735 |
| %12, bir | 766 | 767 |
| %12, iki | 857 | 639 |
| %12, dört | 473 | 311 |

Daha çok işaret değişince doğru cevap için daha fazla değişikliğin birden korunması gerekiyor. %12 düzeyinde iki işaretli B için ağ 7,40, basit kural 5,73 adımda uyardı. Burada ağın yazma penceresinde yeni duruma ait daha çok ölçüm bulunabiliyor. Gözlenen sıralama değişimi gürültü eklemenin yararlı olduğunu kanıtlamıyor.

## İlk sonuçtan sonra eklenen deney · Yazmayı geciktirme

Yeni sekiz başlangıçla (60621–60628), aynı model ve eşiklerle, ilk alarmdan sonra 0, 4, 8 veya 16 ölçüm bekledik. Süre dolunca son sekiz ölçümün çoğunluğunu aldık. A'dan farklı değilse yeni kayıt açmadık. İkinci kez alarm aramadık. Bu nedenle sıfır bekleme de önceki ana deneyle aynı veri ve kayıt koşulu sayılmamalı.

Her sütun 1.024 akış üzerinden. %5 gürültü, iki işaret. Yanlış yazma sütunları geçici olay içeren dizide A'dan farklı bir kaydın kalıcılaştırılmasını gösterir.

| Yöntem | Bekleme | B'nin 16. adımında doğru | Çift doğru | 4 adımlık yanıltmada yanlış yazma | 8 adımda | 16 adımda |
|---|---:|---:|---:|---:|---:|---:|
| Ağ | 0 | 697 | 696 | 214 | 1.018 | 1.019 |
| Ağ | 4 | 1.022 | 1.020 | 78 | 1.011 | 1.024 |
| Ağ | 8 | 1.019 | 1.018 | 0 | 102 | 1.024 |
| Ağ | 16 | 0 | 1.021 | 0 | 1 | 100 |
| Sekizde altı | 0 | 919 | 917 | 74 | 1.024 | 1.024 |
| Sekizde altı | 4 | 1.022 | 1.020 | 11 | 1.003 | 1.024 |
| Sekizde altı | 8 | 1.021 | 1.019 | 0 | 22 | 1.024 |
| Sekizde altı | 16 | 0 | 1.020 | 0 | 2 | 19 |

Sekiz ölçüm bekleyince B başladıktan sonra yazmak için geçen ortalama süre ağda 13,02 ve kuralda 13,86 adım oldu. On altı ölçüm beklenince B'nin 16. adımındaki bütün yanıtlar yanlış kaldı. 24 ölçüm süren yanıltmada bu uzun bekleme de iki yöntemde 1.024 yanlış yazmaya yol açtı. %12 gürültü ve sekiz ölçüm beklemede çift doğru ağda 911, kuralda 881 oldu. Gürültü veya geçici etkinin süresi bilinmiyorsa sabit bir bekleme garantisi yok. Gerçek bir uygulamada farklı bir kaynaktan yeni kanıt istemeyi ayrıca sınamak gerekir.

## İnsan araştırmalarıyla bağlantı

[Kumaran ve Maguire (2006)](https://pubmed.ncbi.nlm.nih.gov/17132050/) insanlarda nesne dizisine yönelik beklenti bozulduğunda hipokampüs yanıtının arttığını gözledi. [Bakker ve arkadaşları (2008)](https://pubmed.ncbi.nlm.nih.gov/18356518/) benzer girdileri ayırmayla uyumlu etkinliği CA3 ve dentat girus bölgesinde bildirdi. [Zheng ve arkadaşları (2022)](https://pubmed.ncbi.nlm.nih.gov/35260859/) insan medial temporal lobunda olay sınırlarına yanıt veren hücreler ve sonraki tanıma ile olay sırasını hatırlama arasında farklılaşan etkiler buldu. Bu çalışmalar uyuşmazlık, ayrı kayıt ve geri çağırmayı ayrı sınama gerekçesi sağlıyor. Buradaki zaman pencereleri, işaretler ve oylama mühendislik tercihleridir. Hipokampüsün bu algoritmayı kullandığı veya zekânın merkezi olduğu sonucu çıkmaz.

## Maliyet ve doğrulama

İki 64 bitlik kayıt gerçekten 16 bayta paketlenip açıldı. Tek kayıt 8 bayt. Sekizli kuralın fark geçmişi paketlendiğinde 64 bayt, ağın 16 adımlık fark geçmişi 128 bayt tutar. Ağın 177 katsayısı ve 40 ölçekleme sayısı float32 karşılığı 868 bayt. Kod bunları float32 duyarlılığında tutup hesap için float64'e açıyor. Eşik, sıra sayacı, geçici sayımlar, çalışma ortamı ve toplu deneme dizileri bu sayılara dahil değil.

Sonradan eklenen adım denetiminde her seferinde yalnız yeni ölçü ve 128 baytlık dönen tampon kullanıldı. 32 ayrı dizide 2.816 adım puanı, 32 ilk alarm ve 32 kayıt toplu hesapla eşleşti. Puanlar on ondalık basamağa yuvarlandı. Yalnız NumPy ve Python ile çevrimdışı tekrar için `python3 -B deney.py --output sonuc_yeni.json` çalıştırılabilir. Ayrı tam yürütmede dosyalar bayt düzeyinde aynı çıktı. Sonuç dosyasındaki `5_2` ana koşul, `secilen` ve `sekiz` aynı kural, `ek` sonradan eklenen bekleme deneyidir.
