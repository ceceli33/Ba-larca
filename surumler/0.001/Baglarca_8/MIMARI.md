# Bağlarca 8 nasıl yazıyor ve hatırlıyor?

[Genel bakış](README.md) · [Ölçümler](KANITLAR.md) · [Çalışan çekirdek](model.py) · [Adım adım sayısal örnek](ornek.py)

**Temel fikir.** Bir olayı dört işaretli hücreye dağıtıyoruz. Her hücre birden fazla olayın toplamını taşıyor. Geri çağırmada hangi hücrelerin birlikte yazıldığını ve toplamlardaki karışmayı ne kadar giderebildiğimizi kullanıyoruz. İki ayrı sorun var. Önce doğru dörtlüyü bulmak, sonra bu dörtlünün taşıdığı olayı yeterli sayısal doğrulukla çözmek gerekiyor.

![Girişten işaretli yazmaya, yanal düzeltmeye, ipucuyla etkinleştirmeye ve ayrı puanlamaya kadar Bağlarca 8](mimari.svg)

*Şekil 1. Hücrelerin konumları şematiktir. İlk ana koşudaki gerçek seçim aşağıda hesaplanıyor. Şemadaki küçük b sabit giriş izini, büyük B yanal düzeltmeyi gösterir.*

## 1. Temsil ve kalıcı durum

Bir olay sırayla ses, görüntü, metin, mekân ve duygu olarak adlandırılan beş satırdan oluşur. Her satır 28 işaretli 8 bit tamsayıdır. Eğitim girdisi `int8[5,28]`, tek sorgu `kanal + int8[28]`, cevap beş satır ve bir kabul bayrağıdır. İndisler sıfırdan başlar. Eğitimde $x$ bu beş satırın art arda dizildiği 140 bileşenli sütundur.

Ağ 92 bölge içerir. Her bölge 32 hücreden oluşur. Aşağıdaki boyutlar tek bölgeye, son sütun dosyanın tamamına aittir. [Net.save ve Net.load](model.py) aynı sırada yazar ve okur.

| Alan | Bölge başına şekil | Kodlama | Kayıtta bayt |
|---|---:|---|---:|
| Biçim imzası | Tek dosya | `BAG8v1` | 6 |
| $W$ · İşaretli olay izleri | 32 × 140 | int16 | 824.320 |
| $b$ · İşaret izleri | 32 | int16 | 5.888 |
| $G$ · Eş etkinlik | 32 × 32 | int8, üst üçgen | 48.576 |
| $B_q$ · Yanal düzeltme | 32 × 32 | int16, üst üçgen | 97.152 |
| **Kalıcı durum** | | | **975.942** |

Üçgenler köşegen dahil 528 değer taşır. İki baytlık alanlar düşük anlamlı bayt önce yazılır. Okuyucu imzayı ve toplam uzunluğu denetler. İçerik bütünlüğü için ayrıca [beklenen özetlere](kanit/ozetler.json) bakılır. İzdüşüm matrisi sabit tohumdan açılışta üretilir. Önbellek kalıcı dosyaya yazılmaz.

## 2. Olay bir kez nasıl yazılır?

[Net.learn](model.py) her çağrıda bir olay alır. $R$ matrisi 808112 tohumlu NumPy üretecinden gelen 140 × 156 standart normal değerdir. $a=R^T x/270$ vektörünün ilk 92 bileşeni bölgeye, sonraki 32’si hücreye, son 32’si işarete ayrılır.

1. Her bölgedeki yazma sayısı $L_u=\mathrm{tr}(G_u)/4$ olur. Ardışık dörderli bölge kümeleri içinde en az bir yükü 21’in altında kalan ilk küme açılır. Böyle bir küme kalmazsa 92 bölge birlikte yarışır. Açık kümede $a_u-3L_u$ en büyük olan bölge seçilir.
2. Seçili bölgede hücrelerin başlangıç puanı $a_{92+i}-4G_{ii}$ olur. En yüksek puanlı hücre seçilir. Seçilen $j$ hücresi tekrar seçilemez. Diğer puanlardan $12|G_{ji}|$ çıkarılır. Dört hücre seçilene kadar sürer. Bu işlem daha önce birlikte kullanılmış hücreleri yeniden eşleştirmeyi zorlaştırır.
3. $s$ uzunluğu 32 olan seyrek bir sütundur. Seçilen hücrede $a_{124+i}$ sıfır veya pozitifse $s_i=1$, negatifse $s_i=-1$ alınır. Diğer 28 hücre sıfır kalır. Bölgenin üç dizisi güncellenir.

$$
W \leftarrow W+s x^T, \qquad b \leftarrow b+100s, \qquad G \leftarrow G+ss^T
$$

