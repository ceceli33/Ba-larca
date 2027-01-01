# Bağlarca 8 · Deney düzeni, bulgular ve sınırlar

[Genel bakış ve çalıştırma](README.md) · [Mimari](MIMARI.md) · [Özgün deney planı](deney/PLAN.txt) · [Sorgu sayımları](kanit/olcumler.csv) · [Çıktı özetleri](kanit/ozetler.json)

**Bulguların kapsamı.** Üç farklı 2.000 olaylık sentetik bellekte, öğrenilmiş olayların eksik kanallarını tamamlamayı sınadık. Ana ölçüt her ağda en az 1.900 doğru kabul ve kodla birlikte en fazla 1.000.000 kalıcı bayttı. Üç ağ da bu iki koşulu karşıladı. Birbirine çok yakın ipuçları için yedi yanlış kabul gördük. Kapasiteyi 2.400 olaya çıkardığımız ayrı koşuda oran %77,63’e düştü.

## 1. Bir cevabı ne zaman doğru saydık?

[Veri üretimi](deney/data.py) her satırın 28 bileşenini bağımsız standart normal dağılımdan çeker. Satırı Öklid normu 120 olacak şekilde ölçekler, yuvarlar ve int8’e çevirir. Ana akışlarda her kanalın 2.000 satırı da farklıdır. Bu özellik çağrışım bulmayı kolaylaştırır. Tekrarlanan ve yakın ipuçlarını ayrıca sınadık.

- **Eğitim.** Pilot tohum 556004’tü. Üç ana ağda 100 tur boyunca her turda 20 yeni olay birer kez gösterildi. Her tur sonunda durum dosyası yazıldı, sonraki turda yeniden açıldı. Ana, iki tekrar, ortak karşılaştırma, üç paylaşılan ses ve bir yakın ses akışında toplam 800 tur ve 12.000 yazma doğrulandı. Bu toplam ayrı modelleri ve kısmen örtüşen deney girdilerini kapsar.
- **Sınav.** [Sorgu işlemi](deney/student.py) geçici dizinde yalnız çekirdek ve model dosyası ile başlar. [Sınav yöneticisi](deney/exam.py) sırası karıştırılmış kanal numarası ve ipucu değerlerini gönderir. Olay kimliği, veri üreteci ve gizli kanallar sorgu sürecine verilmez. Deneyler arası değişmeyen yol ve tohumlar kodda görülebilir.
- **Ölçüt.** Ağın yanıtı kabul etmesi ve ipucu dışındaki dört kanalda 112 baytın tamamının eşleşmesi gerekir. Herhangi bir gizli değer yanlışsa ve ağ yanıtı kabul ederse bu bir yanlış kabuldür. Ret, ham tahmin doğru olsa bile başarısızlıktır. [Puanlayıcı](deney/score.py) ayrıca 140 baytın tümünü denetler.
- **Payda.** Önceden seçilen tek kanalın sırası 5117317 tohumuyla dengelendi. Her 1.000 olayda her kanal 200 kez soruldu. Aynı sıra ikinci binde tekrarlandı. Ana puan bu seçimle hesaplanır. Beş yöndeki soruların tümü ile beşini de geçen olaylar iki ayrı ek ölçüttür.

## 2. Ana ölçüm

| Tohum | Seçili kanaldan doğru / 2.000 | İlk ve ikinci bin | Beşini de geçen olay / 2.000 | Doğru / 10.000 sorgu | Ret | Yanlış kabul |
|---|---:|---:|---:|---:|---:|---:|
| 765301 | 2.000 | 1.000 + 1.000 | 1.999 | 9.999 | 1 | 0 |
| 136102 | 1.992 | 993 + 999 | 1.992 | 9.960 | 40 | 0 |
| 802217 | 2.000 | 1.000 + 1.000 | 1.999 | 9.999 | 1 | 0 |
| **Toplam** | **5.992 / 6.000** | **2.993 + 2.999** | **5.990 / 6.000** | **29.958 / 30.000** | **42** | **0** |

