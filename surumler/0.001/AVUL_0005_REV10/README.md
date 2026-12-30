# Bağlarca ile bağlamı hatırlama ve bağlantı seçimi

**Mustafa Akbaş · AkbasCore AI**  
Dibekgoz · AVUL 0.005 REV10 · Bağlarca 0.001 · 30 Aralık 2026 · **Araştırma ve geliştirme sürüyor**

[Önceki mimari](../AVUL_0004_REV2/) · [Sayısal hesaplar](HESAP.md) · [Dibekgoz deney kodu](https://github.com/ceceli33/Dibekgoz/tree/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005) · [Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/AVUL_0005_REV10.ipynb) · [Deney planı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/PLAN.md) · [Lisans](../../../LICENSE.md)

## Aynı öğrenci aynı soruya neden önce 8, sonra 10 dedi?

K07 iki ayrı görsel örnek grubu gördü. Her grubun başında, o grubu daha sonra bulmasına yarayan dört resim vardı. Sonra üç ses kaydı dinledi. Kayıtlarda sırasıyla **9, 8 ve 9 ses olayı** vardı.

İki denemede de önceki resimler, sesli soru, seçenekler ve ağın ağırlıkları aynıydı. Yalnızca son anda gösterilen dört resim değişti. İlk ipucu birinci örnek grubunu, ikinci ipucu ikinci grubu çağırdı. Ağın tahmini ilkinde sekiz, ikincisinde on ses olayı içeren kayda en yakın çıktı.

![Aynı sesli sorgu, iki ipucu ve çağrılan görsel örnekler. İlkinde 8, ikincisinde 10, ipucu kaldırılınca her ikisinde 9.](ikiz.svg)

**Kendiniz deneyin.** [K07.html dosyasını açın](K07.html), GitHub’daki indirme düğmesiyle kaydedip tarayıcıda açın. İpucu 1, İpucu 2 ve İpucusuz seçeneklerini sırayla deneyin. Ardından yalnız kökü çalıştıran ölçümleri seçin. Dosya altı kayıtlı hesaplamayı çevrimdışı gösterir. [İzleme programı](izle.py) bu hesaplamaları yeniden üretilmiş ağırlıklardan yapar.

**Neden bu örnek?** Önceki denemede K07, 19. alanda onarım barajını kaçırmıştı. REV10’un yeni A havuzunda bu alanda 239/256 doğru verdi ve ilk 223 hatanın 210’unu düzeltti. Burada aynı öğrencinin bağlamı ayırt etme sınavındaki ilk ikizi inceleniyor. İki kararın nasıl oluştuğunu görmek için bu öğrenciyi seçtik. Bütün öğrencilerin başarısı ayrıca ölçüldü.

> İpucu kaldırıldığında iki panonun payı eşitleniyor. Tahmin iki soruda da 9 oluyor. Öte yandan yalnız kök, doğru ipuçlarıyla 8 ve 10’u zaten buluyor. Bu ikiz, bağlamın etkisini gösteriyor. Ek bağlantıların katkısını ayırmak için aşağıdaki toplu karşılaştırmalar gerekiyor.

## 1. Önceki mimarinin üzerine ne eklendi?

**Bağlarca 0.001** duyu paketinin biçimini, **AVUL 0.005 REV10** bu paketlerden öğrenen modelin aşamasını ve revizyonunu belirtir. 0.004 REV2’den alınan ortak dönüşüm ve ilk on beceri ayrı bir kolda sürüyor. 0.005 üç girdili ilişkileri çözmek için ikinci bir kol ekliyor. REV10 bu kolun kullanacağı ek bağlantıları her öğrenci için kendi eğitim deneyimlerinden seçiyor.

| Bileşen | [0.004 REV2](../AVUL_0004_REV2/) | 0.005 REV10 |
|---|---|---|
| Duyu biçimi | 28 baytlık paket | Aynı biçim ve aynı kodlayıcılar |
| Ortak gösterim | Görüntü ve sesi aynı eksene taşıyan CCA | Aynı öğrenilmiş dönüşüm iki kola da hizmet ediyor |
| Örnek satırı | İki girdi ve bir sonuç | Yeni kolda üç girdi ve bir sonuç |
| Bellek | Beş örneğe kadar 16 kanallı kapılı bellek | Yeni kolda birden çok panoyu tutup ipucuyla çağırma |
| Bağlantılar | Eski ilişki ağının sabit yapısı | Donmuş kök, korunan bloklar ve eğitimde seçilen ekler |
| Değerlendirme | 12 başlangıç, 10 alan | İlk 10 ortak alan ve 7 × 12 ağın sınandığı 10 yeni alan |

![Görüntü ve sesin ortak dönüşümünden sonra 0.004 ve 0.005 kollarına ayrılan veri akışı. İki kolun çıktısını dışarıdaki puanlayıcı değerlendirir.](mimari.svg)

Bir **öğrenci** belirli bir eğitim geçmişine sahip ağdır. **Pano**, bir ilişkiyi gösteren örnek satırlarıdır. **Blok**, kendi ağırlıklarıyla birden fazla hesap yolu üreten küçük bir ağdır. **Yol**, o blok içinde üç girdinin hangi sırada, hangi iki öğrenilmiş hücreyle birleştirildiğidir. Blok sayısı ile 28 baytlık paket sayısı farklı büyüklüklerdir.

Girdinin yapısına göre değerlendirme kodu ilgili kolu çağırır. İlk iki alanda duyu yönü doğrudan aktarılır. 3–10. alanlarda beş örnek ve iki sorgu yönünden oluşan 17 × 2 girdi, 4.882 parametreli eski kapılı ağa gider. 11–20. alanlarda yeni ilişki ağı çalışır. Eski becerilerin korunması ayrı kolun değişmeden çalıştığını gösterir. Hangi kolun çağrılacağı bu deneyde öğrenilmedi.

## 2. Resim ve ses nasıl aynı sorunun parçası oluyor?

Her pakette 12 görsel ve 16 işitsel bayt, her baytta iki dört bitlik değer bulunur. Tek duyulu kayıtta boş bölüm onaltılık `88` ile doldurulur. Bir resim 85 paket, bir ses kaydı 33 paket kullanır.

| İşlem | Görüntü | Ses |
|---|---|---|
| Ham gözlem | 80 × 80 RGB | 1 saniye, 8 kHz mono |
| Toplam paket yükü | 2.380 bayt | 924 bayt |
| Fiilen okunan bölüm | Her paketin 0–7. baytları | 1–32 numaralı paketlerin 12–27. baytları |
| Açılan gösterim | 32 × 32 göreli parlaklık | 128 zaman dilimi × 8 bant |
| Özellik sayısı | 1.576 | 1.652 |
| Ortak boyut | İki bileşenli birim yön | İki bileşenli birim yön |

Kanonik korelasyon analizi (CCA), 4.608 eşlenmiş görüntü ve ses kaydı üzerinden her duyu için ayrı bir ağırlık vektörü öğrenir. Bu ağırlıklar ilişki sınavlarında sabittir. Örneğin yukarıdaki ilk ses, ortak eksende yaklaşık 0,813494 değerini ve **(0,631057, 0,775736)** yönünü verir. İkinci dokuz sesli kayıt farklı bir kayıttır ve **(0,572195, 0,820118)** yönünü verir. Ağın girdisinde “9” etiketi bulunmaz.

[İlk paketten ağırlıklı toplama](HESAP.md) · [Görüntü kodlayıcısı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.004/taban/gorsel.py) · [Ses kodlayıcısı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.004/taban/ses4.py) · [Ortak eksen](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.004/src/ortak42.py) · [Yeni gözlem üretimi](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/senses.py)

## 3. İki geçmiş nasıl ayrı tutuluyor?

Bir örnek satırında üç girdi yönü ve gözlenen sonuç yönü vardır. Dört yön, sekiz sayıdır. Beş satır için ayrılmış pano **5 × 8** biçimindedir. Boş satırlar sıfırdır. Sorguda yalnız üç girdi yönü, toplam altı sayı vardır. Ağın ürettiği yanıt iki sayılık tek bir yöndür.

| Alan | Görünür geçmiş | Sınanan ayrım |
|---|---|---|
| 11–12 | 1 pano, 5 örnek | Bilinen kural ailelerinin yeni örnekleri |
| 13–16 | 1 pano, 5 veya 3 örnek | Eğitim dışında bırakılmış bileşimler ve duyular arası aktarım |
| 17 | 2 pano | Aynı geçmişteki iki ilişkiden ilgili olanı çağırma |
| 18 | 38 pano | İlk altı konumdaki hedefi en az 32 ara görevden sonra bulma |
| 19 | 1 pano | Yanıltıcı ilk gözlemden sonra üç tutarlı örnekle düzeltme |
| 20 | 38 pano | İki bağlam, yanıltıcı gözlem, gecikme ve duyu değişimi |

Her pano dört görselden türeyen sekiz bileşenli bir işaretle saklanabilir. Sorgu ipucunda aynı miktarlar başka görüntülerle gösterilir. Ağ ipucuyla pano işaretlerinin kosinüs benzerliğini karşılaştırır. En yakın pano çağrılır. Eşit en yüksek skorda ilgili panoların ortalaması kullanılır. Sıfır ipucunda tüm panolar eşit pay alır.

K07’nin ilk ikizinde ipuçları ile pano işaretleri arasındaki gerçek benzerlikler şöyledir.

| Son ipucu | Pano 1 | Pano 2 | Çağrılan örneklerden okunan ilişki | En yakın ses |
|---|---:|---:|---|---:|
| 2, 5, 4, 9 | **0,999551** | 0,651669 | İlk ve üçüncünün mutlak farkına ikinciyi ekle | 8 |
| 2, 5, 12, 5 | 0,686312 | **0,998791** | İlk ve üçüncünün toplamından ikinciyi çıkar, mutlak değeri al | 10 |
| İpucu yok | %50 pay | %50 pay | İki panonun yönleri ortalanır | 9 |

Bu işlemler okuyucunun örnekler arasındaki ilişkiyi görmesi içindir. Kural kimliği ağa gönderilmez. Kod, görünür geçmişi tutup tarar. Ara görevleri yanıtlarken bu yanıtları sonraki girdiye eklemez. Buradaki gecikmeli hatırlama, bütün geçmişin tek bir sabit boyutlu duruma sıkıştırıldığı anlamına gelmez.

[Bağlam üretimi](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/world.py#L150) · [İpucu karşılaştırması](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/recall.py#L11) · [Ara görev akışı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/pipeline.py#L206)

## 4. Hangi bağlantıların kullanılacağına nasıl karar veriliyor?

**Eğitimde** aynı gözlemin bir satırı gizlenir. Ağ, kalan örnekler ve gizlenen satırın üç girdisinden eksik sonucu tahmin eder. Hangi blokların yararlı olduğu, sonradan açılan gerçek gözlemle ölçülür. Kök ve korunan bloklar her durumda saklanır. Seçilmeyen ekler uyutulur ve doğrulama için saklanır.

![K07’de 16.384 eğitim panosu, ortak hata arama, 20 bağlantı adayının elenmesi ve 5 ile 8 numaralı eklerin sabitlenmesi.](secim.svg)

**K07’nin izlediği sıra**

1. **Ortak hatayı bulma.** Kök ile 4, 5 ve 6 numaralı bloklar 8.192 panodan 690’ında benzer yönde birlikte yanıldı. Aynı panolarda başka bir satır gizlendiğinde bu durum 151 panoda tekrarlandı.
2. **İki ayrı eğitim.** Blok 8 bu 151 panoyu dörder kez fazladan gördü. Kontrol bloğu 9 aynı sayıda rastgele seçilmiş panoyu aynı ek sıklıkta gördü. İki blok aynı başlangıç ve 1.600 güncelleme kullandı. Blok 9 ana seçime girmedi.
3. **Adayları karşılaştırma.** Ayrı 4.096 panoda 20 kümeden 15’i kayıp koşullarını sağladı. Yalnız iki küme en iyi kayba yeterince yakındı. Kök + 5 + 8 toplam 2.984 bayt, kök + 5 + 6 + 8 toplam 3.960 bayttı. Küçük küme seçildi.
4. **Kararı sınama.** Son 4.096 panoda kayıp 0,767518’den 0,740525’e indi. İki, üç ve dört görünür örnekli dilimlerin her birinde iyileşme görüldü. Bu aşama yalnızca seçimi koruyabilir veya ekleri kapatabilir.

Tüm 84 ağda 10 öğrenci ek açmadı, 45 öğrenci bir, 23 öğrenci iki, 4 öğrenci üç, 2 öğrenci altı ek açtı. Son kontrol üç ağda ekleri kapattı. Odaklı blok 8, 23 ağın seçiminde kaldı. **Sınav boyunca eklerin kimliği sabittir.** Girdiye göre çağrılan pano ve blokların oy ağırlıkları değişir.

[Önceki blokların eğitim geçmişi](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/model_source.py#L40) · [Ortak hata ölçümü](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/brain10.py#L15) · [Aday kümesi ve iç seçim](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/brain10.py#L59) · [Sınavdan önce sabitleme](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/pipeline.py#L120)

## 5. Blokların içinden tek yanıt nasıl çıkıyor?

Her blok önce üç girdiden ikisini işler, ara sonucu üçüncüyle birleştirir. Hangi ikilinin önce işleneceği için üç olasılık vardır. Her aşamada aynı öğrenilmiş hücreler kullanılır. Örnek sonuçlarına en iyi uyan sekiz yol blokta kalır. Tüm etkin blokların tahminleri aynı açısal uzayda birleştirilir.

![K07 örneği. Kök 192, blok 5 ve 8 ayrı ayrı 108 yol üretir. Blok başına sekiz yol ve ortak ön tahmin 25 oy oluşturur.](blok.svg)

K07’de kök 8, iki ek blok 6’şar hücre taşır. 192 + 108 + 108 = **408 olası hesap yolu** değerlendirilir. Bunların 24’ü ve kökün ön tahmini son birleşime girer. Bu hesapta 25 oy vardır. Dış puanlayıcının dört ses seçeneği ağın hesap yollarına dahil değildir.

| İpucu | Kök payı | Blok 5 | Blok 8 | Ağın son yönü |
|---|---:|---:|---:|---|
| Birinci | %32,58 | %34,88 | %32,54 | (0,538371, 0,842708) |
| İkinci | %35,31 | %32,98 | %31,71 | (0,688851, 0,724903) |

Paylar, örneklerle uyumun oy ağırlıklarına nasıl çevrildiğini gösterir. Bir bloğun doğruluk olasılığını veya tek başına sağladığı katkıyı ölçmez. [Ağırlıklar, hata hesabı ve 25 oyun tam denklemleri](HESAP.md) bu iki tahminin sayısal izini verir.

## 6. Mimari hangi koşullarda başarılı oldu?

Ana ölçümde **84 ağın tamamı iki havuzda da yirmi alanın koşullarını geçti.** Aynı ağların ek iki havuzdaki geçişi de 84/84. İlk on alanda 61.440 eski kararın tamamı korundu. Bu kararların 58.851’i doğru, 2.589’u yanlıştı. Yeni alan sonuçları aşağıda ayrı sayıldı.

| Aynı A ve B sorularında yöntem | Geçen ağ | Yeni 10 alanda doğru / 430.080 | Etkin dizi baytı |
|---|---:|---:|---:|
| Donmuş başlangıç | 76/84 | 394.692 | 92.412 |
| Önceki seçim ve önceki okuma | 84/84 | 405.679 | 390.236 |
| Sabit ikili ve önceki okuma | 84/84 | 406.005 | 260.180 |
| **REV10 seçimi ve REV10 okuması** | **84/84** | **401.453** | **203.340** |
| REV10 seçimi ve önceki okuma | 84/84 | 406.169 | 203.340 |
| Seçimden blok 8 çıkarıldığında | 83/84 | 401.335 | 184.204 |
| Blok 8 yerine rastgele tekrar gören blok 9 | 84/84 | 401.365 | 203.340 |

**Bağlantı seçimi ile okuma yöntemini ayırmak gerekiyor.** Aynı bağlantı kümesini önceki yöntemle okumak 4.716 ek doğru verdi. Bu karşılaştırmayı ana sonuca taşımadık. Kayıp, en azından bu sorularda, seçilmiş bağlantılardan son yönün nasıl çıkarıldığıyla da ilişkili. Araştırma burada sürüyor.

Sabit ikiliye göre etkin diziler %21,85 küçüldü. 2.365 yanlış düzeldi, 6.917 doğru bozuldu. Net fark −4.552 doğru, yaklaşık −1,06 yüzde puandır. Aynı sıradaki yedi grup aynı soruları gördüğü için 12 sıra üzerinden yapılan eşleştirilmiş yeniden örneklemede %95 aralık −1,15 ile −0,97 yüzde puandır. Genel üstünlük koşulu sağlanmadı. Bayt hesabı ortak dönüştürücüyü, ayrı eski kolu, uyuyan blokları ve çalışma belleğini dışarıda tutar.

**Bağlam kontrolü.** A ve B’de 17, 18 ve 20. alanlarda aynı 129.024 kararın 118.585’i normal çağırmayla, 39.399’u ipucu kaldırıldığında doğru çıktı. Sonradan eklenen yalnız son panoyu kullanma denetiminde 44.169 doğru elde edildi. Bu üç koşul aynı görsel geçmişi farklı kullanmanın etkisini ölçer.

**Ek ve tarihsel denetim.** C ve D’de 402.530/430.080 doğru ölçüldü. Önceki dört 0.005 havuzunda geriye dönük sonuç 83/84 kaldı. U07 ilk tarihsel havuzda son doğruluk koşulunu sağladı. İlk 233 hatanın 184’ünü düzeltti, 187 gerekiyordu. Bu tarihsel sınama ilk on becerinin birebir korunmasından ayrı raporlanır.

[20 alan ve en düşük değerler](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/ALANLAR.csv) · [11 karşılaştırma](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/ANA_SONUCLAR.csv) · [Eşleştirilmiş istatistikler](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/kayit/ozet.json) · [100 adım](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/kayit/turlar.json) · [Sonradan yapılan bellek kontrolleri](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/kayit/ek_tani.json)

## 7. Araştırmacı nasıl tekrarlar?

**En kısa yol** [sabit sürümlü Colab defterini](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/AVUL_0005_REV10.ipynb) açmaktır. Hızlı kontrol kayıtları yeniden sayar. Tam deney CPU üzerinde sentetik görüntüleri, sesleri ve ağları tohumlardan üretir. Özel ağırlık ya da kişisel depolama bağlantısı gerekmez.

**Yerel tekrar** için iki depoyu yan yana bulundurun. Aşağıdaki komutlar yeni bir çalışma klasörü ve Git kurulu bir ortam içindir. Referans ölçüm Linux, Python 3.12.16 ve NumPy 2.3.5 kullandı. Eğitim işlemciye bağlı olarak saatler sürebilir.

```bash
git clone https://github.com/ceceli33/Ba-larca.git
git clone https://github.com/ceceli33/Dibekgoz.git
git -C Dibekgoz checkout --detach f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a
DIZIN=Ba-larca/surumler/0.001/AVUL_0005_REV10
(cd "$DIZIN" && sha256sum -c SHA256SUMS)
python -B "$DIZIN/say.py" Dibekgoz
python -m pip install -r Dibekgoz/avul/0.005/requirements.txt
python -B Dibekgoz/avul/0.005/src/denetim.py
python -Bu Dibekgoz/avul/0.005/tekrar.py --tam --islem 4 --cikti deney005
python -B "$DIZIN/izle.py" Dibekgoz deney005
```

- [say.py](say.py) yalnız Python standart kitaplığını kullanır. Dokuz yayımlanmış dosyadan birey ve grup koşullarını, eski karar özetlerini ve 11 kolun sonuçlarını bağımsız sayar. Yeni tahmin üretmez.
- [Dibekgoz tam koşusu](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/tekrar.py) yeni kararları, karşılaştırmaları ve 811 model dosyasının grup özetlerini denetler. İşlemci veya sayısal kitaplık farkı birebir eşleşmeyi etkileyebilir.
- [izle.py](izle.py) tam koşu çıktısında K07’nin iç seçimini yeniden sayar. İki panoyu, ipuçlarını, 25 oyun toplamını, son yönleri, yalnız kök ve ipucusuz sonuçlarını hesaplar. Kayıtlı ölçümleri değiştirmez.

## 8. Kapsam ve atıf

Bu deney, sonlu bir sentetik miktar ve ilişki ailesini inceler. Üç girdiyi ikişerli işleme, aday kümesini tanımlama, en yakın geçmişi çağırma ve yakın kayıplarda küçük kümeyi seçme araştırmacıların belirlediği tasarım kararlarıdır. Ağ ağırlıkları eğitimden, etkin eklerin seçimi kendi maskeli tahmin hatalarından gelir. Mimari geliştirme devam etmektedir.

**Proje ve mimari fikri** Mustafa Akbaş · **Geliştirici** AkbasCore AI · **Model** Dibekgoz, AVUL 0.005 REV10 · **Mimari** Ba-larca (Bağlarca) 0.001

Akbaş, Mustafa (2026). *Bağlarca ile bağlamı hatırlama ve bağlantı seçimi. Dibekgoz, AVUL 0.005 REV10.* AkbasCore AI, 30 Aralık 2026. Çalışmanızda kullandığınız Git sürümünü ve çalıştırma ortamını belirtin.

[Kaynak geçmişi ve hesap eki](HESAP.md) · [Önceki sabit mimari kaydı](https://github.com/ceceli33/Ba-larca/tree/623796350cef7150067b778579783e132adbdb39/surumler/0.001/AVUL_0004_REV2) · [Bağlarca lisansı](../../../LICENSE.md) · [Dibekgoz lisansı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/LICENSE.md)