$G_{ii}$ hücrenin kullanılma sayısıdır. İki hücre aynı işaretle kullanıldığında aralarındaki değer bir artar, zıt işaretle kullanıldığında bir azalır. Dolayısıyla sıfır, zıt katkıların birbirini götürmesinden de kaynaklanabilir. [765301 ölçümünde](kanit/denetim.json) 12.000 hücre çifti katkısının tamamı farklı çiftlere gitti. Bu koşuda iptal görülmedi.

## 3. Karışan anılar neden ayrılabilir?

Bir bölgeye yazılan $m$ olayın satırlarından $X$, bu olayların işaret kodlarının satırlarından $S$ oluşturulduğunu düşünelim. $S$ boyutu $m \times 32$ olur. Bu iki matris açıklama için kullanılıyor. Uygulama yazma sonrasında bunlara ihtiyaç duymaz. Birikimlerin açılımı aşağıdaki gibidir.

$$
G=S^T S, \qquad D=[W\quad b]=S^T [X\quad 100\mathbf{1}]
$$

İdeal çözüm $Z=G^{+}D$ olsun. Burada artı işareti Moore–Penrose sözde tersini gösterir. $S$ tam satır derecesindeyse $S(S^T S)^{+}S^T=I_m$ olur. Bu durumda doğru işaret satırını $Z$ ile çarpmak o olayı tam olarak verir. Özdeşlik, $S$ matrisinin tekil değer ayrışımında sıfırdan farklı her tekil değerin karesinin terslemede sadeleşmesinden gelir.

Bu açıklamanın iki koşulu önemlidir. Sorgu sırasında doğru işaret satırının bulunması gerekir. Ayrıca uygulama sınırlı hassasiyetle yaklaşık ters hesaplar. Tam satır derecesi tek başına yüksek puanı garantilemez. [2.800 olay deneyi](KANITLAR.md) bu ayrımın ölçülmüş bir örneğidir.

## 4. Uyku hangi bağlantıyı değiştirir?

Uygulama her yazmada ilgili bölgede $B_0=G/\max(1,\|G\|_\infty)^2$ ile başlar. Norm, satırların mutlak değer toplamlarının en büyüğüdür. Önce on iki Newton–Schulz adımı uygulanır.

$$
B_{t+1}=2B_t-B_t G B_t
$$

$B$ ve transpozunun ortalaması 4.096 ile çarpılıp en yakın tamsayıya yuvarlanır, ±32.767 aralığına kırpılır ve $B_q$ olarak saklanır. Her okumada $B=B_q/4096$ kullanılır.

- **Düzeltme.** [Dağıtım çekirdeği](model.py) uyku başında ilk 12 adımı kalıcı $G$ üzerinden yeniden yapar. $G-GBG$ matrisinin mutlak değerce en büyük elemanı 0,006’yı aşan bölgelerde en fazla altı ek adım çalışır. Her ek adım sonunda yeniden tamsayıya geçilir. Bu artık hata, cevap etiketine ihtiyaç duymaz.
- **Seçici budama.** Köşegen dışında $G_{ij}=0$ ve $0 < |(B_q)_{ij}|\sqrt{G_{ii}G_{jj}} < 48$ olduğunda simetrik iki değer sıfırlanır. Ana koşuda 1.015 çift seçildi. Bu işlem sabit boyutlu dosyayı küçültmez.
- **Geçmiş kullanım.** İsteğe bağlı [Activity](usage.py) her gözlem döneminin başında hücre yaşlarını artırır. Kabul edilen dörtlünün yaşları sıfırlanır. İki uç da en az iki dönem kullanılmamışsa, $G_{ij}=0$ ve $0 < |(B_q)_{ij}| \le 24$ ise bağ yarıya indirilip sıfıra doğru kesilir. Sayaçlar ayrı kaydedilebilir. Bir sonraki tam uyku $B$’yi yeniden kurar. Bu nedenle zayıflama geri döndürülebilir. Salt okunur sınavda kullanım kaydı açılmaz.

Uyku sözcüğü burada girdisiz matris düzeltmesini ifade eder. [Uyku kolları](kanit/uyku.json) aynı düzeltmenin her olaydan hemen sonra ilgili bölgeye uygulanmasıyla da aynı son durumun elde edildiğini gösterir.

## 5. İpucu hangi adımlarla bir olaya dönüşür?

**Bağların okunması.** [Net.layers](model.py) her bölge için $Z=BD$ hesaplar. Ardından iki kez $Z \leftarrow Z+B(D-GZ)$ uygular. İlk 140 sütun tahmin, son sütun işaret denetimi içindir. Ayrı bir dizide $W$ her kanalın kendi normuna bölünür. Bölen en az 1’dir. Yazma, uyku ve kullanım kaynaklı değişiklik bu önbelleği geçersiz kılar.

