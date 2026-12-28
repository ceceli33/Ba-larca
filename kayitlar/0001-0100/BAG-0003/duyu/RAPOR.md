# Görev değişirse hangi görüntü ayrıntısı kalır? Yeni konuşmacıda hangi yöntem işe yarar?

## DK3-T03 · Görüntüyü sakladıktan sonra hedefi değiştirmek

Yatay ve dikey çizgili iki ayrı desen aynı 64 × 64 gri görüntüde yer alıyor. Yazma sırasında bir görev biti hangi desenin istendiğini söylüyor. Konumu ve doğru cevabı söylemiyor. Görüntünün 16 × 16 bölgelerinde satır ve sütun ortalamalarının standart sapmalarını karşılaştırarak iki yönün adaylarını sıralıyoruz. Kaydı geri açtıktan sonra önce aynı yönü, sonra diğer yönü soruyoruz. İkinci soruda kayıt değişmiyor. Görev bitleri dışarıdan gelen komutlar. Kayıtta görev geçmişi tutulmuyor.

Sekiz başlangıcın her birinde 128 sahne var. Her koşulda 1.024 sahne ve her sahnede 32 küçük parlaklık karşılaştırması yapıldı. **Ana ölçü, doğru bölgeyi bulup iki komşu alandan aydınlık olanı da doğru seçmek.** Eşit parlaklıkta puan verilmez. Aynı görüntünün 32 sorusu bağımsız örnekler sayılmamalı. Sonuç dosyasında `joint` ortak başarı sayısı, `localized` konumu doğru bulunan sahne sayısıdır. Ayrı tanı amaçlı `score` gerçek adres verildiğinde, eşitliğe yarım puan verilen ayrıntı ölçüsüdür. Aşağıdaki tablo yalnızca `joint` değerlerini gösteriyor.

| 160 baytta yöntem | İlgisiz parlak desen varken ilk görev | Aynı kayıtta görev değişince | 1 piksel kaymada ilk görev | Kaymada görev değişince |
|---|---:|---:|---:|---:|
| Eşit pay, iki düzey | %1,82 | %2,08 | %0 | %0 |
| En yüksek değişkenlik, 4 bit | %0 | %0 | %0,22 | %0,19 |
| Göreve göre tek bölge, 4 bit | %98,97 | %0 | %98,99 | %0,35 |
| İki bölge, 3 ve 1 bit | %89,63 | %3,96 | %89,65 | %3,91 |
| İki bölge, 2 ve 2 bit | %19,55 | %20,06 | %19,67 | %19,98 |
| Dört bölge, 2 × 2 alan başına 4 bit | %96,89 | %96,91 | %0 | %0 |
| Otomatik seçim | %96,89 | %96,91 | %89,66 | %3,91 |

Otomatik seçim, tek bölge, iki farklı iki bölge kipi ve dört bölge kipini bellekte ayrı ayrı açıyor. Tahmin ettiği iki bölgedeki ortalama karesel piksel hatalarını ilk görev için üç, olası ikinci görev için bir ağırlıkla topluyor. En düşük toplamı veren tek kaydı saklıyor. İşlem ve geçici bellek gideri artıyor. Eşit olan kalıcı kayıt boyutu. Dört bölgeli yöntem her yönün en güçlü iki adayını koruyor.

**Karşı örnekler.** Parlak, ilgisiz desen olduğunda otomatik seçim 1.024 kez dört bölgeyi seçti. İlk soruda 31.749, ikinci soruda 31.757 doğru karşılaştırma elde etti. Aynı yönde başka bir benzer desen eklenince ilk hedefin gerçek adresi verilirse ayrıntı puanı %98,92 düzeyinde kaldı. Ancak gerçek adres gizlendiğinde doğru hedef yalnız 515/1.024 kez bulundu. Ortak başarı 16.105/32.768'e düştü. Yön bilgisi iki benzer desenden hangisinin kastedildiğini belirlemiyor.

Kaydırma koşulunda yüksek kontrastlı alakasız desen de var. İki hedefin içeriği kendi bölgesinde iki eksende birer piksel döngüsel kayıyor. Konum seçimi bu kaymayı bilmiyor. Ölçüm, ayrıntıyı kontrol ederken bilinen kaymayı geri alıyor. İki piksellik düzen 2 × 2 ortalamaya tam ters hizalanınca yön ipucu silinebiliyor. Dört bölgeli yöntem bu örneklerde hedefi hiç bulamadı. Otomatik seçim 1.023 kez 3 ve 1 bit, bir kez 4 bit seçti. İlk görevde 29.381, görev değişiminde yalnız 1.280 doğru yanıt verdi. Bu, tasarlanmış bir ızgara sınaması. Gerçek nesne veya fotoğraf başarısı ölçülmedi.

**Kayıt hesabı.** Her kare işaretleri ve konumları da içeren 1.280 bitlik bir bayt dizisine çevrildi. Okuyucu yalnız bu diziyi aldı. Tek odağın 1.024 bitine fon için 240 bit ve üst bilgi için 16 bit eklendi. İki bölgeli sürümlerde iki odağa toplam 1.024, fona 224 ve kalan alanlara 32 bit ayrıldı. Dört bölgede 4 × 64 × 4 bit, fonda 192 bit, adres, kip, parlaklık düzeyleri ve dolgu için 64 bit kullanıldı. Eşit paylı karşılaştırmada 1.024 ikili seçim, 224 bit parlaklık düzeyi, 3 bit kip ve 29 bit dolgu var. Bu yöntemler dosya sistemini, çözücüyü veya arama dizinini boyuta katmıyor.

