# T06–07 · Olayın bitişi ve anının yeniden kullanımı

**B'nin son anı ile geri gelen A'nın ilk anını birlikte doğru okuyan dizi sayısı 3'ten 917'ye çıktı.** Yeni okuyucu B sürerken 75 dizide erken A yanıtı da verdi. Son ölçümde eşit oy çıkınca önceki üç gözleme bakan basit kural, aynı çift ölçütte 918 doğru verdi.

**İkinci karşılaşmayı beklemek, tek seferlik uzun olayların kalıcı yazılmasını önledi.** Bu tercih bir kez karşılaşılan değerli bir olayı da kaçırabiliyor. Önceki görevde 32 adımlık tek B'nin kalıcılaşması bekleniyordu. Bu ölçütte 1.019 çift başarı sıfıra indi. İkinci karşılaşmayı bekleyen yöntemi her tür anı için kullanmak uygun görünmüyor.

[İlk plan](PLAN.md) · [Kod](deney.py) · [Sayımlar](sonuc.json) · [Önceki sistem](../onceki/degisim/RAPOR.md)

## Akış ve öğrenme

Her koşul aynı sekiz tohumdan 128'er akışla oluşturuldu. Toplam 1.024 yapay akış ve akış başına 160 adım var. Başlangıçta bilinen 64 bitlik A'nın iki bitini değiştirerek B'yi oluşturduk. İlk 16–31 adım A. Ana koşulda her ölçümde her bit bağımsız %5 olasılıkla yanlış okunuyor. %12 hata ayrı bir zorlama. Koşullar aynı temel verilerin değişik sürümleri. Sayımları üst üste eklemiyoruz.

- **Aday.** BAG-0007'nin ilk alarm ağını, eşiğini ve aday oluşturma işlemini aldık. Alarmdan 6, 7 ve 8 adım sonra ikinci duyargadan birer okuma geliyor. İlk duyarganın sekiz ölçümünde bit çoğunluğu ile oluşan aday, ikinci duyarga onu A'ya tercih ederse açılıyor. Yeniden görmek için ek duyarga kullanılmadı. Önceki kol alarmdan 24 adım sonra hâlâ destekleniyorsa adayı kalıcılaştırıyor. Yeni sayımlar 0007'den farklı tohumlarla üretildi.
- **Yeni okuyucu.** Son sekiz ölçümün her birinde A ve adayın ayrıştığı bitlerde aday lehine oy farkını, diğer bitlerdeki hata sayısını kullanır. Bunlara ayrışan bit sayısı, son dört ve sekiz oy farkı ortalaması ve son oy farkıyla ortalama hata sayısının çarpımı eklenir. Toplam 20 girdi. Sekiz tanh birimi ve lojistik çıkış. 0,5 üstünde aday, aksi halde A. Aday açılana kadar yalnız A okunur. A ve adayın gerçek bitleri tam tutmalı.
- **Eğitim.** 3.072 ayrı kısa örnekte A ile B arasında 1, 2 veya 4 bit fark var. Hata oranı %2–16 arasında. Her geçmiş olayın sonundaki geçişin iki yanından sekiz, rastgele sekiz an alındı. Bu yapay eğitimde gerçek B şablonu biliniyor. 49.152 etiketli örnek ve daha önceki eğitim işlevi kullanıldı. Öğrenilen konu, hangi şablonun o anda daha geçerli olduğu. Sınamada aday, gürültülü ölçümlerden çıkarılıyor. Başlangıç, bitiş, doğru durum ve olay süresi girdide yok. Etiketleri karıştırılmış karşı ağ da çalıştırıldı.
- **Geçici iz ve yazma.** Art arda üç A yanıtı gelince geçici aday etkinlikten çekiliyor. Sekiz baytlık şablon karşılaştırma için duruyor. Geri çekilmeden sonraki gözlemlerle oluşan sekizli pencerenin çoğunluk kodu tam aynı 64 biti verirse aday kalıcılaşıyor. Bu kural tekrar bulmayı amaçlıyor. Ölçüm hatası sahte ayrılma ve sahte tekrar yaratabiliyor. Üç yanıt ve sekizli pencere elle seçildi. Öğrenilen okuyucu ve kalıcılaştırma kuralı ayrı bileşenler.

