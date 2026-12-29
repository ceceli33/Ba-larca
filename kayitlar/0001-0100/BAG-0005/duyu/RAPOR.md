# BAG-0005 · Bir sesi tahmin etmekle o sesi daha önce duymak arasındaki fark

**DK5-T04 ve T05.** Yapay ışık deseninden eksik sesin düzenini, ses deseninden de ışığın düzenini öğrenebildik. Yeni olayda yalnız karşı duyuda bulunan rastgele ayrıntı şans düzeyinde kaldı. Eski olayın ayrıntısını doğru kaydı okuyarak getirdik. Buna karşılık, birbirine çok benzeyen iki farklı olayda eski ayrıntıyı yenisine mal ettik.

[Önceden yazılan plan](PLAN.md) · [Deney](deney.py) · [Sayımlar](sonuc.json)

## DK5-T04 · Öğrenilebilen kısmı nasıl ayırdık?

BAG-0004 T06'da doğru ses seçenekler arasındaydı. Bu kez karşı duyudan hiçbir aday vermeden 28 işareti üretmeyi istedik. Ölçümün sınırını bilmek için iki duyuyu kendimiz oluşturduk. Biri 4 × 8 açık veya kapalı ışık, diğeri dört zaman aralığında sekizer ses bandının etkinliğidir. Her ikisi de düzleştirilmiş ikili diziler. Kamera görüntüsü veya dalga biçimi üretmedik.

- İlk dört işaret 16 kavramdan birini belirtiyor. Hazır ve hatasız veriliyor, başarıya sayılmıyor.
- Altı çiftte ikinci işaret korunuyor. İlk işaret, iki işaret farklıysa 1, aynıysa 0 oluyor. Bu işlem XOR olarak bilinir. Aynı dönüşümle geri gidilebiliyor. Doğrudan taşınan altı işaret ile birlikte yorumlanması gereken altı işareti ayrı puanladık.
- Kalan 16 işaret her duyunun kendine özgü rastgele ayrıntısı. Bir taraftaki rastgele ayrıntı diğer tarafa bilgi sağlamıyor. Bu sınır veri üretiminden geliyor. Gerçek dünyada hangi özelliklerin bağımsız olduğunu henüz bilmiyoruz.

Her başlangıçta 2.048 çift eğitimde, 512 başka çift yalnız tek seferlik bellekte, 512 yeni çift sınamada. Bu üç kümede 12 bitlik ortak düzenler bile çakışmıyor. Sekiz başlangıçta yön ve koşul başına 4.096 sorgu var. İki yön aynı çiftleri kullanır. Farklı gürültü düzeyleri aynı örneklerin tekrarlarıdır.

İki yönün her biri için 32 giriş, 64 ReLU nöronu ve 28 lojistik çıkış kullandık. Adam ile 18 geçiş, 128 örneklik gruplar, 0,006 adım. Eğitimde gerçek çift verildi. Çıktının hangi bölümünün hangi kurala uyduğu ağa söylenmedi. Karşılaştırmalar her bit için sınıf ortalaması, katsayısı 1 olan düzenlileştirilmiş doğrusal regresyon ve aynı sınıf içinde eğitim eşleri bir sıra kaydırılan aynı başlangıçlı ağdır. Çıkışlar yarı eşiğinde ikili karara dönüşüyor.

### Yeni ve temiz olaylar

Her hücrede ilk sayı **görüntüden sese**, ikinci sayı **sesten görüntüye** doğruluk yüzdesidir. İlk iki sütunda yön başına 24.576, son sütunda 65.536 bit var.

| Yöntem | Korunan işaret | XOR | Bağımsız ayrıntı |
|---|---:|---:|---:|
| Kavram ortalaması | 49,85 / 49,85 | 49,62 / 49,66 | 50,27 / 50,03 |
| Doğrusal | 100 / 100 | 48,42 / 48,80 | 49,86 / 49,72 |
| Ağ | 100 / 100 | 100 / 100 | 49,69 / 50,13 |
| Eşleri karıştırılmış ağ | 48,15 / 47,93 | 49,91 / 49,94 | 49,89 / 50,03 |