765301’de tek ret, sıfır tabanlı 126. indis ve 4 numaralı duygu kanalıydı. Bu olayın önceden seçilen kanalı başarılıydı. Bu yüzden 2.000/2.000 ile 9.999/10.000 birlikte mümkündür. 136102’de 9.996 ham doğru içinde 36’sı reddedildi. Böylece 9.960 doğru kabul kaldı.

[Ölçüm tablosunda](kanit/olcumler.csv) `events` olay sayısı, `n` yönlü sorgu sayısıdır. `one_accepted_exact` önceden seçilen kanalı, `all5_accepted` beş tam başarıyı, `accepted_exact` tüm yönlerdeki doğru kabulleri sayar. `exact` ham tam isabeti, `false_accept` yanlış kabulü, `rejected` reddi gösterir. Aynı olayın beş sorgusu ve aynı ağdaki olaylar birbirine bağlıdır. Bu nedenle 30.000 sayısını bağımsız deney sayısı olarak yorumlamıyoruz. Üç ana tohum geniş bir dağılım güvencesi sağlamaz.

## 3. Bağlarca 6’nın gürültü dayanıklılığı geri geldi mi?

Aynı 648153 tohumunda 1.000 olayı ve her koşulda aynı 5.000 sorguyu kullandık. Bağlarca 6 veri kümesini 100 kez işler. Bağlarca 7 ve 8 her olayı bir kez yazar. Sürümlerin kabul kuralları ve eğitim maliyetleri farklıdır. Tablo her sürümün kendi kabul kararıyla verdiği **tam doğru yanıt sayısını** karşılaştırır.

| İpucu | Bağlarca 6 | Bağlarca 7 | Bağlarca 8 |
|---|---:|---:|---:|
| Temiz | 5.000 | 4.940 | 5.000 |
| Normal gürültü, σ = 2 | 4.985 | 2.177 | 5.000 |
| Normal gürültü, σ = 4 | 2.137 | 199 | 5.000 |
| Rastgele 1 konumu sıfırla | 2.940 | 4.940 | 5.000 |
| Rastgele 7 konumu sıfırla | 15 | 4.662 | 4.996 |

Bağlarca 8 bu ortak sınamada iki gürültü eşiğini de geçti. σ = 4 koşulunda Bağlarca 6’nın 49 yanlış kabulü vardı. Bağlarca 8’in bu tabloda yanlış kabulü yoktu. [6 ve 7’nin tekrar kodu](karsilastir.py) · [Önceki sayımlar](kanit/onceki.json) · [8’in sayımları](kanit/olcumler.csv)

Gürültü standart normal çekilişlerinin σ ile çarpılıp ipucuna eklenmesi, yuvarlanması ve int8 sınırlarına kırpılmasıyla üretildi. `mask7` önceden sıfır olan konumları da seçebilir. `true7` tam yedi **sıfırdan farklı** konumu siler. Daha ağır 2.000 olaylık yükte üç ağın beş yöndeki toplamları aşağıdadır. Koşullar aynı gürültü örüntülerini veya konum sıralamasını paylaşır.

| Koşul | Doğru / 30.000 | Ret | Yanlış kabul |
|---|---:|---:|---:|
| Temiz | 29.958 | 42 | 0 |
| σ = 2 | 29.956 | 44 | 0 |
| σ = 4 | 29.955 | 45 | 0 |
| Yedi gerçek silme | 29.838 | 162 | 0 |

Ana ağın hiç öğrenmediği ayrı 2.000 olaydan 10.000 kanal sorgusunun tamamı reddedildi. Bu sonuç yalnızca sınanan sentetik dağılımdaki yeni girdileri kapsar.

## 4. Uyku sırasında hangi işlem işe yaradı?

![Aynı başlangıçta farklı uyku işlemleri ve ek olaylar geldikçe geri çağırma](sonuclar.svg)

*Şekil 1. Solda sabit 2.000 olaylık ilk koşu, sağda artan yük. Sağdaki her noktanın paydasına o ana kadar eklenen olaylar dahildir. Çizgi ölçülen noktaları birleştirir.*

[Altı kol](kanit/uyku.json) aynı 765301 uyanık durumundan ayrı ayrı başlatıldı. Her kolda aynı 2.000 seçili ipucu kullanıldı. Ham tam eşleşme ile kabul sonrası başarı ayrı sayıldı.

