# Bir kararın sayısal izi

**Bağlarca 0.001 · Dibekgoz · AVUL 0.005 REV10 · K07 · 30 Aralık 2026**  
[Anlatıma dön](README.md) · [Görsel örnek](ikiz.svg) · [Hesabı yeniden çalıştır](izle.py) · [Dibekgoz kaynakları](https://github.com/ceceli33/Dibekgoz/tree/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005)

Bu ek üç hesabı ayırır. Duyu dönüşümü bir kaydı ortak yöne taşır. Eğitim seçimi kullanılacak blokları sabitler. Soruya bağlı okuma etkin blokların o anki örneklerle uyumunu kullanır. Metinde ondalık virgül, kod ve denklemlerde ondalık nokta kullanılmıştır. Tablolardaki değerler gösterim için yuvarlanmıştır.

## 1. Örneği bulmak

| Tanım | Değer |
|---|---|
| Havuz, grup, sıra, alan | A, K, 07, 17 |
| Soru tohumu | 320619727 + 1000 × 7 + 17 = 320626744 |
| İkiz çifti | Üretim sırası 0 ve 1, karıştırılmış dizide 195 ve 5 |
| Duyu bankaları | 531 ve 532, miktar başına 64’er kayıt |
| Sorgu ve seçeneklerin miktarları | Sorgu (9, 8, 9), seçenek sırası (10, 9, 8, 2) |
| Adresler | İlk resim 531 / 6 / 17, ilk ses 531 / 9 / 45. Sıra banka, miktar, sıfır tabanlı örnek. |

[Üreteç](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/world.py#L150) iki panonun görsel örneklerini ve duyusal işaretlerini ortak tutar. [Soru çağrısı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/pipeline.py#L223) karıştırmayı geri alacak indisleri de verir. İlk ikiz, iki ayrı girdi dizisinde ilk satırı almakla elde edilemez. `ix[:2]` uygulanmalıdır. K07 hesabında 256 satır aynı parti düzeninde işlenir.

Görseldeki kareler [resim üretecinden](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.004/taban/resim.py), dalgalar [ses üretecinden](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.004/taban/dalga.py) aynı tohumlarla üretildi. Her dalgada 40 örneklik 200 aralığın en büyük mutlak genliği gösterildi. Çizim her kayıt için kendi tepesine ölçeklendi. Ham sesin işareti veya sesler arası mutlak genlik bu çizimden çıkarılamaz.

## 2. Bayttan yöne

Örneğin ilk resminin 0 numaralı paketi ile ilk sesin 1 numaralı paketi aşağıdadır. Ortadaki ayırıcı görsel ve işitsel bölümleri ayırır. Değerler onaltılıktır.

```text
87 78 77 77 97 77 79 79 b7 99 4b e7 | 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88
88 88 88 88 88 88 88 88 88 88 88 88 | 78 74 77 57 66 85 77 77 87 65 66 87 cf f9 78 77
```

İlk resimde `87` baytının üst ve alt dört biti sırasıyla 8 ve 7’dir. Görsel kodlayıcı 85 paketi birlikte işler. Seste ilk genel paket atlanır ve 32 ayrıntı paketi çözülür. Buradaki tek paketler yönün tamamını belirlemez.

Duyu $m$ için özellik vektörünü $x_m$, öğrenilen ortalamayı $\mu_m$ ve tek sütunlu CCA ağırlığını $w_m$ ile gösterelim. [0.004 REV2 dönüşümü](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.004/src/ortak42.py) düzenleme değeri 0,015 olan 3 numaralı ayarı kullanır. [0.005 kodlayıcısı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/senses.py) aynı dönüşümü uygular.

$$
s_m=(x_m-\mu_m)^\top w_m,\qquad z_m=\frac{(s_m,1)}{\sqrt{s_m^2+1}}.
$$

| Kayıt | Birinci bileşen | İkinci bileşen |
|---|---:|---:|
| İlk görsel örneğin ilk girdisi | 0,007696 | 0,999970 |
| İlk sesli girdi | 0,631057 | 0,775736 |
| İkinci sesli girdi | 0,462148 | 0,886803 |
| Üçüncü sesli girdi | 0,572195 | 0,820118 |

İlk görsel pano satırının üç giriş yönü ile sonuç yönü yan yana getirildiğinde aşağıdaki sekiz sayı elde edilir.

```text
[0.007696  0.999970  -0.886010  0.463666  -0.794598  0.607137  -0.320024  0.947410]
```

[0.004’teki ayrıntılı özellik hesabı](../AVUL_0004_REV2/) · [Ortak kolun sıfırdan üretimi](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/base_public.py) · [Eski on alanın doğrulanması](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/legacy.py)

## 3. Eğitimde gözlemi gizlemek

Önceki eğitim aşamalarını [model_source.py](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/model_source.py#L40) deterministik tohumlarla yeniden kurar. V, U, T, N, E, F ve K grupları aynı son sınava farklı eğitim geçmişleriyle gelir. Kök her grupta bulunur. 1–3 geçmişten gelen bloklardır. Blok 4 tüm örneklerle, 5 ve 6 ayrı deneyim gruplarına ek vurgu yapılarak eğitilir. Gerektiğinde [blok 7](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/advance.py) eklenir. REV10 donmuş blokları güncellemez.

[Yeni eğitim](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/pipeline.py#L75) yalnız 0 numaralı eğitim bankasından 16.384 pano üretir. Gürültü olasılığı 0,12’dir. Her panoda dolu bir satır rastgele seçilir. O satırın tamamı sıfırlanır. İlk altı sayı sorgu, son iki sayı hedef olur. Böylece tahminciye hedefin bulunduğu satır verilmez.

**Ortak hata.** Kök ve 4, 5, 6 numaralı bloklar için tahminleri $y_j$, gözlenen yönü $t$ ile gösterelim. İki koşul aynı anda sağlanmalıdır.

$$
\min_j \lVert y_j-t\rVert_2 \ge 0.15,\qquad
\max_{j,k}\lVert y_j-y_k\rVert_2 < 0.15.
$$

[İkinci maske](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/brain10.py#L21) ilk gizlenen satırdan farklı bir dolu satır seçer. İki maskede de ortak hata veren en fazla 1.024 pano seçilir. Tekrar eğitiminde ilk maskeye ait örnekler kullanılır. K07 için 8.192 + 4 × 151 = 8.796 satırlık bir örnekleme kümesi oluşur. Kontrol bloğu 9 aynı sayıda tekrarı rastgele panolardan alır.

**Öğrenilen kısım.** [relay.fit](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/relay.py#L24), eğitim sorgularındaki skaler değerlerden [yoğunluk merkezleri](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/calibrate.py) çıkarır. Ardından iki girişli hücre katmanlarının ağırlıkları, yanlılıkları ve eksen eğrisi, tahmin ile gözlem arasındaki hatanın türevleriyle güncellenir. Aynı hücre iki aşamada kullanıldığı için iki kullanımdan gelen gradyanlar birleşir. 8 ve 9 numaralı bloklar 32’lik minibölükler ve aynı 1.600 güncelleme ile eğitilir. Aşağıdaki seçim kaybı, bu iç eğitim güncellemelerinden ayrı hesaplanır.

**Seçim.** Bir aday kümenin hatası ve ek kullanmayan temel kümeye göre kazancı şöyledir.

$$
\ell(y,t)=\log\left(1+\frac{\lVert y-t\rVert_2^2}{0.09^2}\right),
\qquad G_i=\ell_{i,\mathrm{temel}}-\ell_{i,\mathrm{aday}}.
$$

Ortalama kazanç en az −0,015, görünür satır sayısı 2, 3 ve 4 olan dilimlerin her birinde en az −0,06 olmalıdır. [Aday listesi](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/brain10.py#L59) boş ek kümesini, yeni tekli ve ikilileri, önceki ikilinin bir ekle genişletilmesini ve önceki seçimi içerir. Bu son seçenek ikiden fazla bloğu yeniden açabilir.

Uygun kümeler içinde en düşük ortalama kayıplı aday $L$ olsun. Aynı panodaki kayıp farkları $d_i=\ell_{i,A}-\ell_{i,L}$ için aşağıdaki koşulu sağlayanlar yakın kabul edilir.

$$
\bar d \le 0.65\,\frac{\operatorname{sd}(d)}{\sqrt{4096}}+0.001.
$$

Yakın kümelerden ek dizi yükü en düşük olan, eşitlikte ortalama kaybı en düşük olan seçilir. Son iç kontrol yeni bir arama açmaz.

| K07, kök dahil | Seçim kaybı | Liderden fark | Yakınlık sınırı | Etkin bayt |
|---|---:|---:|---:|---:|
| 0 + 5 + 8 | 0,699924 | 0 | 0,001000 | 2.984 |
| 0 + 5 + 6 + 8 | 0,704536 | 0,004612 | 0,005569 | 3.960 |
| Yalnız 0 | 0,708952 | 0,009027 | 0,008404 | 1.176 |

Yalnız kök en küçük yükü taşır ama yakınlık sınırının dışında kalır. Son kontrolde seçilen kümenin temel kümeye göre ortalama kazancı **0,026993**. İki, üç ve dört görünür örnekli dilimlerde sırasıyla 0,046913, 0,025910 ve 0,006945. İki ek de korunur.

## 4. Sınavda pano seçimi ve iki aşamalı hücre

Geçmişte $L$ pano olduğunda öğrenci şu biçimlerde veri görür. Burada baştaki parti boyutu gösterilmemiştir.

| Nesne | Biçim | Açıklama |
|---|---|---|
| Geçmiş | $L\times5\times8$ | Beş satıra kadar üç girdi ve sonuç yönleri |
| Pano işaretleri | $L\times8$ | Dört görsel yönün yan yana dizilişi |
| Sorgu ipucu | $8$ | Aynı miktarları gösteren başka görsel kayıtlar |
| Sorgu | $6$ | Üç gözlem yönü |
| Son tahmin | $2$ | Birim yön |

[Çağırma](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/recall.py#L11) her işaret ile ipucunun kosinüsünü hesaplar. En yüksek değeri paylaşan işaretlerin panoları eşit ağırlıkla birleştirilir. K07’de ilk ipucunun payları (1, 0), ikincinin (0, 1), tüm bileşenleri sıfırlanmış ipucunun (0,5, 0,5) olur. Son durum ayrı bir kontroldür.

[REV10 okuması](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/brain10.py#L35) yönü $s=z_1/z_2$ ile geri açar. Blok, değeri o blokta öğrenilmiş en yakın merkeze %99 yaklaştırır. Ardından öğrenilmiş eğriyi uygular. Eğrinin parametreleri $a,k$ olmak üzere normal dal $a+(\exp(ks)-1)/k$ biçimindedir. Sıfıra yakın $k$ için [yaklaşım ve ters dönüşüm](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/relay.py) kullanılır. Boş satırlar uyum hesabına girmez.

[İki girişli hücre](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/compose.py#L27) aynı ağırlıklarla iki giriş sırasını da işler. $R$ doğrultulmuş doğrusal birim, $P$ iki girdiyi değiştiren permütasyon, $u$ iki skalerden oluşan satır vektörü olsun.

$$
F(u)=\frac{R(uW+b)+R((Pu)W+b)}{2}V+c.
$$

Her blokta $W$ boyutu $2\times d$, $V$ boyutu $d\times h$ olur. $d$ gizli genişlik, $h$ çıkış hücresi sayısıdır. Önce işlenebilecek üç çiftin her biri değerlendirilir. Sonra ilk katmanın bir hücre çıktısı, kalan girdiyle aynı katmana yeniden verilir. Örneğin bir yol $F_j(F_i(a,c),b)$ biçimindedir. Bu simetri ve tekrar kullanım mimari varsayımdır. Çarpanların belirli bir aritmetik işleme karşılık gelmesi için etiket verilmez.

| Etkin blok | Genişlik $d$ | Hücre $h$ | Yol $3h^2$ | Tüm etkin dizi baytı |
|---|---:|---:|---:|---:|
| 0 | 24 | 8 | 192 | 1.176 |
| 5 | 24 | 6 | 108 | 976 |
| 8 | 20 | 6 | 108 | 832 |

## 5. Uyumdan son yöne

Blok $j$, hesap yolu $p$ ve görünür satır $r$ için dönüştürülmüş tahmin $\hat b_{jpr}$, gözlenmiş sonuç $b_{jr}$ olsun. Blok yollarının puanı şöyledir.

$$
e_{jpr}=\frac{\hat b_{jpr}-b_{jr}}{0.055},\qquad
S_{jp}=\sum_{r\ \mathrm{görünür}}\log\left[(1+e_{jpr}^2/3)^{-2}+0.002\right].
$$

En iyi sekiz yol tutulur. Bu sekiz yol için blok içi ağırlıklar $\operatorname{softmax}(S_{jp}/0.8)$ olur. Blok skoru $E_j=\max_p S_{jp}$ değeridir. Sorgu satırının tahminleri ters eğriden geçirilir ve arktanjantla açılara dönüştürülür. Sorunun doğru yanıtı bu hesaba katılmaz.

Kök ve korunan bloklar kümesi $B$ olsun. [Birleştirme kodu](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/joint59.py#L30) önce her bloğa $\exp(\max(-24,E_j-\max_k E_k))$ ağırlığını verir. $B$ içindeki her ağırlığı $B$’nin eleman sayısına böler, sonra tüm blokları birlikte normalize eder.

| İlk ipucu | En iyi uyum $E_j$ | Normalize pay | Sekiz yola kalan pay |
|---|---:|---:|---:|
| Kök 0 | −0,076498 | %32,58 | %24,43 |
| Blok 5 | −0,008153 | %34,88 | %34,88 |
| Blok 8 | −0,077582 | %32,54 | %32,54 |

K07’de $B$ yalnız köktür. Kök payının %25’i, yani toplamın yaklaşık **%8,14**’ü, ayrı hesaplanan ortak ön tahmine gider. Kalan %75’i kökün iç yolları arasında paylaşılır. Ek bloklar kendi paylarının tamamını iç yollarına verir. Yüzdelerde görülen küçük toplam farkı yuvarlamadandır.

[Ön tahmin](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/joint59.py#L28) kök ile korunan blokları kendi okuma ayarlarıyla değerlendirir. Birden fazla korunan blok varsa [transfer.fuse](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/transfer.py) birbirine yakın yönlerin desteğini kullanır. Hiç ek açılmadıysa bu ön tahmin doğrudan döner.

Ekler açıkken [compact.read](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/compact.py#L7) 25 açıdan en yüksek bireysel ağırlıklı 10’unu yoğunluk merkezi adayı yapar. Merkez $u$ için **tüm** açılar ağırlıklarıyla katkı verir.

$$
D(u)=\sum_i w_i\exp\left[-\frac{1}{2}\left(\frac{\theta_i-u}{0.075}\right)^2\right].
$$

En yoğun adaydan başlanır. Aynı çekirdekle yeniden ağırlıklandırılan açıların ortalaması iki kez alınır. Son açı $\theta$ için birim yön $(\sin\theta,\cos\theta)$ döner. [Dış puanlayıcı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/world.py#L213) bu aşamadan sonra seçenekleri karşılaştırır.

| Ölçüm | 10 olay | 9 olay | 8 olay | 2 olay | Yanıt |
|---|---:|---:|---:|---:|---:|
| İpucu 1 | 0,985643 | 0,991404 | **0,996191** | 0,046547 | 8 |
| İpucu 2 | **0,999764** | 0,998189 | 0,961412 | −0,144330 | 10 |
| İpucu yok | 0,996590 | **0,999025** | 0,984837 | −0,040480 | 9 |

En yüksek kosinüs tekil olmalıdır. İkinci soruda ilk iki seçeneğin farkı yalnızca 0,001574’tür. Bu yakınlık bir güven yüzdesi vermez. Tek başına kök yönleri (0,542695, 0,839930) ve (0,677364, 0,735648) olur. Seçilen ekler son yönleri değiştirse de bu iki kararı değiştirmez.

## 6. Kaynak geçmişi ve ölçüm sınırı

| Kaynak | Sabit içerik |
|---|---|
| Önceki mimari kaydı | [Bağlarca · AVUL 0.004 REV2](https://github.com/ceceli33/Ba-larca/tree/623796350cef7150067b778579783e132adbdb39/surumler/0.001/AVUL_0004_REV2) |
| Yeniden eğitilen ortak taban | [Dibekgoz · 0.004 REV2](https://github.com/ceceli33/Dibekgoz/tree/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004) |
| Yeni deney kaynağı | [30 Aralık 2026, 13.21 TSİ · 3746c30798a1ffab7f22031ae7efe877cec96b63](https://github.com/ceceli33/Dibekgoz/commit/3746c30798a1ffab7f22031ae7efe877cec96b63) |
| Deney ve Colab defteri | [30 Aralık 2026, 13.22 TSİ · f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a](https://github.com/ceceli33/Dibekgoz/commit/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a) |
| [Deney dosya listesi](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/MANIFEST.sha256) | SHA-256 `7d01e23860c602d3072805fbacff1856dba918e9c63354b9e7a00bb20efac048` |

Blok başına sekiz yol tutma, yoğunluk hesabı ve eşikler araştırma kararlarıdır. 42 tekil işlevden 30’u eğitime, altısı geliştirmeye, altısı saklı ailelere ayrılmıştır. 11–12. alanlar bilinen ilişki ailelerinin yeni örneklerini, 13–20. alanlar saklı aileleri ölçer. 100 adım tek bir araştırma akışıdır. 84 öğrenci aynı sıradaki soruları paylaşır. [Belirsizlik hesabı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/score.py#L34) yedi grubu ve iki havuzu aynı sıra içinde tutarak 12 sırayı 20.000 kez yerine koyarak örnekler. Kayıtlar sentetik görevlere aittir. Kaynak özetleri sürüm bütünlüğünü denetler, tek başına bağımsız zaman damgası sağlamaz.

[Deney planı ve 20 baraj](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/PLAN.md) · [Ham karar denetimi](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/gate.py) · [Tamsayı sayımı](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/src/counts.py) · [Tekrar adımları](README.md) · [Lisans](../../../LICENSE.md)
