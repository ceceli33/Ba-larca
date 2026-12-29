# DK5-T02 ve T03 · Bir tahmin yanlışsa sonuç gelmeden anlaşılabilir mi?

**Kısmen.** 267 el yazısının üçer bozulmuş görüntüsünde ilk ağ 801 karar verdi ve 232 kez yanıldı. Her yönteme 160 uyarı hakkı tanıyınca öğrenen hata başlığı 149 yanlışı, sınıflandırıcının kendi güven puanı 103 yanlışı işaretledi. Başlık da 83 yanlışı kaçırdı. **Kazancın büyük kısmı, resmi eğitimdeki örneklerin ortalamalarıyla yeniden karşılaştırmaktan geldi.** Başlığın yalnız ana ağın kendi olasılıklarını gördüğü ek kontrolde 99 hata yakalandı.

[Ön plan](PLAN.md) · [Bağımsız deney](deney.py) · [Sayımlar](sonuc.json)

## T02 · İlk kararın güveni

BAG-0004'te iki duyunun ortalama en yüksek puanı 0,65'i geçince bir güven biti tutuluyordu. Okuyucu, tekil olayı seçerken iki duyu için en yakın adresin uyuşmasına bakıyordu. Bir kayıt doğru adreste olsa da içindeki kavram yanlış olabiliyordu. Bu deney önceki görme koluna benzeyen bir ağda **rakam tahmininin** hatasını ele alır. Bir duyunun en yüksek olasılığına 0,65 eşiğini uygulamak kontrollü bir karşılaştırmadır. Önceki iki duyulu adres bulma deneyinin sayılarıyla doğrudan kıyaslanamaz.

[scikit-learn el yazısı rakamları](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) 8 × 8 piksel ve 0–16 parlaklık düzeyinde. Yükleme sırasındaki 1.797 farklı resim aşağıdaki gibi ayrıldı. Yazar bağımsızlığı sınanmadı. Önceki araştırmalarda da bu veri kümesi kullanıldı.

| Bölüm | Farklı yazı | İşlev |
|---|---:|---|
| Ana eğitim | 900 | Doğru sınıfı verilen rakamlarla ilk ağı ve on sınıf ortalamasını kurma |
| Hata geçmişi | 450 | Üçer gösterimde önce tahmin edip sonra hatayı öğrenme |
| Eşik | 180 | Yalnız risk dağılımından %80 kapsama hedefi seçme |
| Sınama | 267 | Üç bozulmayla toplam 801 sorgu |

Ana ağ 64 tanh birimi ve on çıkışla 32 geçiş eğitildi ve sabitlendi. Sonraki üç bölümde her yazıya ayrı ayrı standart sapması 0,5, 2 ve 4 olan normal gürültü eklendi. Piksel değerleri 0–16'ya kırpıldı. Birincil başlangıç 5201. İlk kararda 569 doğru ve 232 yanlış vardı. En yüksek puanı en az 0,65 olan 667 yanıt tutuldu. Bunların **144'ü yanlıştı**. 134 uyarıdan 88'i gerçek hataya, 46'sı doğruya denk geldi.

## T03 · Hata geçmişiyle öğrenme

Ana ağın 1.350 geçmiş tahmininden 291'i yanlıştı. Bu ikili geri bildirimle sekiz tanh birimli ve iki çıkışlı ikinci bir ağ 40 geçiş eğitildi. Ana sınıflandırıcının seçtiği rakamı değiştirmiyor. O seçimin hatalı olma olasılığını üretiyor. Hata başlığı için **geçmişte sonuç geri bildirimi gerekli**. Sınama sırasında geri bildirim almıyor.

On giriş aşağıdaki gözlemlerden oluşuyor.

- Ana ağın en yüksek puanının birden farkı, ilk iki puanın farkı ve dağılımın entropisi.
- Görüntünün tahmin edilen sınıf ortalamasına uzaklığı ve en yakın başka sınıf ortalamasına göre uzaklık farkı. Uzaklık, piksel farklarının kare ortalamasının karekökü.
- Parlaklık merkezinin yatay sapması ve iki dış sütunun ortalama parlaklığı.
- Aynı görüntü parlaklık merkezine göre en fazla bir piksel kaydırılarak yeniden okunuyor. İki seçimin uyuşmazlığı, ikinci okumada ilk seçeneğin puanının birden farkı ve ikinci okumanın en yüksek puanı.

