# Bağlarca 8 · Tek gösterimle öğrenen çağrışımsal bellek

**Mustafa Akbaş · AkbasCore AI · 0.001 araştırma dizisi · 1 Ocak 2027**

[Önceki mimari](../Baglarca_5/) · [Mimari ve denklemler](MIMARI.md) · [Kanıtlar ve sınırlılıklar](KANITLAR.md) · [Sayısal ölçümler](kanit/olcumler.csv) · [Atıf](ATIF.bib)

## Araştırma sorusu

Bir ağ, her birini yalnız bir kez gördüğü 2.000 olaydan en az 1.900’ünü, tek bir kanaldan gelen ipucuyla geri getirebilir mi? Kalıcı durum ile onu kullanan kod birlikte en fazla 1.000.000 bayt tutmalı. Her olayda beş ayrı kanal var. Sorguda yalnızca bir kanal açık, diğer dördü gizli.

**Üç koşunun üçü de eşiği geçti.** Önceden seçilen kanalla 6.000 olaydan 5.992’si doğru kabul edildi (%99,87). Ağ her koşuda sıfırdan kuruldu. Bir ağın yükü 2.000 olaydı. Aynı olayların beş kanalını ayrı ayrı sorunca beşinin de doğru yanıtlandığı olay sayısı 5.990 oldu.

![İlk olayın gerçek sayısal girdisi ve geri çağrılan dört satırı](ornek.svg)

*Şekil 1. İlk olayın tek ses satırı ipucu olarak verildi. Ağın geri getirdiği diğer dört satırı sınav programı eğitimdeki olayla karşılaştırdı. Bu örneğin bütün sayıları [ornek.py](ornek.py) ile üretilebilir.*

Burada ses, görüntü, metin, mekân ve duygu adları beş **sentetik vektörün** işlevini anlatır. Ağın gerçek bir sesi anlaması, görüntü tanıması veya bir sözcüğün anlamını öğrenmesi ayrıca sınanmalıdır. Bu deney tek tek örneklerin bellekte tutulmasını ve yeniden kurulmasını ölçer.

## Bağlarca 5’ten 8’e

| Aşama | Geliştirilen mekanizma | Sonraki soruyu doğuran gözlem |
|---|---|---|
| [5 · Kavram](../Baglarca_5/) | Kavram başına 28 işaretli bayt ve duyu bağlantıları | Bir kavramın geçtiği ayrı olaylar nasıl saklanabilir? |
| [6 · Dağıtık dönüşümler](onceki/egit6.py) | Beş kanaldan ortak 64 işarete, oradan olaya. 1.536 özellik ve 100 tam veri turu | Gürültü altında koruma sağladı. Eğitim her olayı birçok kez kullandı. |
| [7 · Kalıcı ikili bağlar](onceki/bag7.py) | Bir kez görülen olayın eş etkinliklerini ikili bağlara yazma | Ana dizide ilk bin olaydan 987’si geri geldi. İkinci bin eklendiğinde toplam 666/2.000 kaldı. |
| [8 · İşaretli izler](model.py) | Dört hücreye ortak yazma, yanal düzeltme ve adaylar arasında seçim | Aynı ana dizide 2.000/2.000. Çok benzer ipuçları ve ek yük hâlâ zorlayıcı. |

Ortak yön, 28 baytlık kısa temsildir. Buradaki işaretli kanal ile daha eski alanlara ayrılmış 28 baytlık paket farklı anlam taşır. Bağlarca 5’in kavram çıktısını doğrudan 8’e bağlayan bir uçtan uca duyu deneyi yapılmadı. Bağlarca 6 ve 7’nin karşılaştırma için gereken kodları [onceki](onceki/) altında. [BAG-0008](../../../kayitlar/0001-0100/BAG-0008/) numaralı arşiv kaydı ayrı bir çalışmadır.

## Nasıl çalışır?

