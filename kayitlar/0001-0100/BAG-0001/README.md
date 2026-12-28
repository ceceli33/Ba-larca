# Bağlarca · BAG-0001 · Duyusal bellek

28 Aralık 2026 · Derin Kod Araştırma Hattı · DK-T01–DK-T10

**125 sentetik olayın görüntü ve ses özetleri 4.096 bayta sığdı.** Her yarım saniyede bir renkli kare ve kısa bir ses ölçüldü. Bu 62,5 saniyede işlenen toplam ham veri 50.000.000 bayttı. Bellek yeni bir ipucu geldiğinde ilgili kaydı bulabiliyor. Fotoğrafı veya ses dalgasını aslına uygun geri getirmiyor.

Son kontrol grubunda 1.000 eski sorgudan görüntüyle 970, sesle 1.000 doğru kayıt bulundu. Gürültü ve kayma artınca sayılar 442 ve 856 oldu. Birbirine çok benzeyen olaylar sıkça karıştı. Bu nedenle güncelleme izni, eski kaydı bulmaktan ayrı sınandı.

[Deney planı](PLAN.md) · [Kaynaklar](KAYNAKLAR.md) · [Son ölçümler](sonuc/oran_1200.json) · [Yazma denetimi](sonuc/koruma.json) · [C99 okuyucusu](okuyucu/README.md)

## Çalıştırma

Komutları bu belgenin bulunduğu `BAG-0001` dizininde çalıştırın. Sınanan ortam Linux x86-64, Python 3.12.16 ve NumPy 2.3.5. İşletim sistemi ölçümleri için Python’un `resource` modülü kullanılıyor. İsteğe bağlı C karşılaştırması için `cc` komutu ile erişilebilen bir C99 derleyicisi gerekir. NumPy kurulduktan sonra deneyler çevrimdışı ve CPU üzerinde çalışır. Tüm örnekler burada üretilir. Kamera, mikrofon, GPU ve önceki projelere erişim gerekmez.

Sanal ortam kullanıyorsanız etkinleştirdikten sonra bağımlılığı yükleyin.

```sh
python3 -m pip install -r requirements.txt
```

Örnek dosyayı açıp ilk sesin hangi görüntü özetine bağlı olduğunu görmek için çalıştırın.

```sh
python3 -B bellek.py sonuc/oran_4096.avb
```

Tüm oturumların kayıtlı kontrollerini sırayla çalıştırmak için şu komutu kullanın.

```sh
python3 -B tekrarla.py
```

Aynı kontrolleri en fazla üç eşzamanlı görevle çalıştırmak isterseniz aşağıdaki komut yeterli.

```sh
python3 -B tekrarla.py --parallel
```

[Doğrulama betiği](tekrarla.py) yeni çıktıları geçici dizinde üretir. Kayıtlı sayımlara, özetlere ve örnek dosyalara göre denetim yapar. Fark saptarsa hata ile durur. C derleyicisi bulunamazsa yalnız C karşılaştırmasını atlar. Python doğrulamalarını kapatan `-O` seçeneğini kullanmayın. Süre ve RAM ölçümleri makineye göre değişebilir. Farklı sayısal kitaplık sürümleri özellikle eşik yakınındaki kararları etkileyebilir.

## Kayıt nasıl oluşuyor?

Her yarım saniyede 400 × 320 renkli bir kare ve 16 kHz tek kanallı 8.000 işaretli PCM16 örneği üretilir. Tek geçişli sürüm her çifti işleyip ham dizileri bırakır. 125 çiftin 48.000.000 baytı görüntü, 2.000.000 baytı sestir. Kaynağın 62,5 saniye süreceği varsayılır. Deney gerçek zamanda beklemez.

| Her yarım saniye | Ölçü | Bayt |
|---|---|---:|
| Görüntü | 4 × 4 bölgede göreli parlaklık ve 2 × 2 bölgede iki renk farkı | 12 |
| Ses | 125 ms’lik dört dilimde sekiz frekans bandının göreli log enerjisi | 16 |
| Üst bilgi | 24 bit zaman adımı ve 8 bit duyu bayrakları | 4 |
| Bir satır | 56 küçük tam sayı ve üst bilgi | 32 |

4 bitlik örnek dosyada 64 bayt başlık, 125 dolu satır ve 1 boş yuva vardır. 3 bitlik örnekte 125 dolu yuva ile 3.189 bayt kullanılır. Diskte ayrılan bloklar, uygulama kodu, kamera, mikrofon ve geçici çalışma belleği bu dosya boyutuna girmez. 50 MB bu simülasyonun ham giriş miktarıdır. Başka bir yapay zekânın maliyeti ölçülmedi. T100’ün daha küçük örneklerinde aynı miktar ham veri daha fazla olay içerir. Ayrıntılar [DK-T02 raporunda](duyu/RAPOR.md) yer alır.