Sınama sırasında `inspect` ve `lock` gerçek etiketi, gürültü düzeyini, sorgu kimliğini veya doğru cevabı almaz. Yeni görüntüde yapılan ikinci okuma aynı pikselleri kullanır. Doğru sınıf bilgisi geçmişte ana eğitim, sınıf ortalamaları ve geçmiş kararların hata sayımında kullanıldı. Sınama etiketleri bütün koşulların tahmin ve karar maskeleri salt okunur duruma geldikten sonra `measure` işlevine verilir.

### Aynı sayıda cevap tutunca

Her yöntem için en düşük riskli 641 cevap tutuldu, 160'ı işaretlendi. Bu %80'e en yakın sayıdır. Puanlar eşitse aynı rastgele sıra kullanıldı. Brier, tahmin edilen hata olasılığıyla gerçek hata göstergesinin kare farkının **801 sorgudaki** ortalamasıdır. Düşük değer daha iyi. Tutulan yanlış, aynı zamanda kaçırılan hatadır.

| Risk yöntemi | Brier | Tutulan doğru | Tutulan yanlış | Yakalanan hata | Boşuna uyarı |
|---|---:|---:|---:|---:|---:|
| Geçmiş hata oranı sabit | 0,21124 | 463 | 178 | 54 | 106 |
| İlk ağın ham güveni | 0,18734 | 512 | 129 | 103 | 57 |
| Güveni geçmişle kalibre etme | 0,17065 | 512 | 129 | 103 | 57 |
| Tahmin edilen sınıfın merkezine uzaklık | 0,13984 | 529 | 112 | 120 | 40 |
| Yeniden ortalamada seçim uyuşmazlığı | 0,21127 | 460 | 181 | 51 | 109 |
| Aynı on girişle lojistik regresyon | 0,08482 | 554 | 87 | 145 | 15 |
| **Sekiz nöronlu başlık** | **0,08019** | **558** | **83** | **149** | **11** |
| Aynı başlık, geçmiş hata hedefleri karışık | 0,23151 | 427 | 214 | 18 | 142 |

Tek değişkenli kalibrasyonlar da lojistik regresyon kullandı. Sabit puan ve iki değerli uyuşmazlık kontrolünde çok sayıda eşitlik var. Karıştırma doğru ve yanlış geçmiş sonuçların toplamını koruyor. Başlık 5201–5205'te tam lojistik kontrole göre Brier'da beş kez, kaçırılan hata sayısında dört kez daha iyi çıktı. Başlığın kaçırdığı sayılar 83, 63, 76, 80, 84. Lojistik kontrol 87, 62, 78, 81, 85. Aynı 267 yazı tekrar kullanıldığı ve fark küçük olduğu için genel üstünlük iddiası yok.

### Hangi bilgi kazandırdı?

İlk sonuçları gördükten sonra üç ek kontrol yaptık. İlk karşılaştırmaların sayımları değişmedi. Bunlar sonuç dosyasında `ek_` ile başlıyor.

| Sonradan yapılan kontrol | Brier | 641 cevapta kaçan hata |
|---|---:|---:|
| Başlık yalnız ilk tahminin üç puan istatistiğini görüyor | 0,16204 | 133 |
| İki merkez ölçüsü kapalı, diğer sekiz girdi açık | 0,15883 | 132 |
| Yalnız iki merkez uzaklığının farkı, lojistik regresyon | 0,08745 | 87 |

İlk ağın güveninden daha yararlı bir bilgi, resmin tahmin edilen rakamdan çok bir başka rakamın ortalamasına benzemesiydi. Tek uzaklık farkını kullanan yöntem, tam başlığın ham güvene göre yakaladığı 46 ek hatanın 42'si kadar **net artış** sağladı. Bu, iki yöntemin tam olarak aynı hataları yakaladığı anlamına gelmez.