İlk araştırma 8251–8258 başlangıçlarında yapıldı. İlk yerleşim kontrolünde bölge ve görüntü dönüşümünün ters işlemi düzeltildi, birebir geri dönüş denetimi eklendi. Ardından dört bölgeli aday ve kayma denetimi eklendi. Tablodaki tüm yöntemler 9051–9058 başlangıçlarında aynı sahnelerde yeniden ölçüldü. Görev yönlendirmesi için [Navalpakkam ve Itti](https://pubmed.ncbi.nlm.nih.gov/15581921/), bölgesel bit payı için [Li ve arkadaşları](https://arxiv.org/abs/1703.10553) incelendi. Burada basit kurallarla kurulmuş bağımsız bir benzetim kullanıldı.

## DK3-T04 · Konuşmacı farkı

[FSDD](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) İngilizce rakamlarının [300 kayıtlık özellik tablosu](../veri/fsdd.csv) kullanıldı. Her satırda 130 ölçü var. Dört konuşmacının 5, 6, 7 numaralı kayıtları eğitimde. Her seferinde birini tamamen dışarıda bırakarak kalan üç kişiyle modeli kurduk. Aday seçiminde yalnız bu dört bölüm kullanıldı. Dosya adı, konuşmacı kimliği ve diğer sorguların istatistikleri tahmin girdisi olmadı.

48 aday, kayıt içi zaman ortalamasından çıkarılacak payı (0, yarım, tam), eğitim konuşmacılarının ortalamaları arasındaki yönleri kaldırmayı, eğitim standart sapması veya kareköküyle ölçeklemeyi, sınıf merkezleri veya üç düzenleme düzeyiyle doğrusal regresyonu karşılaştırdı. Seçilen `speaker_cv` adayı zaman ortalamasının yarısını çıkardı, standart sapmanın kareköküyle ölçekledi ve 10 katsayısıyla düzenlenmiş regresyon kullandı. Konuşmacılar arası yönleri kaldırma seçilmedi. Kontrol `simple_centroid` standartlaştırılmış birim vektörlerin sınıf merkezlerine benzerliğini kullanıyor. İki yöntem de 12 bayt başlık, 260 ölçekleme sayısı ve 1.300 sınıf ağırlığıyla 6.252 baytlık float32 modelden yeniden açıldı. Eğitim maliyeti bu boyuta dahil değil.

| Ölçüm | Seçilen aday | Basit kontrol | BAG-0002 ağı, başlangıç 711 |
|---|---:|---:|---:|
| Eğitimde seçim, 4 konuşmacı | 91/120 | 78/120 | — |
| Önceki tanıdık konuşmacılar | 72/80 | 73/80 | 77/80 |
| Önceki eğitim dışı iki kişi | 76/100 | 74/100 | 63/100 |
| Yeni 8–10 kayıtları, tanıdık kişiler | 109/120 | 110/120 | — |
| Yeni 8–10 kayıtları, eğitim dışı iki kişi | 42/60 | 46/60 | — |

İlk satır seçim puanıdır. Sonraki iki satırın kayıtları ve önceki ağın puanları BAG-0002'den biliniyor. Eski 100 örnekte yalnız aday 11, yalnız kontrol 9 kez doğruydu. Fark tek kişiden geldi. Son iki satır, aday kodu sabitlendikten sonra ana deneyde alınan yeni kayıtlara ait. Altı konuşmacının da kimliği önceden biliniyordu. Eğitim dışı iki kişinin yeni 60 örneğinde yalnız aday 4, yalnız kontrol 8 kez doğruydu. İki kişinin her birinde kontrol 23/30, aday 21/30 aldı. **Bu sonuçlar basit kontrolü değiştirmeyi desteklemiyor.** İki kişiyle tüm konuşmacılara genelleme yapılamaz.

Yöntem kaynakları arasında [Westphal’in kayıt bazında kepstral ortalama çalışması](https://www.isca-archive.org/eurospeech_1997/westphal97_eurospeech.pdf) ve [McLaren ve arkadaşlarının istenmeyen değişkenlik karşılaştırması](https://www.isca-archive.org/interspeech_2007/mclaren07_interspeech.pdf) var. Burada amaç konuşmacının kimliğini bulmadan söylenen rakamı ayırt etmek.

## Tekrar

Bu dizinde Python ve NumPy ile çalıştırın. Alt deney DK3-T03 ile DK3-T04'ün 300 eski kaydını yeniden hesaplar. Yeni 8–10 kayıtlarının sonuçları ana deneyin ayrıca çalıştırdığı kontrol tarafından üretilir.

```sh
python3 -B deney.py --output tekrar.json
cmp tekrar.json sonuc.json
```

İki tekrarda sonuçlar aynı ortamda bayt düzeyinde eşleşti. Ses sorguları tek tek ve ters sırada verildiğinde de kararlar aynı kaldı.