**Geri çağırma.** Her duyu tek başına aranır. Sorguya en yakın iki kaydın kare fark toplamlarının oranı hesaplanır. Aralarında yeterli fark yoksa yanıt verilmez. Kabul edilirse aynı satırın zaman adımı ve diğer duyunun özeti döner. Zaman veya doğru sınıf aramada ipucu olarak kullanılmaz. İki duyunun aynı zamana ait olduğunu simülatör bildirir. Sistem bu ilişkiyi kendi başına keşfetmez. İki özelliği aynı kayıtta tutmak, birinden diğerinin ham verisini çıkarmak anlamına gelmez.

**Örnek dosyalar.** [4 bitlik oran örneği](sonuc/oran_4096.avb) ve [3 bitlik oran örneği](sonuc/oran_3189.avb) DKA1 sürüm 2 biçimindedir. [İlk 4 bit denemesi](sonuc/ornek_4096.avb) DKA1 sürüm 1 ve mutlak eşik kullanır. Python okuyucusu üç dosyayı da destekler.

**Dosya biçimi.** DKA1 alanları küçük uçludur. Zaman adımı 500 ms’dir. Yaklaşık 97 günde 24 bitlik zaman alanı dolar. Uzun kullanımdan önce zaman başlangıcını yenilemek gerekir. CRC-32 rastlantısal bozulmayı saptamak içindir. Dosya şifrelenmez. Örnekler tamamen sentetiktir. Okuyucu yalnız hazırlanmış özetleri tarar. C sürümü 4 bitlik oran kuralını destekler. Ayrıntılar [C99 okuyucusunun belgesinde](okuyucu/README.md) yer alır.

## Son kontrol grubunu nasıl yorumlamalı?

701–704 tohumlarıyla karar eşikleri geliştirildi. İlk mutlak eşik 801–808 ve 901–908 gruplarında görüntü hedefini kaçırdı. Yeni oran kuralının gelişimi ve işlem düzeltmesi [deney planında](PLAN.md) kayıtlıdır. Aşağıdaki sayılar son 1201–1208 grubunda 8 ayrı belleğin her birinde 125 kayıttan gelir. Her duyu için 1.000 eski ve ayrıca 1.000 yeni sorgu vardır. Aynı belleğin sorguları birbiriyle ilişkilidir.

| 4 bit ile tek ipucu | Doğru | Yanlış satır | Yanıt yok | İlgisiz yeni bir olayı eski sayma |
|---|---:|---:|---:|---:|
| Görüntü, olağan | 970 | 0 | 30 | 22 |
| Ses, olağan | 1.000 | 0 | 0 | 26 |
| Görüntü, zor | 442 | 6 | 552 | 23 |
| Ses, zor | 856 | 1 | 143 | 34 |

Zor yeni sorgu sayıları [son ölçümlerin](sonuc/oran_1200.json) `additional` bölümündeki `noisy_new` alanlarının toplamıdır. Özetin `stress_pass` alanı olağan yeni sorgularla hesaplanır. Zor yeni sorguları kullansak da sonuç değişmiyor. %80 doğru ve en fazla %5 yanlış kabul hedefi olağan koşulda her iki duyu için geçti. Zor koşulda görme hedefe ulaşmadı. 3 bit sürümü olağan koşulda görüntüde 916, seste 1.000 isabet verdi.

**Tek bit yeterli mi?** [İlk karşılaştırmada](sonuc/test.json) 1 bitlik görüntüde ve yalnız renk kullanan 4 bitlik sürümde [kabul eşiği](sonuc/esik.json) sıfıra indi. Uzaklığın eşikten küçük olması gerektiği için iki yöntem de 1.000 eski sorgunun tamamını reddetti. Zorunlu seçimde aynı kayda ulaşma sayıları sırasıyla 923 ve 773 oldu. Burada asıl sorun benzerlik sinyaline bakarak hangi sorguda yanıt verileceğine karar vermek.

Ses üreticisi ve ölçüm aynı dört zaman dilimi ve sekiz bant düzenini kullanıyor. Her olayın belirgin enerji profili bu görevi kolaylaştırıyor. Görüntüler renkli, yumuşak kenarlı yapay ışık desenleri. Gerçek konuşma, oda yankısı, hareketli nesne veya bir telefonun pil tüketimi üzerinde sonuç çıkarılamaz. Bir olayın biraz yer değiştirmesi bazen aynı olay, bazen ayrı bir olay sayılabilir. Bu iki kabulü ayrı sınadık.

**Yanlış anı riski.** Görüntüde ışık lekesini 32 piksel kaydırıp sesin son 125 ms’sinin profilini değiştirdik. Bunları yeni olay saydığımız testte yalnız görüntüyle 692/1.000, yalnız sesle 670/1.000 yanlış kabul gördük. Ek güncelleme kontrolünde 1301–1308 tohumları kullanıldı. Gerçek eski çiftlerin 923’ü güncelleme izni aldı. Yalnız görüntünün değiştiği 1.000 yeni çiftten 418’ine hatalı izin verildi. Bu nedenle eşleşme tek başına eski bir anıyı değiştirmemeli. Bu ek deney yalnızca izni sayar. Kalıcı anıya değişiklik uygulamaz.

