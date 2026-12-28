# T04–06 ve T10 · Bir kaydın içinde iki ayrı soru

**Hangi rakam? Hangi yazı ve hangi ses?** İlk cevabı rakamın Türkçe adıyla, ikincisini geçmişte kaydettiğimiz çiftin sıra numarasıyla ölçüyoruz. Bir rakamın sekiz farklı örneği var. Veri kaynağında bir el yazısına doğal olarak eşlenmiş bir ses yok. Gerçek el yazısını ve gerçek İngilizce rakam sesini aynı rakam içinde biz eşledik. Çiftin sonraki sorguları aynı iki kaynağa gürültü eklenerek kuruldu. Bu düzenek bir kaydın bozulmuş kopyasını tanımayı ölçer. Serbest konuşma, başka bir kişinin aynı sözü söylemesini aynı olay sayma veya yaşam boyu hafıza deneyleri değildir.

## T04 · Öğrenilen ve tasarlanan kısımlar

[deney.py](deney.py) iki sinir ağını sıfırdan kurar. İlkine 64 piksel, ikincisine 130 ses ölçüsü girer. Her biri 64 tanh birimi ve on çıkışla 32 eğitim geçişi yapar. Adam adım oranı 0,005. Türkçe sözcük dizisi, gerçek sınıflar, eğitim bölmeleri ve duyusal alanlar verildi. İki olasılık dizisinin ortalamasında en büyük değer kaydın kavramını belirler. Bu diziliş ve güven eşiği tasarım tercihidir. Özellik çıkarımı ve iz sıkıştırma, ağın eğitimiyle birlikte kendiliğinden ortaya çıkmadı.

| 16 baytlık kayıt | Anlam |
|---|---|
| İlk bayt | Alttaki 4 bit ortak kavram, sonraki 2 bit görsel ve işitsel varlığı, bir bit iki tahminin uzlaşmasını, son bit ortalama en yüksek puanın en az 0,65 olduğunu gösterir. Bu bayrak kalibre edilmiş olasılık değildir. |
| İkinci bayt | Düşük dört bitte görme, yüksek dört bitte işitme ağının kendi tahmini. 15 eksik kanal işaretidir. |
| Sonraki 7 bayt | 56 görsel izdüşümün işareti. |
| Son 7 bayt | 56 ses izdüşümünün işareti. |

Diğer boyutlarda ilk iki bayt sabit, geri kalan iki eşit bölüm. Tek bir olay satırı iki izi bağlı tutar. Adres satırın dosyadaki konumu. Harici kimlik, zaman, kişi, düzeltme geçmişi ve arama dizini eklenmedi. İkinci bayt ve güven bayrakları denetim için saklanıyor. Tekil adres seçiminde gerçek etiket veya kavramı tutturma şartı kullanılmıyor. Bu nedenle adres doğruyken kayıtlı ad yanlış olabilir. Metin girişi yalnız on Türkçe sözcüğü arar.

## T05 · İlk koşul neden başarısız oldu?

İlk grupta her bir duyuda standardize edilmiş girdinin rastgele izdüşümlerini ikili işaretlere çevirdik. Kayıt ve sorgu için aynı işlem yapıldı. Her duyuda ayarlama grubundaki 80 yeni örnekten en fazla ikisi kabul edilsin diye üçüncü en küçük en-yakın mesafenin altına eşik koyduk. İki duyuda da en yakın tek kayıt aynı olmalı. 16 baytta eşikler görsel için 7, ses için 4 bit fark. Düşük değişkenlik gösteren kenar piksellerindeki gürültü büyüdü. Görsel kanal 300/320 kez reddetti. Katı kural 11 adresi doğru buldu, 309 ret verdi. Sekizinde kayıtlı kavram da doğruydu. 4 baytta her iki eşik −1 çıktı. Böyle bir kural bütün sorguları reddeder.

| Boyut | İki ayrı eşik, ortak doğru | Ayrı izlerin uzaklık toplamı, ortak doğru | Tek karışık izdüşüm, ortak doğru |
|---|---:|---:|---:|
| 4 bayt | 0 | 16 | 10 |
| 8 bayt | 1 | 123 | 95 |
| 16 bayt | 8 | 217 | 166 |
| 32 bayt | 38 | 243 | 194 |