| İşlem | Ham doğru | Doğru kabul | Ret | Uyanık duruma göre kazanılan / kaybedilen |
|---|---:|---:|---:|---:|
| Uyku öncesi | 1.670 | 1.552 | 448 | 0 / 0 |
| Yalnız budama | 1.669 | 1.551 | 449 | 0 / 1 |
| Bir ek düzeltme adımı | 1.912 | 1.859 | 141 | 307 / 0 |
| Yalnız düzeltme | 2.000 | 2.000 | 0 | 448 / 0 |
| Düzeltme ve seçici budama | 2.000 | 2.000 | 0 | 448 / 0 |
| Düzeltme ve eş sayıda rastgele budama | 297 | 216 | 1.784 | 62 / 1.398 |

**Düzeltmenin ölçülen katkısı 448 olaydır.** Seçici budama 1.015 yanal çifti sıfırlarken bu sonucu korudu. Ek doğru sağlamadı. Rastgele budama bir kontrol çekilişiydi. [Kesintili öğrenme deneyi](deney/continuous.py) ağın 1.000’inci olaydan sonra yeniden açıldığında ve düzeltme her yazmanın hemen ardından yalnız ilgili bölgede yapıldığında sonucun toplu uyku ile bayt bayt aynı olduğunu gösterdi. Bekleme süresi bu deneyde gerekli görünmüyor.

**Üç ayrı zaman ölçümü.** Her yazmadan hemen sonra henüz sonraki olaylar gelmeden yapılan [anlık sınavda](deney/immediate.py) 1.969/2.000 doğru kabul görüldü. Tüm olaylar geldikten sonra uykudan önce 1.552, uykudan sonra 2.000 ölçüldü. Bu ayrım sonraki olayların önceki izlere etkisini görünür kılar.

**Art arda uyku kusuru.** [Özgün çekirdek](deney/model.py) önceki budanmış matrisi yeniden işler. İlk 13 uykuda 2.000 doğru korunurken 14’üncüde 1.892, 20’ncide 1.084 kaldı. [Düzeltilmiş çekirdek](model.py) başlangıcı her uykuda kalıcı ortak etkinlikten kurar. [Kararlılık sınaması](deney/stabilize.py) sekiz ağın her birinde 100 ardışık uykunun tümünde ilk uyku dosyasıyla birebir eşitlik aradı ve buldu. Özgün ana puan bu düzeltme sonrasında değiştirilmedi.

**Kullanılmayan bağlantılar.** İlk bin olayı etkin tutup ikinci bini beş gözlem dönemi sessiz bıraktık. İkinci dönemden itibaren korumalı yöntem dönem başına 219 zayıf çifti yarıya indirdi. İki grupta da 1.000/1.000 korundu. Büyüklük sınırı kaldırıldığında 15.572 çift değişti ve sessiz grupta yalnız 43/1.000 kaldı. Bu, belli bir zayıflatma sınırını sınar. Uzun vadeli unutma ve boşalan kapasitenin yeniden kullanımı açık sorulardır. [Kod](deney/age_test.py) · [Dönemler](kanit/uyku.json)

## 5. Birbirine benzeyen veya çelişen ipuçları

**Aynı ses, birçok bağlam.** Her ağda 50 ses, 40 mekân ve ses başına 20 geçerli mekân çifti vardı. Üç ayrı 1.000 olaylık ağda tek sesle küme sorgusu 3.000 geçerli anıdan 2.997’sini döndürdü. Fazladan üretilen olay sayısı sıfırdı. 150 kümeden 147’si eksiksizdi. Tek cevap istendiğinde belirsiz 150 ses ve 120 mekânın tümü reddedildi. Ses ve mekân birlikte verildiğinde gizli 84 bayt 2.997/3.000 geçerli çiftte doğru kabul edildi. Görülmemiş 3.000 çiftin tamamı reddedildi. [Küme puanlama](deney/groupstats.py) · [Belirsizlik](deney/ambiguity.py) · [Sonuçlar](kanit/sinirlar.json)

