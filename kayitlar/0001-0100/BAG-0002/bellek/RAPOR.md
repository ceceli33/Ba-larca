# Bağlarca · Bir anıyı çağırmak ve doğrulamak

**Öneri.** Her bilgiye aynı boyda bir kod versek de hangi rolü taşıdığını ve nereden geldiğini koruyalım. “Oraya gideceğim” sözünde bir önceki konuşmadan hedefi hatırlayabiliriz. Hatırladığımız hedefi yeni bir gözlem gibi kaydedersek kendi tahminimizi kendi kanıtımıza dönüştürebiliriz.

## AVUL ile bağlantı

T100'ün çalışan karar yolunda görüntüden 16, sesten 20 özellik çıkıyor. Ses sınıflandırması bunların 19'unu kullanıyor. İki adayın her biri için hızlı tabloya dört işaret gidiyor. Sesin çağırdığı şekille uyum, kırmızılık, görünür büyüklük ve dairelik 16 adres oluşturuyor. Tabloda ödül tahminleri tutuluyor. Bu sayılar bütün ağın kapasitesini göstermez.

Özgün sınıf çevirme ve hızlı adresleme işlevlerini, öğrenilmiş ağırlıklara dokunmadan, iki farklı aday kimliğiyle sınadık. Üç şekil, üç renk, iki büyüklük ve sessizlik dahil dört ses durumu 72 bileşim veriyor. Altı ses–şekil eşlemesinin her birinde 72 bileşim 16 adrese dağıldı. Tek bir adreste 12 farklı bileşim buluşabildi. [Bağımsız sayım](deney.py) aynı dört işaret kuralını tekrarlar. Bu sınama sınıflandırıcıyı veya karar ağının tamamını çalıştırmaz.

**Bağlantı önerisi.** Ortak olay okuyucusunu, görme ve işitme özelliklerinin çıkışına, dört işarete daraltmadan önce, paralel bağlayalım. Metin çözücüsünden de hedef, zaman ve olumsuzluk gibi ayrı alanlar gelsin. Okuyucu yalnızca aday anı, hangi alanların gözlendiği ve ikinci adaya uzaklık farkını bildirsin. İlk karşılaştırmada kendi önerisi kararı değiştirmesin. AVUL'un `Navigator.choose` ve `feedback` akışı seçilen eylemin gerçek sonucuyla ilerlesin. Bu bağlantıyı henüz ana modele eklemedik.

## DK2-T08 · İki tanıdık öğe birlikte de tanıdık mı?

Her bellekte 16 farklı yer ve 16 farklı bağlam var. Her yer sekiz olayda tekrar ediyor. Her bağlam da sekiz kez kullanılıyor. Bir satırda yer, bağlam ve üçüncü bir içerik için 24'er bit bulunuyor. Üçüncü içerik her olaya özgü. 128 satır × 9 bayt ve 8 bayt başlık ile 1.160 baytlık bir diziyi gerçekten paketleyip geri açtık. Bütün alanların kaydedilirken gözlenmiş olduğu tek bir ortak bayrakta tutuluyor. Zaman, değişken kaynak geçmişi, kodlayıcılar ve işlem belleği bu sayıya dahil değil.

Buradaki kodlar rastgele üretilmiş hazır simgelerdir. Bu deney doğal dili çözmüyor ve gerçek görüntü algılamıyor. Adresleme aşamasını tek başına ölçüyor. Aramada yalnız ilk iki alanın bit farkları sayıldı. Her görülen alanda en fazla dört farklı bit ve en iyi iki aday arasında en az iki bit fark arandı. Yanıt verildiğinde üçüncü içeriğin tüm bitlerinin doğru olması gerekiyordu.

| Son sınama, satır başına 1.024 sorgu | Doğru çağrı | Hatalı çağrı | Yanıt yok |
|---|---:|---:|---:|
| Yalnız yer, zorunlu seçim | 126 | 898 | 0 |
| Yalnız yer, belirsizlikte dur | 0 | 0 | 1.024 |
| Yer ve bağlam, %6 bit bozulması | 1.001 | 0 | 23 |
| Yer ve bağlam, %18 bit bozulması | 313 | 3 | 708 |
| Tanıdık ama hiç eşleşmemiş iki alan | 0 | 15 | 1.009 |
| İki yeni alan | 0 | 0 | 1.024 |

Çok gürültülü durumda her zaman en yakını seçmek 943 doğru ve 81 yanlış verdi. Yanıt vermeme kuralı doğruların çoğunu da eledi. Üçüncü içeriklerin yerleri bir satır kaydırılınca olağan koşuldaki 1.001 kabulün tamamı yanlış oldu. Doğru adres kadar doğru bağlantı da önemli.

## DK2-T09 · Bir tek bit anlamı tersine çevirebilir

Üçüncü alanın ilk bitine örnek olarak olumsuzluk anlamı verdik. Bu bitin önemini tasarımcı belirledi. Genel benzerlik kuralı üçüncü alanda en çok dört bit farkı kabul eder. Kaynak kuralı ayrıca üç alanın doğrudan gözlendiğini gösteren üç bitlik bir işaret ister. Son kural olumsuzluk bitinin de tam uyuşmasını şart koşar. İzinleri saydık, kalıcı satırlara yazmadık.

| 1.024 denemede verilen izin sayısı | Benzerlik | Kaynak da aranırsa | Kritik bit de korunursa |
|---|---:|---:|---:|
| Aynı olayı yeniden gözleme, doğru izin | 987 | 987 | 928 |
| Başka olayın üçüncü alanı, yanlış izin | 1 | 1 | 1 |
| Yalnız olumsuzluk biti ters, yanlış izin | 1.001 | 1.001 | 0 |
| Hatırlanan alan, yanlış izin | 1.001 | 0 | 0 |
| Hatırlanan alan yanlışlıkla gözlendi işaretli, yanlış izin | 1.001 | 1.001 | 1.001 |

Kaynak etiketi doğru verildiğinde koruma, kuralın doğrudan sonucudur. Sistem kaynağı kendisi keşfetmedi. Kritik biti korumak 59 doğru izinden vazgeçirdi. Gözlenen çelişki yeni bir olay olabileceğinden ayrı tutup yeniden incelemek daha güvenli.

## Hipokampüs benzetmesinin sınırı

[Nakazawa ve arkadaşları](https://pubmed.ncbi.nlm.nih.gov/12040087/) farelerde azalan ipuçlarıyla mekânsal belleğe erişimi inceledi. [Horner ve arkadaşları](https://www.nature.com/articles/ncomms8462) insanlarda bir olay öğesinin diğer öğelerin hatırlanmasıyla ilişkisini gösterdi. [Bakker ve arkadaşları](https://pubmed.ncbi.nlm.nih.gov/18356518/) benzer anıların ayrıştırılmasında hipokampüs alt bölgelerini araştırdı. Bu bulgular, hipokampüsün bütün düşünceyi yürüten tek merkez olduğu veya bu deneydeki bit düzenini kullandığı sonucunu vermez.

## Denetim

İlk sekiz bellek 8301–8308 tohumlarında sınandı. Kritik bit deneyi ilk incelemeden sonra eklendi. Tablolar kurallar değiştirilmeden yeni 8401–8408 tohumlarında elde edildi. Aynı belleğin sorguları bağımsız model deneyleri değildir. [Sonuç dosyasında](sonuc.json) ilk grup `summary`, son grup `confirmation.summary` altındadır. Aynı ortamda iki yeniden çalıştırma birebir eşleşti.

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```