Her hücre 320 eski sorgu üzerinden. Son iki yöntem kendi birleşik eşiklerini kullanır. 16 baytlık toplam yöntemi, aynı sınıftan iki farklı eski olayın parçaları birleştirilince 71/320 yanlış kabul verdi. Karışık izdüşümde bu sayı 65. İki ayrı eşikte sıfır ama ret çok yüksek. 64 ve 130 kayan sayının tamamını tutan eşikli denetim 133 doğru adres ve 116 ortak doğru verdi. Bu kontrol bile katı kabul kuralından etkileniyor. [İlk sayımlar](sonuc.json)

## T06 · Bir izden diğerine geçiş

Görüntünün en yakın kayıtlı adresini bulduktan sonra o satırın sesini okuyoruz. O sesle 80 farklı güncel ses adayını yeniden karşılaştırıyoruz. Tersi de geçerli. Sorgu sırası gizleniyor. Doğru adres bilgisini arama algoritmasına vermedik. Karşı denemede, yalnız bağlantıyı gerçek sınıf içinde bir sonraki örneğe taşıdık. İlk 16 baytlık katı görsel sorguda ses hedefi 17/320, sesten görsele 133/320 kez bulundu. Kasıtlı kaydırmada 0 ve 6 kez. İkinci gruptaki yeni yöntemle sonuçlar aşağıdadır.

| T10, her yönde 320 zorunlu seçim | Sağlam | Aynı rakam içinde bağ bozuk | Zor durumda sağlam | Zor durumda bağ bozuk |
|---|---:|---:|---:|---:|
| El yazısından eş sesi seç | 312 | 0 | 126 | 23 |
| Sesten eş yazıyı seç | 306 | 1 | 78 | 22 |

Burada tek kaynağın en iyi adayına ve sonra karşı yönde en iyi adaya bakılıyor. Eşitlik olursa seçim yok. Her aramada doğru eş seçenekler arasında. Sonuçlar yeni olay reddiyle veya eksik duyu sinyalini üretmekle karıştırılmamalı. T10'un kavram ve anı birlikte ölçüsü iki kanalı birden kullanıyor.

## T10 · Hangi değişiklik fark yarattı?

İlk sonuçlardan sonra sekiz izdüşüm yaklaşımını geliştirme ve ilk grupta inceledik. [Ek plan](../T10_PLAN.md) son 160 ses ve ayrı 160 el yazısı puanlanmadan önce yazıldı. Son grup aynı iki konuşmacının başka kayıtlarından oluştu. Eğitim değişmedi.

1. Çok düşük varyanslı görsel pikselleri büyütmek yerine yalnız eğitim ortalamasını çıkardık. Seste başlangıçtaki ölçek korundu. Eğitimden gelen yönlerin ağırlığını kısmen dengeledik. Sıra ile normlama, eğitim ikinci momentinin tekil değer ayrışımı, büyük yönlerin seçilmesi, özdeğerin dördüncü köküne bölme ve dik döndürme yapılıyor. En yüksek özdeğerin %1'i alt sınır. Görsel için 120 bit gerektiğinde 64 yön genişletiliyor. Modelde çarpımlar tek bir matriste birleştiriliyor.
2. Sıkı ayrı eşikleri kaldırdık. Her duyu için ayrı birinci aranıyor. Benzersiz kazananların adresi farklıysa cevap verilmiyor. Tek başına bakıldığında her kanal her zaman bir yakın komşu bulabildiği için yeni bir olayı kesin tanıma güvencesi yok.
3. Kayıtta hâlâ yalnız işaret bitleri var. Sorguda izdüşümün gerçek sayı büyüklüğü geçici olarak kullanılabiliyor. Ölçülen benzerlik, birim uzunluktaki sorgu ile birim uzunluktaki işaret dizisinin iç çarpımıdır. Kuvvetli bileşen daha fazla katkı veriyor. Ek işlem ve geçici bellek gerekir.

| Aynı son grup, 16 bayt | Doğru adres | Adres ve kayıtlı ad | Yeniye hatalı kabul | Yanlış birleşime kabul |
|---|---:|---:|---:|---:|
| Eski katı eşikler | 14 | 14 | 0 | 0 |
| Aynı eski izler, yalnız kazananlar uyuşsun | 193 | 180 | 11 | 10 |
| Dengelenmiş izler, sorguda yalnız işaret | 286 | 273 | 11 | 0 |
| Dengelenmiş izler, sorguda büyüklük | 306 | 291 | 12 | 1 |
| İki puanı eşiksiz topla | 320 | 304 | 320 | 320 |

