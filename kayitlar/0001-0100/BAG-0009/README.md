# Bağlarca • BAG-0009

29 Aralık 2026 · 10 tur · Üç uzman ajan, ortak ses deneyleri ve ayrı bellek benzetimi · CPU

[Plan](PLAN.md) · [Veri ve lisans](veri/VERI.md)

**Ana öneri.** Yeniden ölçülebilen bir kayıt varsa önceki dar aralıklı sisteme seçici ikinci dinlemeyi ekleyin. Yeni 160 kayıttaki 480 kararda ek gözlem istenen 60 sorgu altı hatayı düzeltti. Tek gözlemde 443, seçici yöntemde 449 doğru elde edildi. Öğrenilmiş 16 bant beyaz gürültüde beş ek eski kaydı tanıdı, tüm gürültülerde üç net doğru kaybetti. Öğrenilmiş sınırlar ayrı deney olarak korundu. Hız değişimi ve iki hatalı kaynağın aynı yanıltmayı üretmesi açık sorunlar.

## Deneyi yeniden çalıştırma

Bu klasördeki [tekrar betiği](tekrarla.py), gereken önceki ağları da yeniden eğitir. Başka bir Bağlarca sürümü indirmeniz gerekmez. Deney ortamı Linux, Python 3.12.16, NumPy 2.3.5 ve SciPy 1.17.0. GPU ve mikrofon kullanılmaz.

```sh
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py --is 2
```

[Free Spoken Digit Dataset v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) kayıtları ilk çalıştırmada otomatik indirilip yerel önbellekte tutulur. Özgün sesler elinizdeyse klasör yolunu belirterek çevrimdışı çalıştırabilirsiniz.

```sh
FSDD_RECORDINGS=/yol/recordings python3 -B tekrarla.py --is 1
```

Betik geçici bir çalışma kopyasında 34 ölçüm tablosu ve 8 model dosyası üretir. [Ölçüm özetleri](olcum_ozetleri.json) her dizinin adını, sayı türünü, boyutlarını ve değerlerini kapsar. Model baytlarının SHA-256 özetleriyle birlikte doğrulanırlar. BAG-0009 için 11 JSON çıktısı kayıtlı dosyalarla bayt düzeyinde karşılaştırılır. Önceki sürümlerden bu deneyde gereken adımlar da çalışır. Kurulu matematik kitaplıkları ve işlemci mimarisi son basamakları etkileyebilir.

`--is 1` aynı anda tek işlem yürütür. `--hizli` ölçümleri ve modelleri üretip örnek okumaları kontrol ettikten sonra durur. Hazır ses, ölçüm dizisi veya eğitilmiş ağırlık dosyası dağıtılmaz. Alt dizinlerdeki deneyleri gerekli girdileriyle birlikte başlatan giriş noktası `tekrarla.py` dosyasıdır. Doğrulamaların çalışması için Python’u `-O` seçeneği olmadan kullanın.

Örnek okumalarda dar alt bantlı model seçici ikinci gözlemle 449/480, ters arşivde 440/480 doğru karar verdi. Öğrenilen sınırlarla aynı sayımlar 445 ve 451 oldu.

## T10 • Ayrılan kayıtlarda dört karar türü

Grup 5, jackson ve theo, 7–14 numaralı dosyalar. İki kişinin 160 söyleyişi. Eski kopya ile aynı rakamın aynı kişi tarafından farklı söylenişini ayırıyoruz. Her gürültüde aynı 80 eski ve 80 yeni kayıt var. Eski sorguda doğru adrese kabul, yanlış adrese kabul ve ret toplamı 240. Yeni 240 sorgunun kabul edilenleri hata. Toplam doğru = doğru eski + 240 − yanlış yeni.

| Ana yön | Doğru eski | Yanlış adres | Eski ret | Yanlış yeni | Toplam | Ters toplam |
|---|---:|---:|---:|---:|---:|---:|
| Eşit 16 bant | 190 | 1 | 49 | 0 | 430 | 425 |
| Sabit dar alt bant | 207 | 2 | 31 | 4 | 443 | 436 |
| Öğrenilmiş sınırlar | 211 | 2 | 27 | 11 | 440 | 445 |
| Sabit dar + seçici dinleme | 213 | 2 | 25 | 4 | 449 | 440 |
| Öğrenilmiş + seçici dinleme | 220 | 2 | 18 | 15 | 445 | 451 |