**Günlük sınır.** Tamamını arşivlemek günde 172.800 × 32 = 5.529.600 bayt artı başlık gerektirir. Sabit tampon ise 126 satırı, kesintisiz yazımda son 63 saniyeyi tutar. Eski satırın yerini sırayla yeni satır alır. Hızlandırılmış günlük deneme yalnızca bu davranışı sınar. Değişim eşiği 1.000 sunumu kolay durumda 139 yazıma, gürültülü durumda 923 yazıma indirdi. Günler boyu kalıcı hafıza için güvenilir seçim henüz çözülmedi.

## Oturum defteri

DK-T01–04 deneyleri farklı veri türlerinde bellek özelliklerini araştırır. DK-T05–10 kolları 50 MB girişten oluşturulan sabit boyutlu kayıtları sınar. Bir karşılaştırmanın sonucu tek bit olarak saklanabilir. Ana denemede 56 ölçünün her biri için 4 bit, yani 0–15 arasında bir sayı kullanıldı. Her yarım saniyede 32 baytlık bir kayıt oluştu.

| Oturum | Denetim | Başlıca dosyalar |
|---|---|---|
| DK-T01 | Önceki beş deney ve gürültüyü yenileme | [Denetim](denetim/DENETIM.md) ve [pilot testleri](kaynak/pilot/dogrula.py) |
| DK-T02 | T100 görme ve işitme üreticileri | [Rapor](duyu/RAPOR.md) ve [kod](duyu/kodla.py) |
| DK-T03 | Öğrenilmiş ve sabit ölçüleri karıştırma | [Kod](karma.py) ve [sayımlar](sonuc/karma.json) |
| DK-T04 | Deprem sinyalleri, koku devreleri ve gökbilimden yöntemler | [Yöntemler ve sınamalar](aykiri/README.md) |
| DK-T05 | Akıştan dosya oluşturma | [Bellek](bellek.py) ve [akış](akistan.py) |
| DK-T06 | Bit sayısı ve tek ipucuyla bulma | [Kod](akis.py), [test](sonuc/test.json) ve [tekrar](sonuc/tekrar.json) |
| DK-T07 | Renk, ışık, gürültü ve zaman | İlk testte `methods` ve [son kontrol](sonuc/oran_1200.json) |
| DK-T08 | Günlük döngü ve tekrarları eleme | [Yazma sayımları](sonuc/kontrol.json) |
| DK-T09 | Bozulma kontrolü, maliyet ve C99 okuyucu | [Tek geçiş](sonuc/akis_tek.json) ve [C99](okuyucu/README.md) |
| DK-T10 | Yeni tohumlar, iki uzaklığın oranı ve yazma denetimi | [Oran](oran.py), [yazma](koruma.py) ve [sonuç](sonuc/koruma.json) |

DK-T03’te eski pilotun iki küçük ağı sekiz başlangıçta eğitildi. Her duyuda 8 değer ayrıldı. Öğrenilmiş değer sayısı sırasıyla 0, 2, 4, 6 ve 8 iken kalanlar sabit izdüşümle dolduruldu. Her duyu başına dört bayt kullanan sürümde gürültü yenilendiğinde 4.096 ses sorgusunda doğru kayıt sayıları sırasıyla 260, 205, 226, 142 ve 87 oldu. Görüntüde sırasıyla 488, 450, 468, 461 ve 446 doğru kayıt bulundu. Yanlış kabuller aynı olmadığından tek başına bu sıralama genel bir üstünlük göstermez. Her sorguda 16 aday olan bu görev, yukarıdaki 125 adaylı yeni deneyden farklıdır. İlk pilotun ağ ağırlıklarını 4.096 baytlık dosyaya dahil etmedik. Yeni dosya bu ağları kullanmadan okunur.

## Kaynaklar ve kapsam

İki en yakın adayın oranı için yöntem kaynağı [Gordon ve Lowe](https://www.cs.ubc.ca/~lowe/papers/gordon04.pdf). Farklı disiplinlerden uyarlanan yöntemlerin yayınları [DK-T04 raporunda](aykiri/README.md) listeleniyor.

AVUL T100’ün [görüntü](kaynak/vision.py) ve [ses](kaynak/hearing.py) üreteçleri ile [önceki piksel ve ses pilotunun](kaynak/pilot/) bu deneyde gereken kodları ve sentetik referans sayımları dahildir. Önceki AVUL modelleri ve öğrenilmiş ağırlıkları kullanılmadan yeniden çalıştırılabilir. Bağlarca’nın bu on oturumu, AVUL T101–T110 için önerilen planın tamamlandığı anlamına gelmez.