Her sütunun paydası kendi koşulunda 320. Son satırda yeni kayıtları reddedecek bir denetim yoktur. Bu yöntem, her zaman cevap vermenin maliyetini gösterir. İlk gruptaki 8 sayısını ikinci gruptaki 291'in doğrudan karşılaştırması olarak kullanmıyoruz.

| Boyut | Ortak doğru | Yeniye hatalı kabul | Yanlış birleşime kabul | Zor koşulda ortak doğru |
|---|---:|---:|---:|---:|
| 4 bayt | 21 | 4 | 0 | 3 |
| 8 bayt | 241 | 32 | 3 | 61 |
| 16 bayt | 291 | 12 | 1 | 76 |
| 32 bayt | 298 | 14 | 1 | 97 |

Başlıktaki kavram 76/80 doğru yazıldı. Dört bozma tekrarıyla mümkün en yüksek ortak doğru 304/320. On altı baytta 306 adres doğru, yanlış adres sıfır, ret 14. On beş doğru adresteki kavram hatalı. Soruyu saklanan kavramla cevaplamak 291/320, gürültülü girdinin o anda tahmin ettiği kavramla cevaplamak 279/320 doğru verdi. Tek tek tekrarlarda ortak doğrular 73, 73, 73, 72. 69/80 olay dört tekrarın tamamında doğru. Yeni 80 çiftin altısı en az bir kez yanlış kabul gördü. Bunlar bağımsız 320 farklı olay değildir.

Olağan koşulda yalnız ses yeniyse 36, yalnız görüntü yeniyse 32 yanlış kabul oldu. Girdi gürültüsü 1 ve 30 dB'den 3 ve 15 dB'ye geçtiğinde görüntünün tekil isabeti 320'den 308'e, sesinki 306'dan 87'ye düştü. Bu yüzden ilk çalışılacak darboğaz işitme. [Denetim kodu](kontrol.py) · [Sonuç](kontrol.json)

## Hedefi geçen grubun sınırı

Sonuçlar görüldükten sonra yeni adayı ilk gruba geri uyguladık. 288/320 ortak doğru ve 53/320 yeniye yanlış kabul elde edildi. Son gruptaki 12/320 evrensel bir yanlış tanıma oranı değildir. En iyi ve ikinci aday arasında en az 0,05 puan isteyen ek kural ilk ve son grupta yanlış yeni kabulü 9 ve 3'e indirdi ancak ortak doğrular da 235 ve 247'ye düştü. Bu sonradan seçilen bir duyarlılık ölçümüdür.

Tek işareti ters çevrilmiş 80 × 112 denemede, her iki galeride de 8.960/8.960 kez aynı satır döndü. Eğer bu bir algı hatasıysa doğru davranış, kritik bir gerçek değişiklikse bütün değişiklikler kaçmış demektir. Aynı gözlem iki dünyayı tek başına ayıramaz. Bu bit denetimi fiziksel olarak yeni bir örnek üretmez. [Ek inceleme](son.json)

## Maliyet ve bağımsız okuma

16 baytlık 80 kaydın dosyası 1.280 bayt. T10 için 100.443 baytlık ortak modelle ikisi 101.723 bayt tutar. Bu model ilk çalışmadaki 243.227 baytlık geniş izdüşüm dosyasına ihtiyaç duymadan okunur. Üç bin olayın yalnız sabit alanı 48.000 bayt. Bir milyon olayınki 16 MB. Saniyede bir kayıt günde 1.382.400 bayt, saniyede 30 kayıt günde 41.472.000 bayt. Bunlar hesap, telefon ölçümü değildir. Zaman, kaynak kimliği, ek dizin, unutma, çalışma belleği ve işletim sistemi giderleri eklenir. Arama her sorguda 80 satırı tarıyor. Milyon satırda hız iddiası yoktur.

[Bağımsız okuyucu](../oku.py) küçük model ile saklanan arşivi diskten açar. Örnekte işaretleri float64 olarak açan arama tamponu tek başına 71.680 bayttır. Eğitim verisi veya arşivin doğru etiketleri okuyucuya verilmez. [Bağımsız sayım](sinama.json) hem kolay hem zor ölçüyü doğrular. Kayıtla bir ses dalgası veya fotoğrafın aslı üretilemez.