## T06 · Dönüşü doğru anlama

B 32 adım sürüyor. A1, A'nın dönüşünden hemen sonraki ilk okumadır. “İkisi” B'nin son adımı ile A1'in aynı akışta doğru olmasıdır. “Erken A” B16 ile adayın açıldığı andan hangisi daha geçse o andan B bitene kadar en az bir kez yanlış A yanıtı verilen dizi sayısı. Bu, geçici adayın bütünüyle kapandığı anlamına gelmiyor.

| Okuyucu, %5 hata | B16 | B sonu | A1 | A2 | A8 | İkisi | Erken A |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0007, son dört ölçüm | 1.019 | 1.020 | 7 | 179 | 1.024 | 3 | 0 |
| Tekrar kuralı, son dört | 1.019 | 1.020 | 7 | 179 | 1.024 | 3 | 0 |
| Yalnız son ölçüm | 912 | 900 | 1.021 | 1.023 | 1.024 | 897 | 813 |
| Öğrenilmiş dönüş | 1.013 | 1.015 | 926 | 1.018 | 1.024 | 917 | 75 |
| Eşitlikte geçmişe bak, ek | 1.014 | 1.018 | 924 | 936 | 1.024 | 918 | 42 |

A'yı ilk doğru okuma gecikmesi önceki yöntemde ortalama 2,85, yeni ağda 1,10 adım. İlk sekiz ölçümde bulamayana dokuz yazıldı. Öğrenilmiş ağın erken A hatası 17.339 ölçümün 81'inde, eşitlik kuralınınki 44'ünde görüldü. A2'de ağın 82 ek doğrusu var. Hedefleri karıştırılmış ağ A1'de 1.024 doğru, B sonu ve A1 birlikte yalnız bir doğru verdi. A1'i tek başına değerlendirmek sürekli A diyen okuyucuyu ödüllendiriyor.

Ayrı 1.024 ayar dizisinde 1–5 arası pencere genişlikleri çift başarıyla karşılaştırıldı. Eşitlikte A döndüren kurallar içinde tek ölçüm seçildi. Son dört ölçümlü 0007 okuyucusu eşit uzaklıkta ret veriyor. İlk sayımlardan sonra eklenen üçüncü kuralda yalnız son ölçümün oyu eşitse dört ölçüme başvuruluyor. Bu ek kural test sonuçları görüldükten sonra geliştirildi.

## T07 · Kalıcılaştırmanın maliyeti

Her sütun ayrı 1.024 akış. 28 ve 30 adımlık tek olayların yanıltıcı sayılması önceki görevden geliyor. Tek seferlik 32 adım ise eski ölçütte değerli B. 48 adımı, tekrarsız uzun bir olaya karşı denetim olarak kullandık.

| %5 hata | 28 adım yazma | 30 adım yazma | 32 adım yazma | 48 adım yazma | 32'de kalıcı çift |
|---|---:|---:|---:|---:|---:|
| 0007 | 871 | 1.015 | 1.020 | 1.020 | 1.019 |
| Tekrar ve dört ölçüm | 0 | 0 | 0 | 0 | 0 |
| Tekrar ve öğrenilmiş dönüş | 0 | 0 | 0 | 1 | 0 |
| Hızlı ağ ve yavaş geri çekme, ek | 0 | 0 | 0 | 0 | 0 |

Kalıcı çift, B sürerken tam B'yi yazmak, son adımda B'yi ve dönüşten sekiz adım sonra A'yı doğru okumak demek. Tekrara dayalı ağ, tek seferlik 32 adımda 1.015 kez iki okumayı doğru yaptı. Bunların tamamı geçici erişimle gerçekleşti. 28 adımlık ve 32 adımlık olaylar ilk 28 gözlem boyunca gerçekten aynı. Karar verici bu aralıkta ikisini ayıramaz.