Temizde beş yöntem de 160/160. Ana gürültülü hedef 192 doğru eski ve en çok 12 yanlış yeni. Eşit ve son satır bu hedefi kaçırdı. Yalnız öğrenilen sınırlarla beyaz gürültüde 48 yerine 53 doğru eski geldi. Orta parazitte yanlış yeni 0'dan 5'e çıktı. Bütün kararlarda sabit dara göre 16 düzeltme ve 19 bozulma görüldü. Ters yönde öğrenilmiş sınırlar dokuz net doğru ekledi. Aynı iki kişiye ait olmasından dolayı sonuçları genellemek için erken.

| Konu | Kanıt |
|---|---|
| T01 | [BAG-0008 korundu](onceki/README.md). Ana 440 ve ters 445 yeniden doğrulandı. Önceki 37 retle yeni 31 ret farklı gruplarda. |
| T02–03 | [Aralık seçimi](sinir/RAPOR.md), [sınır analizi](sinir/sonuc.json). 3.472 aday aralıktan 16 bitişik aralık seçildi. |
| T04 | [Ek ölçüm ve 12 tekrar](beyaz/RAPOR.md), [eski 37 ret](son/past.json). |
| T05–06 | [Hız deneyleri](hiz/RAPOR.md), [yeni sonuçlar](son/motion.json), [ters kontrol](son/motion_reverse.json). |
| T07 | [Ayrı dönüşümler](veri/ek.py) ve [ton sonuçları](veri/ton.json). |
| T08–09 | [Tek karşılaşma](bellek/RAPOR.md). Bağımsız yapay bellek deneyi. |
| T10 | [Sabit ağırlıklarla karşılaştırma](sinama.py), [ana](son/main.json), [ters](son/reverse.json). |

## Süre ve frekansın ayrılması

Aynı parazit taşıyıcısında ilk dar ağırlıklarla 205 eski ses tanındı. Yaklaşık %2 süre artışında 205, buna karşılık gelen perde düşüşünü aynı uzunlukta tuttuğumuzda 0, ikisini birlikte değiştirdiğimizde de 0 eski ses tanındı. Bu ikinci kontrol %2 uzatma ile ilişkili 1/1,02 frekans çarpanını kullanır. Doğal konuşmada etki farklı olabilir.

| Değişim, ana yön | Dar | Eski arama | Yeni ana yol | Karşı bant kontrolü yok | İki eşik |
|---|---:|---:|---:|---:|---:|
| Olağan | 207 / 4 | 207 / 20 | 207 / 4 | 207 / 4 | 203 / 2 |
| Rastgele hız | 5 / 1 | 185 / 20 | 95 / 1 | 93 / 1 | 124 / 3 |
| Ortak parazit, değişim yok | 205 / 4 | 205 / 14 | 205 / 4 | 205 / 4 | 200 / 2 |
| %1 uzatma | 2 / 4 | 184 / 13 | 94 / 4 | 93 / 4 | 131 / 3 |
| %2 uzatma | 0 / 3 | 173 / 20 | 82 / 3 | 81 / 3 | 120 / 3 |
| Yalnız süre yaklaşımı | 205 / 2 | 202 / 16 | 205 / 2 | 205 / 2 | 200 / 2 |
| Yalnız perde yaklaşımı | 0 / 3 | 171 / 21 | 77 / 3 | 76 / 3 | 119 / 4 |

Her hücre doğru eski / yanlış yeni. 0 sesin tanınması tüm kararların hatalı olduğu anlamına gelmez, yeni sorgular ayrıca değerlendirilir. Eski arama en fazla doğru eskiye ulaştı ama değişmiş ana hız koşullarında 12 hatayı ve hedefi tutturamadı. Ana yol rastgele hızda 207 doğru ilk adayın 95'ini kabul etti. Kalan 112 doğru adayı reddetti. Karşı bant kontrolünün tek başına katkısı iki doğru. Ek iki eşik ile 124 doğru eski ve üç yanlış yeni görüldü. Hedefe ulaşılamadı.

## Tekrar notu

Kilit dosyası altı model özetini içerir. Veri ve kod içinde son grup görülmeden yapılan seçimler ile sonradan yapılan 12 çekim [planda](PLAN.md) ve bölüm raporlarında ayrıldı. Harici bir ön kayıt veya sertifikasyon yapılmadı. Karşılaştırma amacıyla tam spektrum ve arşivler kaydedildi. Aynı anda tek modelin eşleştirmesi kayıt başına 16 bayt kullanır. Sorgu ve işlem alanı buna dahil değildir.