### Gerçek anda eşik kullanımı ve yeni bağlam

%80'lik sıralama tüm sınama puanları toplandıktan sonra yapılabilir. Tek başına gelen bir sorguda önceden belirlenmiş eşik gerekir. Eşik grubunda %80 hedefiyle başlık için bulunan 0,26212 sınırı ana sorgularda 572 cevap tuttu (%71,41). 39 yanlış kaçtı, 193 hata yakalandı ve 36 doğru işaretlendi. Aynı yöntem bir piksel kaymada 119/267 yanıt tuttu, 34 yanlış kaçtı. Eşik her ortamda aynı kapsama oranını sağlamıyor.

| Koşul | İlk hata / sorgu | %80'e en yakın cevap sayısı | Ham güvenin kaçırdığı | Başlığın kaçırdığı | Başlık Brier |
|---|---:|---:|---:|---:|---:|
| Olağan üç düzey | 232 / 801 | 641 | 129 | 83 | 0,08019 |
| Aynı tahminler, yapay güven artışı | 232 / 801 | 641 | 133 | 85 | 0,10493 |
| Orta gürültü | 81 / 267 | 214 | 47 | 31 | 0,07173 |
| Aynı orta gürültüye bir piksel kayma | 167 / 267 | 214 | 121 | 117 | 0,18575 |

Yapay güven için iki okumanın ham sınıf puanları softmax öncesinde dörtle çarpıldı. İlk seçimin değişmediği kodda sınandı. En az %95 güvenle verilen 423 cevabın 46'sı hatalıydı. Müdahale sonrasında 694 cevabın 163'ü hatalıydı. Bu koşulda tam lojistik kontrolün Brier değeri 0,10255, yalnız merkez farkınınki 0,08745. İkisi de başlıktan daha düşük. Yatay kayma, öğrenilirken görülmeyen başka bir bozulma. Başlığın bu koşulda tuttuğu 214 cevabın yarısından fazlası yanlış kaldı.

## İnsanlarla karşılaştırmanın sınırı

[Boldt ve Yeung (2015)](https://pubmed.ncbi.nlm.nih.gov/25716847/) görsel seçim sonrasında kişilerin derecelendirdiği güvenle bir EEG işareti arasında ilişki ölçtü. [Murphy ve arkadaşları (2015)](https://pubmed.ncbi.nlm.nih.gov/26687008/) ilk karardan sonra süren kanıt birikimini kişilerin kendi hatalarını bildirme zamanı ve doğruluğuyla ilişkilendirdi. [Charles ve Yeung (2019)](https://pubmed.ncbi.nlm.nih.gov/30489097/) değişen görsel uyaranı seçimden sonra da göstermenin ikinci değerlendirmedeki rolünü inceledi. Bizim deneyimizde yeni bir duyu örneği gelmiyor, donmuş görüntü ikinci kez işleniyor. Ölçülen beceri yanlış olma riskini tahmin etmek. Bilinç, öznel güven veya insan beynindeki mekanizma hakkında çıkarım yapılamaz.

## Maliyet ve tekrar

Ana ağın ve ölçeklerin float32 karşılığı 19.752 bayt. On görsel merkez 2.560 bayt, başlık ve kendi ölçekleri 504 bayt. Birlikte 22.816 bayt. Deney ağırlıkları float32 duyarlılığına indirip hesap için float64'e açar. Sayılar süreç belleğini, geçici dizileri, karşılaştırma modellerini ve eğitim maliyetini içermez. Tam başlık için ana ağ iki kez çalışır. Telefondaki gecikme ölçülmedi.

`python3 -B deney.py --output tekrar.json` komutuyla Python, NumPy ve scikit-learn kullanılarak çevrimdışı çalışır. Eski ağırlıklar gerekmez. İkinci yürütmede sonuç dosyasının tüm baytları eşleşti. Ana başlangıcın dosyasında %50, %80 ve %95 sabit kapsama ile 0,35 risk ve geliştirme eşikleri yer alır. Diğer dört başlangıçta yalnız %80 sıralama ve geliştirme eşiği sayımları saklanır.