**Adayların bulunması.** [Net.compete](model.py) açık kanalın ipucunu 2.944 hücrenin normalize edilmiş ilgili satırıyla çarpar. İki ipucunda puanlar toplanır. Mutlak uyarımı en yüksek 40 hücre başlangıç adayı olur. Her başlangıç hücresinin işareti uyarımından gelir. $G$ komşuluklarına göre ilk eş için iki dal denenir. Sonraki iki hücre daha önce seçilenlerin işaretleriyle uyumlu komşuların kesişiminden seçilir. Böylece ilk turda en çok 80 aday oluşur. Ağın taradığı ilk katmanın maliyeti hücre sayısıyla büyür.

**Karar.** Her dörtlünün dört $Z$ satırı işaretleriyle toplanır. Verilen kanallardaki sıfır olmayan konumlar kümesi $I$, ipucu $q$, adayın tahmini $y$ olsun. Sıfır eksik sayılır. Bu kural gerçek bir sıfırı silinmiş değerden ayıramaz.

$$
E=\sum_{i\in I}(y_i-q_i)^2
$$

| Denetim | [Net.recall](model.py) içindeki koşul |
|---|---|
| Geçerli dörtlü ve işaret | Dört uyumlu hücre bulunmalı, sabit giriş tahmini 95 ile 105 arasında olmalı |
| Yeterli bilgi | Verilen her kanalda en az 12 sıfırdan farklı değer |
| Uyum | En küçük $E$, $42 \times \mathrm{card}(I)$ değerini aşmamalı |
| Ayrışma | Farklı bölge veya hücre kümesine sahip en iyi diğer adayın hatası kazananınkinden 48’den fazla yüksek olmalı |
| Sayısal kararlılık | 140 değerin her birinin en yakın tamsayıya uzaklığı 0,25’ten küçük olmalı |

İlk deneme reddedilirse ve asıl ipucunda en az 12 dolu değer varsa arama 160 başlangıçla tekrarlanır. Kabul edilmiş yanlış yanıt bu ikinci şansı alamaz. Cevap tamsayıya yuvarlanarak int8 aralığına kırpılır. **Kabul bayrağı kapalıysa tahmin kullanılmamalıdır.** Aday farkı yalnız üretilen adayları kapsar ve olasılık biçiminde kalibre edilmiş bir güven ölçüsü değildir.

**Bir sese birden çok olay.** [Net.many](model.py) yalnız sesle 384 başlangıç kullanır. Tek kazanan ve fark koşulu yerine işaret, uyum ve yuvarlama sınırlarını geçen farklı olayları döndürür. Tek olayı seçmek için `net.recall(0, ses, context=mekan)` çağrısı ses ve mekânı birlikte kullanır. Bu kez dışarıda kalan 84 bayt puanlanır.

## 6. İlk olayı elle izleme

![Ses ipucundan bulunan dört kanalın sayıları](ornek.svg)

*Şekil 2. Tohum 765301, olay 0. Mavi değerler pozitif, turuncu değerler negatiftir. İlk satır girdidir. Dört alt satır Net.recall çıktısıdır.*

[ornek.py](ornek.py) boş ağla başlar. İlk dört bölge puanı 0,0109, 1,1104, −1,1333 ve 0,6055 olur. Yükler eşit olduğu için bölge 1 seçilir. Hücreler sırasıyla 28, 18, 21 ve 3, işaretleri +1, −1, +1 ve −1’dir. İlk ses bileşeni 38 olduğundan $W$’nin ilk sütununa bu hücreler için sırasıyla +38, −38, +38 ve −38 eklenir. $G_{28,18}$ bir azalır, $G_{28,21}$ bir artar.

Tüm 2.000 olay yazılıp uyku tamamlandıktan sonra yalnız ses satırı verilir. İlk turdaki kare hata yaklaşık 0,00261, izin verilen üst sınır 1.176’dır. Rakip farkı 14.839, sabit giriş 100,077 ve en büyük yuvarlama farkı 0,02312 ölçülür. İlk görüntü değerleri `52, 21, −22, −13, 7, 14, 14, −45` biçiminde geri gelir. Sınavdaki dört satırın **112 baytı da eşleşir**.

## 7. Uygulama sınırı

İzdüşüm, hücre seçimi, düzeltme ve kabul eşikleri tasarım kararlarıdır. Ağ deneyim geldikçe bağlantılarını değiştirir. Bu kuralın ağ tarafından keşfedildiği sonucu çıkarılamaz. Bir olay listesi ya da sorgu anahtarı saklanmaması da özel bilgilerin gizli kalmasını sağlamaz. Doğru ipucu ile eğitim içeriği yeniden üretilebilir. Yayındaki bütün deneyler sentetik veriden sıfırdan kurulabilir.