Sekiz başlangıcın hepsinde ağ her iki yönde de yeni örneklerin ortak 12 işaretini hatasız üretti. Bağımsız ayrıntının isabeti başlangıçlar arasında %49,17–50,92. Ağın her iki yönde de **28 işaretin tamamını doğru ürettiği yeni olay sayısı sıfır**. Ortak kısmı tam bilsek bile bağımsız 16 işareti bir kerede doğru tahmin etme olasılığı 1/65.536.

Sorgudaki 28 işaretin her biri %5 olasılıkla ters döndüğünde yeni olayda ağın XOR başarısı %90,23 / %90,67, %20 bozulmada %68,18 / %68,03 oldu. İki girişin ikisi birden doğru ya da ikisi birden tersse XOR korunur. Bu basit hesap %90,5 ve %68 öngörür. Ağın bozulma karşısındaki davranışı buna yakın.

### Tek seferlik çift belleği

Aynı kavramdaki 32 kayıt arasından 28 bitlik ipucuyla en az farklı olan tek kayıt seçiliyor. Dörtten fazla farkta veya eşitlikte bellek reddediyor. Birleşik yöntemde kayıt bulunursa karşı duyu satırdan aynen okunuyor. Bulunamazsa ağ tahmin ediyor. Ağ ve kayıt çelişirse öncelik kayıtta.

| Eski olay | Bellekten doğru adres | Yanlış adres | Ret | Ağ tek başına tam doğru | Ağ ve bellek tam doğru |
|---|---:|---:|---:|---:|---:|
| Temiz | 4.096 / 4.096 | 0 / 0 | 0 / 0 | 0 / 0 | 4.096 / 4.096 |
| %5 bozulma | 4.055 / 4.044 | 0 / 0 | 41 / 52 | 0 / 0 | 4.055 / 4.044 |
| %20 bozulma | 1.215 / 1.339 | 10 / 6 | 2.871 / 2.751 | 0 / 0 | 1.215 / 1.339 |

**Ayrıntının kazancı tümüyle bellekten geldi.** Ağ ret durumlarında bazı ortak işaretleri kurtardı, hiçbir reddi kusursuz olaya çeviremedi. Bellekte yalnız karşı duyu bağlantılarını aynı kavram içinde kaydırınca temiz eski olayda tam doğru her iki yönde sıfıra düştü.

Temiz yeni olaylar 8 / 10 kez eski kabul edildi. Ek zor koşulda kavram ve 12 ortak işaret eski olayla aynı, ipucunda yalnız iki yerel işaret değişik, hedefte yeni 16 ayrıntı var. Bellek her iki yönde **4.096 olayın 4.096'sını** eski kabul etti. Dört farkı tolere eden kural, iki gerçek değişikliği de yutuyor. %5 ek gürültüde 3.568 / 3.538 kez aynı hata oldu. Yakın yeni olaylar her yön için ayrı üretildi. İki ölçüm tek olayın karşılıklı doğrulaması sayılamaz.

İki 32 bitlik iz, paketlenirse olay başına 8 bayt ve 512 çiftte 4.096 bayt eder. Gerçekte NumPy mantıksal dizileri bu iki izi 32.768 baytta tutuyor. İki ana ağın 2 × 3.932 katsayısı float64 ile 62.912 bayttır. Denetim ağları, oylar, arama matrisi, adresler ve geçici bellek bu hesaba dahil değil. Kod arama sırasında tüm satırları karşılaştırıp farklı kavramları eliyor.

## DK5-T05 · Tahmin kalıcı gözleme dönüşürse