**Yakın sesler.** İkinci bin olayın sesleri, ilk bindeki eşlerine σ = 4 gürültü eklenip tekrar ölçeklenerek üretildi. Diğer dört kanal ayrı kaldı. Her ses bir kez temiz ve bir kez σ = 2 ek gürültüyle soruldu. İlk tohumda 4.000 sorguda üç yanlış kabul vardı. İki sesin orta noktaları sorulduğunda 1.000 yanıttan üçü kabul edildi. Orta noktaların tek doğru etiketi olmadığı için bu üç cevap hata sayısına eklenmedi.

| Üç tohumda 12.000 yakın ses sorgusu | Doğru | Yanlış kabul | Ret |
|---|---:|---:|---:|
| Standart 40, gerekirse 160 başlangıç | 11.934 | 7 | 59 |
| Her seferinde 256 başlangıç | 11.941 | 0 | 59 |

İkinci satır ek teşhistir. Daha geniş arama bu örneklerdeki yedi yanlışı düzeltti. İşlem maliyeti artabilir. Farklı dağılımlarda hatasızlık garantisi vermez. [Üretim](deney/twins.py) · [Hataları inceleme](deney/twinaudit.py) · [Genişlik sınaması](deney/extra_width.py) · [Tohum bazında sonuç](kanit/sinirlar.json)

## 6. Kapasite nerede düşüyor?

[Ek yük deneyinde](deney/overload.py) 765301 ana ağına daha önce görülmemiş olaylar ekledik. Her ölçümde ayrı bir kopya uyudu. Ölçümün sonucu sonraki yazmalara aktarılmadı. Her olay için bir seçili ipucu soruldu.

| Toplam olay | Doğru kabul | Oran |
|---:|---:|---:|
| 2.000 | 2.000 | %100,00 |
| 2.100 | 1.992 | %94,86 |
| 2.200 | 2.097 | %95,32 |
| 2.400 | 1.863 | %77,63 |
| 2.600 | 1.079 | %41,50 |
| 2.800 | 276 | %9,86 |
| 3.000 | 1 | %0,03 |
| 3.500 | 0 | %0,00 |
| 4.000 | 0 | %0,00 |

Başarı oranı 2.100 olayda düşüp 2.200 olayda yeniden yükseldi. 2.200’deki tek başarı, 2.200 olaya kadar kesintisiz %95 güvencesi vermez. 2.800 olayda bölge matrislerinin toplam derecesi hâlâ 2.800 iken standart hesap 276 doğru üretti. [Sözde ters kontrolünde](deney/inverse_check.py) aynı ortak etkinlikten doğrudan hesaplanan tersi int16 saklayınca 598, float64 tutunca 2.777 doğru görüldü. İkinci seçenekte yalnız kalıcı durumun tahmini boyutu 1.267.398 bayttır. Hassasiyet ve yaklaşık tersleme burada önemli bir sınırlama. Bu karşılaştırma ana modelin boyut ve başarı hesabına dahil edilmedi. [Alt gruplar ve üç kol](kanit/sinirlar.json)

## 7. Bellek ölçümü ve kontroller

| Ölçülen kalem | Bayt |
|---|---:|
| Kaydedilen durum | 975.942 |
| Düzeltilmiş model.py | 9.102 |
| İsteğe bağlı usage.py | 2.437 |
| Birer baytlık 2.944 kullanım sayacı | 2.944 |
| **Tam kalıcı toplam** | **990.425** |

[Dağıtım hesabı](kanit/denetim.json) düzeltilmiş dosyaların bayt uzunluğunu kullanır. Özgün deney çekirdeği 8.800 bayttı. Eski `research_weights.package_bytes` alanı yalnız o çekirdeği ve durumu içerir. CPU laboratuvarı, belgeler, yorumlayıcı, NumPy ve çalışma belleği kalıcı ağ hesabına katılmadı. Ham 2.000 × 140 değer 280.000 bayt tutar. Bu temsil ham veriden daha büyük olduğu için sonuç bir sıkıştırma kazancı göstermez.

