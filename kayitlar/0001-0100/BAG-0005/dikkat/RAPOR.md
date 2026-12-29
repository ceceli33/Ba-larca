# T06–07 · Dört bayta hangi görsel ayrıntıyı yazmalı?

**Sekiz ağın dördü her iki komutu da öğrendi. Diğer dördü yalnızca bir komutu izledi.** Ağlara hedef konumu gösterilmedi. Her seçimden sonra yalnız bir ayrıntıyı doğru hatırlayıp hatırlamadıkları bildirildi. Bu geri bildirim rastgele seçimi geçmeye yetti. Aynı sahnelerde iki yönün parlaklık farklarını doğrudan karşılaştıran basit kural daha iyiydi.

## T06 · Öğrenme ve kayıt

Sekiz bölgenin her biri 12 × 8 gri piksel. Üst yarısında görünür bir desen, alt yarısında 24 komşu piksel çifti var. Her çiftte soldaki veya sağdaki piksel birbirinden bağımsız, eşit olasılıkla daha aydınlık. Komut yatay ya da dikey çizgili bölgenin ayrıntılarını soruyor. Desen üretimi, hazır bölmeler, komut, parlaklık ölçümleri ve karşılaştırma işlemi bizim tasarımımız. Benzer görüntülerden özellik bulan bir sinir ağının tümü denenmedi.

Seçici her bölgenin deseninden ortalama, standart sapma, iki eksende ortalama mutlak komşu farkı ve dış komutla birlikte beş değer alıyor. Bölgeler aynı 16 tanh birimini ve tek puan çıkışını kullanır. Sekiz puandan softmax ile bir adres çekilir. Bir bölge kaydedildikten sonra rastgele bir çiftin hangi tarafının daha parlak olduğu sorulur. Seçiciye yalnız 0 veya 1 döner. Doğru konum ve diğer adreslerin ödülleri gradyana girmez. REINFORCE güncellemesi, seçilen adresin log olasılığının türevini ödül eksi 0,5 ile çarpar. Adam adımı 0,025. Her başlangıçta 256 × 128 = 32.768 eğitim sahnesi var. Sınamada en yüksek puan seçiliyor.

**Bayt denetimi.** Seçici 5 × 16 giriş ağırlığı, 16 sabit terim ve 16 çıkış ağırlığı taşır. Bunlar 112 adet float32, toplam 448 bayt. Sınamadan önce baytlara çevrildi ve tekrar açıldı. Değerlendirmede hesaplar float64. Eğitimdeki Adam durumu, yazılım ve çalışma belleği bu boyuta dahil değil.

Bir sahnenin 768 ham baytından yalnızca soruya dönük işaretler saklanır. Birinci baytın iki biti düzeni, altı biti iki adresi kodlar. Tek odakta düzen ayrıca komutu belirtir, ikinci adres kullanılmaz. Kalan üç bayt 24 parlaklık karşılaştırması taşır. Tek odakta bir bölgenin tamamı, iki odakta her hedefin ilk 12 çifti, eşit payda sekiz bölgenin ilk üçer çifti yazılır. İki odak ve eşit pay aynı eğitilmiş seçicinin iki komut için verdiği adresleri kullanır. Bu daha fazla seçim hesabı gerektirir. Kalıcı kayıt her yöntemde **4 bayt**. Paketler NumPy ile gerçekten yazılıp açıldı. Okuyucuya görüntü verilmedi.

### Olağan koşul

Sekiz başlangıç × 512 sahne. Her sahnede 24 soru var. Doğru yanıtlar 98.304 soru üzerinden. Hedefi tutturmak 4.096 sahne üzerinden. Eksik ayrıntılarda aynı rastgele tahminler kullanılıyor. Yanlış bölgeden gelen bir işaret de şansla doğru çıkabilir. Bu yüzden doğru adresten okunup yanıtta kullanılan ayrıntı ayrıca gösterildi. Aynı sahnenin 24 yanıtı bağımsız sahneler sayılamaz.