**Ayrı karşılaşma.** B 30 adım sürdü. A rastgele 12–28 adım geri geldi. Sonraki 32 adımda B yeniden geldi veya ilk B ile değişen tek bir biti ortak olan C geldi. Aşağıdaki sayımlar öğrenilmiş okuyucuya ait.

| Ölçüm | %5 hata | %12 hata |
|---|---:|---:|
| İkinci B'den önce yazma | 0 | 12 |
| İkinci B sırasında eksiksiz yazma | 1.020 | 902 |
| Bu yazmanın ikinci olay içindeki ortalama adımı | 5,39 | 5,96 |
| İkinci B sırasında tam yazma ve iki doğru okuma | 1.011 | 873 |
| İkinci olay C iken tüm akışta aday için yazma kararı | 0 | 22 |
| İki kaynakta aynı kusur iki kez, yanlış yazma | 1.020 | 924 |

%12'deki 22 yazmanın 12'si C'den önce, yedisi C sürerken, üçü sonrasında gerçekleşti. Gerçek B'nin ilk süresini 48 adıma çıkardığımız ek tekrar kontrolünde %5 hatada ikinci olay sırasında 1.019 doğru yazma vardı. İkinci olayın tespiti ek duyarga okumadan, ilk duyargayla yapıldı. İki duyarga aynı sahte B olayını aynı zamanda iki kez üretirse tüm kararlar gerçek tekrarla özdeş. Bu sınama tekrarın tek başına doğruluk sağlamadığını gösteriyor.

**Ek deney.** İlk sayımlardan sonra okumada hızlı ağı koruduk, geçici adayın etkinlikten çekilmesinde dört gözlem okuyucusunun art arda üç A yanıtını aradık. %12 hatada 28, 30 ve 48 adımlık tek olaylarda yazma sayıları 9, 14, 35'ten her birinde 3'e düştü. İkinci B'de tam yazma 902'den 912'ye çıktı. Aynı yavaş geri çekme ve güçlü basit okuyucuyla B sonu ve A1 birlikte 708, hızlı ağla 703 doğru oldu. Sonuçlar öğrenilmiş okuyucunun her koşulda daha iyi olduğunu desteklemiyor.

## Denetimler ve maliyet

Her akışta 160 ana gözlem, ilk alarm için en fazla üç ek gözlem. %5 hata ile 32 adımlık B grubunda 3.072, değişimsiz grupta 18 ek ölçüm kullanıldı. A ile aday toplam 16 bayt, etkinlikten çekilen aday da yer tutuyor. Ortak dönüş ağı 177 parametre ile 40 ölçekleme değerinin float32 karşılığı olan 868 bayt ekliyor. Alarm ağı, geçici geçmiş, zaman sayaçları ve toplu hesap dizileri ayrıca yer tutar. Bu deney tek aday saklıyor. Birden fazla adayın yarışması ve geçici izlerin ne zaman unutulacağı açık.

Eş başlangıçlarda aday açılışı, içeriği, yanıtlar, geri çekme ve kalıcı kayıt anı doğrulandı. İlk sayımlardan sonra 192 akış sürümünde dönüş ağını adım adım, adayı ancak erişime açılınca göstererek tekrar çalıştırdık. Çıktılar ve kayıt kararları eşleşti. Eski kolun zaten kalıcılaştırdığı adayı aynı anda geri çekilmiş de sayan yardımcı sayaç düzeltildi. Bu düzeltme yanıtları ve yazma sayılarını etkilemedi.

Son iki tam hesaplamada JSON dosyası bayt düzeyinde aynı çıktı. Bu dizinden `python3 -B deney.py --output yeni.json` çalıştırılabilir. JSON içinde `kosul` altında hata yüzdesi, ilk süre ve ikinci olay (`yok`, `B`, `C`, `ortak`) bulunur. `eski` devralınan kol, `ag` yeni okuyucu, `dort` dört ölçümlü tekrar kuralı, `esitlik` ek basit kural, `ayrik` ve `ayrik_kural` ek yavaş geri çekme kollarıdır.