1. **Yazma.** 140 değer aynı anda gelir. Sabit bir izdüşüm ve geçmiş kullanım, 92 bölgeden birini ve o bölgedeki dört hücreyi seçer. Her hücre girdiyi artı veya eksi işaretle biriktirir.
2. **Uyku.** Ağ, hücrelerin birlikte etkinleşme matrisinden yanal düzeltmeyi yeniden hesaplar. Bu adımda eğitim örnekleri okunmaz.
3. **Hatırlama.** Tek kanal, olası hücre gruplarını etkinleştirir. Ağ ipucunu ne kadar iyi açıkladıklarını karşılaştırır ve güven koşulları sağlanmazsa yanıtı reddeder.
4. **Sınav.** Ayrı bir program gizli 112 baytı denetler. Tek bir yanlış değer veya ret, ilgili sorguyu başarısız kılar.

![Ana koşuda uyku bileşenlerinin katkısı ve ek yükte hatırlama oranı](sonuclar.svg)

*Şekil 2. Aynı başlangıçtan yapılan müdahalelerde yanal düzeltme 448 ek doğru sağladı. Seçici budama bu puanı korudu. Sağdaki eğri tek tohumdaki ek yük sınamasıdır. [Sayılar ve yöntem](KANITLAR.md).*

## CPU’da yeniden üretme

Depo kökünden başlayın. Referans ortam Linux, Python 3.12.16 ve NumPy 2.3.5. NumPy kuruluysa deneyler çevrimdışı çalışır. GPU, kullanıcı hesabı, özel dosya ve hazır ağırlık gerekmiyor.

```bash
cd surumler/0.001/Baglarca_8
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
sha256sum -c SHA256SUMS
python -B -m unittest -v test_baglarca8
python -B ornek.py
```

| Komut | Ne sınanır? |
|---|---|
| `python -B ornek.py` | 100 turda 2.000 yazma, yeniden açma, uyku, durum özeti ve ilk sesin 112/112 eşleşmesi |
| `python -B tekrarla.py` | Ana koşu, altı sınav koşulu, altı uyku kolu, tekrar sayım ve 22 çıktı özeti |
| `python -B tekrarla.py --tam --is 3` | Sekiz eğitim akışı, ek kontroller, 94 çıktı özeti, dört yayın tablosu ve önceki sürümler |
| `python -B karsilastir.py` | Yalnızca 6 ve 7’yi sıfırdan eğiterek karşılaştırmayı denetleme |

Varsayılan çalışma alanı geçicidir. Üretilen durumları, sorgu sonuçlarını ve tur kayıtlarını tutmak için **tekrarla.py** komutuna `--cikti` ile depo dışında henüz oluşmamış bir dizin verin. Örneğin aşağıdaki komut bütün deneyleri çalıştırır.

```bash
python -B tekrarla.py --tam --is 2 --cikti "$HOME/baglarca8-denetim"
```

`--is` aynı anda çalışan süreç sayısını sınırlar. Çıktılar yeni dizinin `sonuc` altındadır. Otomatik karşılaştırma birebir eşitlik arar. Farklı NumPy, işlemci, BLAS veya satır sonları etkili olabilir. Bir uyuşmazlıkta [doğrulama yöntemine](KANITLAR.md) bakın ve farklılık kaydını koruyun.

## Kodu kullanırken

- [model.py](model.py) art arda uyku için düzeltilen uygulamadır. [usage.py](usage.py) isteğe bağlı kullanım sayacıdır. Her ikisi ve sayaçları dahil kalıcı toplam **990.425 bayttır**. Python, NumPy, sınav araçları ve geçici RAM bu sınıra dahil değildir.
- [deney/model.py](deney/model.py) yayımlanan ana sonuçları üreten özgün araştırma kodudur. Art arda uyku kusurunu da yeniden üretir. İki sürümün ilk uyku sonucu sekiz akışta birebir aynıdır.
- [deney/PLAN.txt](deney/PLAN.txt) yerel deney planını, [kanit](kanit/) sayısal özetleri, [tekrarla.py](tekrarla.py) deney sırasını, [tablolar.py](tablolar.py) tabloların nasıl türetildiğini içerir.
- [Atıf kaydı](ATIF.bib) ile birlikte kullandığınız Git sürümünü, çekirdeği ve tohumları belirtin. [Depo lisansı](../../../LICENSE.md) geçerlidir.