| Yöntem | Doğru adres | Doğru bölgeden korunan ayrıntı | Doğru yanıt |
|---|---:|---:|---:|
| Rastgele | 492 | 11.808 | %56,08 |
| En parlak | 599 | 14.376 | %57,33 |
| En değişken | 1.944 | 46.656 | %73,73 |
| Eğitimsiz ağ | 1.188 | 28.512 | %64,69 |
| Eğitim ödülleri aynı grup içinde karışık | 1.214 | 29.136 | %64,96 |
| Seçici kapalı, ilk bölge | 681 | 16.344 | %58,35 |
| Komut sıfırlanmış | 1.548 | 37.152 | %69,02 |
| Eşit pay | 3.066 | 9.198 | %54,72 |
| İki odak | 3.066 | 36.792 | %68,74 |
| **Ödülle öğrenilen tek odak** | **3.066** | **73.584** | **%87,46** |
| Yön farkı kuralı | 4.096 | 98.304 | %100 |
| Gerçek konum verilmiş, tek odak | 4.096 | 98.304 | %100 |
| Gerçek iki konum verilmiş, iki odak | 4.096 | 49.152 | %74,96 |

Öğrenilmiş tek odak 85.980 doğru yanıt verdi. Önceden istenen 10 puanlık farkı hem rastgele hem eşit paya karşı sekiz başlangıcın sekizinde geçti. Basit yön farkı kuralına karşı hiçbirinde geçemedi. Bu kuralda yatay desen için satırlar arasındaki parlaklık değişiminden sütunlar arasındakini çıkardık. Dikey desen için işareti ters çevirdik. Yapay çizgiler bu ölçüyle kolayca ayrılıyor. Gerçek konum verilmiş son iki kontrol ilgili kayıt düzeninin sınırını gösterir.

## T07 · Hangi koşulda kaybediyor?

- **Yer değişimi.** Eğitimde ilk altı bölgeye konan hedefler, sınamadaki aynı görüntülerde son iki bölgeye taşındı. Paylaşılan ağ adrese bakmadığı için sonuçlar birebir korundu. İlk bölgeye sabitlenmiş denetimin doğru adresi sıfıra indi. Değişen şey bütün bölgenin yeri. Bölge içinde kayma ve dönüş denenmedi.
- **Parlak çeldirici.** Bir arka plan bölgesine güçlü dama deseni kondu. En parlak ve en değişken stratejilerin doğru adresi sıfıra indi. Ağ 2.999/4.096 doğru adres buldu. Yanıt başarısı %86,62 oldu.
- **Aynı yönde ikinci desen.** İstenen hedefle aynı dağılımdan ikinci bir bölge üretildi. İkisini ayıran ipucu yoktu. Ağ 1.530/4.096, yön kuralı 2.017/4.096 doğru adres buldu. Ağda %68,67 doğru yanıtın bir bölümü tahminden geliyor.
- **Komutun zamanı.** Yeni komutu yazmadan önce verirsek tek odak 73.872 ayrıntıyı korudu. Kayıt sonrasında komut değişince tek odaklı okuyucu başlıktaki görev uyuşmadığı için yanıt üretirken kayıt bitlerini hiç kullanmadı. Yazı tura ile 49.306/98.304 doğru çıktı. İki odaklı okuyucu yeni komutta doğru adresten 36.936 ayrıntıyı kullandı. Sonuç hem kayıt biçimine hem okuyucu kuralına bağlı. Aşağıdaki keşif kontrolü fiziksel kaydı ayrıca ölçüyor.

### İlk sonuçtan sonra yapılan ek denetim

Dört ağ yatay hedeflerin hiçbirini bulamazken bütün dikey hedefleri buldu. Bu bulgudan sonra [plana](PLAN.md) ayrı bir kontrol eklendi. İlk ölçüler korundu. Yer değişiminde son iki konumun sırası komuttan bağımsızlaştırıldı. Ağın ilk yer değiştirme sonucu değişmedi.

Sekiz yeni başlangıçta aynı eğitim sahneleri, ağırlıklar ve kura sayılarıyla iki yöntem karşılaştırıldı. İkinci yöntem başlangıçta tek adrese kilitlenmeyi yavaşlatmak için ödül amacına 0,10 × seçim dağılımının entropisini ekledi. Bu koşulda da konum öğretilmedi.

| Ek grupta doğru adres / 4.096 | İlk yöntem | Entropi eklenince |
|---|---:|---:|
| Olağan | 3.322 | 4.096 |
| Konum değişti | 3.322 | 4.096 |
| Parlak çeldirici | 3.266 | 4.084 |
| Aynı yönlü çeldirici | 1.617 | 2.021 |

Bu sonuç yeni bir veri türüne aktarım göstermiyor. Seçenekleri araştırmayı sürdürmek sıradan sahnelerde yararlı oldu. Aynı ipucu iki olaya da uyduğunda doğru konum yaklaşık yarı yarıya bulunabildi.

### Keşif kontrolü · Yeni hedefin kaç biti kayıtta vardı?