512 yeni olay için yalnız ilk duyu geldi. Karşı duyu tahminini ya kalıcı oylamaya almadık ya bir kere ya da aynı tahmini dört kere gözlem gibi saydık. Sonradan gerçek hedefin temiz kopyaları verilen adrese ulaştı. Her işarette çoğunluk arandı. Bir işaret bile kararsızsa kaydın tamamı onaylanmadı. Bu aşamada **belleğin içeriği değişti, ağın ağırlıkları sabit kaldı**. Bir tahmini dört kez kullanmak dört yeni ölçüm sağlamıyor.

Temiz sorguda her iki yön aynı sayımı verdi. Hücreler 4.096 denemede doğru / yanlış / onaysız tam kaydı gösterir.

| Tahmine verilen oy | Gerçek hedef yok | 1 gerçek | 2 gerçek | 5 gerçek |
|---|---:|---:|---:|---:|
| 0, kaynak ayrılıyor | 0/0/4096 | 4096/0/0 | 4096/0/0 | 4096/0/0 |
| 1 | 0/4096/0 | 0/0/4096 | 4096/0/0 | 4096/0/0 |
| 4 | 0/4096/0 | 0/4096/0 | 0/4096/0 | 4096/0/0 |

Düzeltmenin kaç tekrarda üstün geleceği oy kuralından doğrudan çıkıyor. Deney, bu hatanın hangi kayıtlara yansıdığını sayıyor. Hatasız ipucu ve bilinen yazma adresi, kaynak ayrımını özellikle kolaylaştırıyor. Kaynak korunup tek gerçek hedef geldikten sonra bile %20 bozuk okumada 1.244 / 1.282 doğru, 4 / 9 yanlış ve 2.848 / 2.805 ret oluştu. Kaynak bilgisi yanlış adrese gitmeyi tek başına engellemiyor.

## İnsan verileri ve tasarım sınırı

[Horner ve arkadaşları, 2015](https://doi.org/10.1038/ncomms8462) bir olayın iki öğesi sorgulanırken görev için gerekmeyen başka öğelere ait kortikal etkinliğin de geri geldiğini, bunun hipokampüs etkinliğiyle ilişkisini gösterdi. [Staresina ve arkadaşları, 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4980114/) insanda kafa içi elektrotlarla, ilişkiyi başarıyla hatırlamada yalnız öğeyi tanımaya kıyasla olaya özgü hipokampüs örüntülerinin daha fazla geri geldiğini ölçtü. İki çalışma da özgün sesin her ayrıntısının yeniden üretildiğini göstermez. Burada çiftleri adresle çağırmak yalnızca işlevsel bir benzetme.

[Gonsalves ve arkadaşları, 2004](https://pubmed.ncbi.nlm.nih.gov/15447635/) katılımcıların bir kelimeden hareketle hayal ettikleri bazı nesnelerin fotoğrafını sonradan gördüklerini yanlış bildirdiklerini buldu. T05 bu kaynak karışmasına karşı bir yazılım sınamasıdır. İnsan belleğinin oy saydığı veya bu oranlarda yanıldığı sonucuna varılamaz.

QHM 110'da bir yardımcının yararı özel olarak oylamaya bağlanamamıştı. AVUL T100'de ise öğe ile karar yolunun korunması ayrışmıştı. Bu çalışmanın önerisi, **gözlendi, bellekten okundu ve üretildi** durumlarını ayrı tutmak, kalıcı güncellemede aynı kaynaktan türeyen tahminlere tekrar oy vermemek. Kaynağı kendiliğinden tanıma, güveni kalibre etme ve gerçek sesle ortak işaretleri bulma burada çözülmedi.

## Tekrar

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

`summary` toplamları, `rows` 55001–55008 başlangıçlarını içerir. `score_fields` dizisi sırasıyla örnek sayısı, yanıt, doğru korunan, doğru XOR, doğru bağımsız işaret ve tümü doğru kayıt sayısını açıklar. Bitler yalnız yanıtlanan kayıtlarda sayılır. Yalın bellek ret verebilir. `address_fields` sırasıyla sorgu, seçilen, doğru, yanlış ve reddedilen adres sayılarını verir. T05 adres ölçümü oy denetiminden önce yapılır.