[Tek mantıksal CPU ölçümünde](kanit/kaynak.json) AMD EPYC 9V74 üzerinde özgün çekirdeğin 1.000 sıcak sorgusunda medyan 291,587 µs, 2.000 ayrı yazmada medyan 153,877 µs oldu. Başlangıçtan ilk yanıta 99,06 ms geçti. Python ve NumPy dahil iki süreçte gözlenen en yüksek tepe RSS 38.760 KiB, yaklaşık 37,85 MiB idi. Donanım ve yazılım ortamıyla değişebilecek bu sayılar [speed.py](deney/speed.py) ile ayrıca ölçülür.

- [Bağlantı denetimi](deney/weights.py) ana ağdaki 2.944 hücrenin 832’sinin iki, 2.112’sinin üç kez kullanıldığını gösterdi. Tek bir $W$ satırı hiçbir 140 baytlık eğitim olayına veya negatifine eşit çıkmadı. Dağıtık kodlama yine de anıları geri çözülebilir biçimde saklar.
- [Müdahale kontrolü](deney/negative.py) $W$, $G$ veya yanal $B$ ayrı ayrı sıfırlandığında ya da $W$ satırları karıştırıldığında 0/2.000 verdi. Özgün durum geri yüklenince 2.000/2.000, aynı tahminler ve aynı kabul kararları geri geldi.
- [Ayrı iç kontrol](deney/blind.py) farklı bir üreteçle iki yeni ağ eğitti. Normal dağılımda 1.948/2.000, tekdüze dağılımda 1.985/2.000 doğru kabul ve toplam sıfır yanlış kabul gözlendi. Bu bir kurum dışı kör doğrulama sayılmaz.
- [Dağıtım sınaması](deney/delivery_check.py) kodu ve durum dosyasını ayrı dizinde çalıştırdı. Ana 2.000 tekli tahmin ve karar, 50 küme sorgusu ve bir mekânlı sorgu referansla eşleşti. [Sayısal kayıtlar](kanit/denetim.json)

## 8. İncelemenin tekrarlanması

[Çalıştırma komutları](README.md) ile önce kaynakları, ardından deney sonuçlarını sınayın.

1. [SHA256SUMS](SHA256SUMS) kendi dışındaki bu dizine ait yayımlanmış dosyaları denetler. [SABIT.sha256](deney/SABIT.sha256) ve [SINAV.sha256](deney/SINAV.sha256) özgün dosya özetleridir. Bunlar dış zaman damgası taşımaz.
2. [tekrarla.py](tekrarla.py) deney koduyla uygulama kodunu ayrı tutar. [Tur denetimi](deney/logcheck.py) ilk boş durumdan son duruma örnek sayısı, dosya özeti zinciri ve değişen alanları kontrol eder. Ara durumlar saklanmadığı için ara turlarda yalnız özet zincirine bakılır. İlk ve son durumların özetleri dosyalardan tekrar hesaplanır. [Yeniden sayım](deney/recount.py) model veya ana puanlayıcıyı çağırmadan 19 koşulun 165.000 sorgusunu yeniden sayar.
3. [94 çıktı özeti](kanit/ozetler.json) kaydedilmiş model, tahmin, kabul, tur ve inceleme çıktılarının yeniden üretimini sınar. Bunlar 94 bağımsız deney anlamına gelmez. İkili durum ve tur dosyalarında doğrudan SHA-256 alınır. NPZ dosyalarında sıralı dizi adları, tür, şekil ve açılmış değerler kullanılır. JSON anahtarları sıralanır. Süreklilik deneyi süreleri ve iç kontrolün ortam sürümleri dışarıda bırakılır. Hız ölçümü eşitlik testine girmez.
4. [tablolar.py](tablolar.py) tam çalışmada sorgu, uyku, sınır ve denetim tablolarını yeniden çıkarıp yayındaki dosyalarla karşılaştırır. [karsilastir.py](karsilastir.py) 6 ve 7’nin ölçümlerini ayrıca yeniden üretir. Yeni bir ortamda farklılık varsa ilk uyuşmayan dosya ile NumPy sürümünü ve `python -c "import numpy as n; n.show_config()"` çıktısını kaydedin. Özellikle ağırlıklar aynıysa önce ham yanıtları, sonra kabul bayraklarını ve toplam sayıları karşılaştırın.