İlk incelemeden sonra dört baytlık tek odaklı paketleri tekrar açtık. İlk bayttaki üç adres bitini okuduk. Son üç baytın gerçekten bu adresin 24 işaretini taşıdığını tek tek doğruladık. Ardından saklanan adresi diğer komutun gerçek hedefiyle karşılaştırdık. Bu son adımda doğru adresi yalnız değerlendiren kod biliyor.

| Olağan koşul, her grupta 4.096 sahne | İlk hedefte | Yeni hedefte | Başka yerde | Yeni hedefin fiziksel olarak saklı biti | Komut değişince kullanılan bit |
|---|---:|---:|---:|---:|---:|
| İlk sekiz ağ | 3.066 | 983 | 47 | 23.592 | 0 |
| İkinci sekiz ağ, ilk yöntem | 3.322 | 774 | 0 | 18.576 | 0 |
| İkinci sekiz ağ, entropi eklenince | 4.096 | 0 | 0 | 0 | 0 |

İlk grupta seçici ilk komutu yanlış uyguladığı 1.030 sahnenin 983’ünde sonradan sorulan bölgeyi kaydetmiş. Bu yolla 983 × 24 = **23.592 bit saklı kalmış**. Başlıktaki komut değiştiğinde okuyucunun hepsini reddetmesi tasarladığımız kuralın sonucu. Komut uyuşmasını hiç denetlemeden saklı işaretleri yeni soruların cevabı sayarsak 60.972/98.304 yanıt doğru çıkıyor. Bunların 37.380’i farklı bölgelerin işaretlerinin rastlantıyla uyuşması. Okuyucu normal kullanımda hangi işaretlerin yeni hedeften geldiğini bilmiyor.

İlk görevi kusursuz izleyen entropili ağ bu sahnelerde yeni hedefi hiç yazmadı. İlk seçim ne kadar isabetliyse yanlışlıkla korunmuş diğer hedef o kadar azalabiliyor. İki hedefi güvenilir biçimde saklamak için ilk görevin hata yapmasına bel bağlanamaz.

[Sonuç dosyasındaki](sonuc.json) `posthoc.primary` ve `posthoc.extra` bölümleri, başlangıç ve koşul bazında adres sayılarını ve komut denetimi olmadan bulunan yanıtları içeriyor. `usable_but_blocked` yeni hedeften saklanmış bitleri, `used_after_change` komut değişiminden sonra okuyucunun yanıta aktardığı bitleri sayar. Ana deneyin sayımları değiştirilmedi.

## Önceki yöntem ve birincil araştırmalar

BAG-0003 T03’te bit dağılımı, yön istatistikleri ve tasarlanmış görüntü hatasıyla seçiliyordu. BAG-0004’te tekil olayı ayırmak için iki duyu izi tutuldu. Burada yalnız görsel ayrıntı seçimini ödülle öğreniyoruz. [AVUL’un T100 seçicisi](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/agent100.py#L69-L127) yapılan seçimin sonucuyla daha ağır hesabı çağırma kararını günceller. Bu deney aynı sınırlı geri bildirim fikrini kaydedilecek bölgeye uyguluyor. AVUL ağırlıkları kullanılmadı.

[Treue ve Martínez Trujillo](https://pubmed.ncbi.nlm.nih.gov/10376597/) makakta hareket yönüne yönelik dikkatin seçici nöronların yanıtını değiştirdiğini gösterdi. [Anderson ve arkadaşları](https://pubmed.ncbi.nlm.nih.gov/21646524/) insanlarda daha önce ödülle ilişkilenmiş, artık göreve yaramayan bir uyaranın aramayı yavaşlatabildiğini buldu. Bunlar görev ve yanıltıcı ipucu kontrollerini düşünmemize yardımcı oluyor. Burada biyolojik mekanizma, göz hareketi veya tepki süresi ölçülmedi. Yöntem açısından [Mnih ve arkadaşlarının görsel dikkat çalışması](https://proceedings.neurips.cc/paper_files/paper/2014/hash/3e456b31302cf8210edd4029292a40ad-Abstract.html) ile [entropi terimi kullanılan çalışması](https://proceedings.mlr.press/v48/mniha16.html) ilişkilidir. Bizim ağ tek adımda karar veriyor.

Bu klasörde `python3 -B deney.py --output tekrar.json` ile yeniden çalışır. [Sayımlarda](sonuc.json) ana ölçüler `total`, başlangıçlar `runs`, ikinci deney `extra` alanında. `reward_blocks` her biri 8.192 kararlık dört eğitim diliminin doğru sayılarını taşır.
