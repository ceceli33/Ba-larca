# Bağlarca deney kitabı

[Proje](README.md) · [Kayıt dizini](kayitlar/) · [CSV](kayitlar/katalog.csv) · [Arşiv düzeni](ARSIV.md)

Küçük bir bellek bir sesi ne zaman tanımalı, hangi ayrıntıyı saklamalı ve önceki kararını nasıl sorgulamalı? Her bölüm bir deney defterine, o deneyin paketine ve ölçümlerine açılır. Ardışık bölümler farklı görevler ve örnekler kullanır. Doğru karar sayıları yalnızca aynı sınamanın yöntemleri arasında karşılaştırılabilir.

## Başlangıç · Duyudan tekil olaya

### [BAG-0001 · Duyusal bellek](kayitlar/0001-0100/BAG-0001/)

125 olay 4.096 bayta sığdı. Görüntüden ses özetine ulaşma başarısı olağan tekrarda %97, zor tekrarda %44,2 oldu.

[Defter](kayitlar/0001-0100/BAG-0001/README.md) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0001-r01)

### [BAG-0002 · Ortak temsil](kayitlar/0001-0100/BAG-0002/)

Ses ve el yazısı on Türkçe rakam sözcüğüyle eşlendi. Eğitim dışındaki iki kişide ağ 63/100, basit sınıf ortalaması 74/100 doğru verdi.

[Defter](kayitlar/0001-0100/BAG-0002/README.md) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0002-r01)

### [BAG-0003 · Kavram ve ayrıntı](kayitlar/0001-0100/BAG-0003/)

Aynı el yazısını 500 adaydan bulurken dört baytlık ağ izi 373/4.000, görsel ayrıntı izi 3.062/4.000 doğru verdi.

[Defter](kayitlar/0001-0100/BAG-0003/README.md) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0003-r01)

### [BAG-0004 · Aynı kavramın farklı anıları](kayitlar/0001-0100/BAG-0004/)

16 baytlık kayıtla ikinci grupta 306/320 doğru adres bulundu. Saklanan kavramın da doğru olması istendiğinde bu sayı 291 oldu.

[Defter](kayitlar/0001-0100/BAG-0004/README.md) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0004-r01)

## Eksik bilgi, gürültü ve tekrar dinleme

### [BAG-0005 · Hangi durumda ikinci duyu yeni bilgi sağlıyor?](kayitlar/0001-0100/BAG-0005/)

Aynı 160 uyarı hakkıyla önceki güven puanı 232 hatanın 103’ünü, öğrenilen hata tahmini 149’unu yakaladı. Ayrı bir sınamada yalnız sesle 640 kararın 505’i doğruydu. 160 ek görüntüyü beklenen kazanca göre seçince 554, sonradan denenen belirsizlik kuralıyla 568 doğru karar elde edildi.

Bir duyudan üretilen tahmini bağımsız bir gözlem gibi yazmak gerçek düzeltmeyi geciktirdi. Dört deneyin her biri ayrı bir mekanizmayı sınadı.

[Plan](kayitlar/0001-0100/BAG-0005/PLAN.md) · [Yöntem](kayitlar/0001-0100/BAG-0005/merkez/RAPOR.md) · [Sayımlar](kayitlar/0001-0100/BAG-0005/merkez/secim.json) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0005-r01)

### [BAG-0006 · Alt ve üst frekans sınırları ne zaman işe yarıyor?](kayitlar/0001-0100/BAG-0006/)

Uç frekanslarda parazit varken 180–3.000 Hz aralığını korumak, 80 eski ses içinde doğru ilk aday sayısını 58’den 80’e çıkardı. Ağ bu doğru adayların yalnızca 47’sine yeterince güvendi. İkinci konuşmacı grubunda ilk aday 42’den 80’e, doğru kabul 0’dan 71’e çıktı.

Beyaz gürültüde ve rakip konuşmada aynı filtre yetersiz kaldı. Sınırların dışında kalan yararlı ses ayrıntıları da kaybolabiliyor.

[Plan](kayitlar/0001-0100/BAG-0006/PLAN.md) · [Yöntem](kayitlar/0001-0100/BAG-0006/frekans/RAPOR.md) · [Sayımlar](kayitlar/0001-0100/BAG-0006/frekans/sonuc.json) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0006-r01)

### [BAG-0007 · İkinci kez dinlemenin bedeli ne?](kayitlar/0001-0100/BAG-0007/)

Ek deneyde ağ bir sesi kabul etme, reddetme veya yeniden dinleme seçeneklerine puan verdi. 120 ek ölçümle 480 sorguda doğru karar sayısı 471’den 473’e çıktı. 240 eski sorgunun 236’sı tanındı. 240 yeni sorgunun üçü eski sanıldı.

Ses düzeyi 2 dB yükseldiğinde doğru eski kabulü 236’dan 51’e düştü. Bu nedenle sonuç girdi düzeyine duyarlı.

[Plan](kayitlar/0001-0100/BAG-0007/PLAN.md) · [Yöntem](kayitlar/0001-0100/BAG-0007/ortak/RAPOR.md) · [Sayımlar](kayitlar/0001-0100/BAG-0007/ortak/dinle.json) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0007-r01)

### [BAG-0008 · Kısa bir izden aynı söyleyiş bulunabilir mi?](kayitlar/0001-0100/BAG-0008/)

Alt frekansları daha dar aralıklara ayıran 16 bantlı iz, ayrılan gruptaki 240 eski sorgunun 203’ünü doğru kabul etti. 240 yeni sorgudan üçü eski sanıldı. Toplam 440/480 doğru karar elde edildi. Galeri ile yeni söyleyişler yer değiştirince 445/480 doğru çıktı.

Dalgayı %1 uzatıp perdesini de değiştirince doğru eski kabulü 1/240’a indi. Ek arama bunu 179’a çıkardı, ancak 18 yeni sorguyu eski sandı.

[Plan](kayitlar/0001-0100/BAG-0008/PLAN.md) · [Yöntem](kayitlar/0001-0100/BAG-0008/tepe/RAPOR.md) · [Sayımlar](kayitlar/0001-0100/BAG-0008/tepe/sonuc.json) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0008-r01)

### [BAG-0009 · Tüm sesleri yeniden ölçmek gerekiyor mu?](kayitlar/0001-0100/BAG-0009/)

160 yeni ses kaydından üretilen 480 sorgunun 60’ında ikinci ölçüm istendi. Doğru karar sayısı 443’ten 449’a çıktı. Öğrenilen bant sınırları beyaz gürültüde beş eski kaydı daha tanırken tüm parazitler birlikte sayıldığında üç net doğru kaybetti.

Hız değişimi, perde ve ortak ölçüm hatası hâlâ sorunlu. Ek ölçüm aynı sesin başka bir parazitle tekrar gözlenebildiğini varsayıyor.

[Plan](kayitlar/0001-0100/BAG-0009/PLAN.md) · [Yöntem](kayitlar/0001-0100/BAG-0009/beyaz/RAPOR.md) · [Sayımlar](kayitlar/0001-0100/BAG-0009/son/main.json) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0009-r01)

## Güven, denetim ve bellek değişikliği

### [BAG-0010 · İki kaynak aynı yanlışı yaparsa ne olur?](kayitlar/0001-0100/BAG-0010/)

Bellek benzetiminde farklı bir yoldan gelen gecikmeli sonuç, 1.024 yanıltıcı olayda yanlış kalıcı yazmayı 877’den 41’e indirdi. Yararlı olaylardaki doğru yazma da 874’ten 863’e düştü. Ayrı ses deneyinde hız ve perde değişirken iki grubun doğru eski kabulleri 84 ve 79’dan 167 ve 140’a çıktı.

Ortak hata gecikmeli kaynağa da ulaştığında 866 yanlış kayıt yazıldı. Olağan ses hızında önceki yöntemin üstün olduğu koşullar sürdü.

[Plan](kayitlar/0001-0100/BAG-0010/PLAN.md) · [Yöntem](kayitlar/0001-0100/BAG-0010/ani/RAPOR.md) · [Sayımlar](kayitlar/0001-0100/BAG-0010/ani/sonuc.json) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0010-r01)

### [BAG-0011 · Ağ kendi yanılgısını nasıl düzeltiyor?](kayitlar/0001-0100/BAG-0011/)

Ana grupta 55 yanlış eylem beklentisi ve üç hatalı içerik düzeldi. Sistem bu sırada altı sağlam kaydı bozdu. Ayrı 12 grupta sekiz eylemden sonra yalnız şüpheli durumlarda 16’ya tamamlamak 824 hatanın 800’ünü düzeltti ve 10.437 sağlam kaydın ikisini bozdu. 11.261 kayıtta 26 hata kaldı. Hiçbir anı silinmedi.

İki ölçüm aynı yönde sistematik hata taşıdığında toplam hata 824’ten 849’a yükseldi. Bu deney aynı olaya yeniden erişilebilen yapay bir ortamda yapıldı.

[Plan](kayitlar/0001-0100/BAG-0011/PLAN.md) · [Yöntem](kayitlar/0001-0100/BAG-0011/hata.md) · [Sayımlar](kayitlar/0001-0100/BAG-0011/out/ek.json) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0011-r01)

### [BAG-0012 · Bağlarca 9 ve AVUL M28-C](kayitlar/0001-0100/BAG-0012/)

Bir satır 28 sayı taşıyor. Bir olay, beş satırdan oluşuyor. Bağlarca 9’un bir ipucuyla olayı bulması ve AVUL’un sekiz eski olaya göre yeni karar vermesi iki ayrı okumadır. Kaydın ilk bölümü ortak yazmayı, ikincisi 506 parametreli ağın hesabını, son bölümü bilgi eksikliği ile karar hatasını ayıran sınamaları anlatıyor.

![Ortak yazımın ardından ipucuyla arama veya sekiz olayı açarak tek ağla karar verme](gorseller/bag-0012/mimari.svg)

[Vektör](kayitlar/0001-0100/BAG-0012/BELLEK.md) · [Motor](kayitlar/0001-0100/BAG-0012/MOTOR.md) · [Ek kontroller](kayitlar/0001-0100/BAG-0012/DENEY.md) · [Deney paketi](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0012-r01) · [AVUL’un özgün kaydı](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/)

<a name="avul"></a>

## Ortak çalışma · Bağlarca ve AVUL

BAG-0011’de ağın yanlış bir anıyı yeni deneyimle düzeltmesini araştırdık. Burada aynı soruyu bir adım ileri taşıyoruz. **Ağın seçtiği deneme de hatalı gözlemi onaylıyorsa sağlam anıya ne olur?** Bu bölümdeki yedi serinin kayıt numaraları AVUL’a aittir. Bağlarca ve AVUL ayrı numaralandırılır.

| AVUL kaydı | Soru ve bulgu |
|---|---|
| [T101–T110 · Duyuları bağlamak](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T101-T110/SONUC.md) | Ses ve görüntü iki yönde bağlandı. 32 örnek zaman kayması 8.192 sorguda doğru sayısını 7.774’ten 7.054’e düşürdü. |
| [T111–T120 · İlk ses ve piksel](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T111-T120/SONUC.md) | Ses, el yazısı, web simgesi, metin ve kamera izleri aynı on anlama bağlandı. Tanıdık 2.000 sunumda 1.997 doğru sözcük elde edildi. Yeni konuşmacıda 35/80 doğru bulundu. |
| [T121–T130 · Hatayı sınamak](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T121-T130/SONUC.md) | Ağın tahminlerinden yararlanan bir seçim kuralıyla ek eylem denendi. Etkin deneme beş ortamın ikisinde hedefleri karşıladı. |
| [T131–T140 · Anıya itiraz etmek](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T131-T140/SONUC.md) | Yeni düzende beş ortamın dördü geçti. 80 sabit kayıtta bağımsız eylem sonucu varken hasar görülmedi. Aynı yanlış geri bildirime de taşındığında 69 kayıt en az bir kez bozuldu. |
| [T141–T150 · Bağımsız kanıt ve geçici cevap](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T141-T150/SONUC.md) | Ağın güvenilir kaynağı bulmasına yardım eden deneme, altı ortamın dördünde iki bellek ölçütünü birlikte karşıladı. Seyrek yanıtta ve her yol aynı yanlışı kopyaladığında zorlandı. |
| [T151–T160 · Yaşarken değişen eylem ağı](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T151-T160/SONUC.md) | AVUL 0.4’te 144 yaşamın hepsinde eylem ağırlıkları ve hız katsayıları değişti. 69.120 ilk eylemin 63.963’ü doğruydu. Sağlam anıları koruma hedefi altı ortamda da kaçtı. |
| [T161–T170 · Sağlam anıyı korumayı öğrenme](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T161-T170/SONUC.md) | Üç ortam geçti. Bütün kaynaklar aynı yanlışı tekrarladığında 120 sağlam anının 107’si en az bir kez yanlış okundu. |

Serilerin koşulları değiştiği için geçilen ortam sayıları tek başına ilerlemeyi göstermez. Deneylerde benzetim ve kayıtlı duyu izleri kullanıldı.

### Aynı dünyalarda karşılaştırma

T160 ve T170’i aynı 24 yeni başlangıçta sınadık. Her birinde beş sabit ve beş değişen adres vardı. Altı ortam boyunca her türden 720 adresi izledik.

| Ölçüm | T160 | T170 |
|---|---:|---:|
| En az bir kez yanlış okunan sabit adres | 224 | 119 |
| Hem değişimi hem geri dönüşü doğru izleyen adres | 638 | 523 |

T170 son turda bütün sabit adresleri doğru okudu. Önceki turlarda 119 adresin bir süre yanlış okunması, yalnızca son cevaba bakmanın neden yetersiz olduğunu gösteriyor. Eğitimde ilk anıyla uyuşan gecikmiş işaretlerin hata maliyetini 16 kat artırdık. Bu seçim eski cevabı korumayı kolaylaştırırken yeni bilgiyi yerleştirmeyi zorlaştırabilir.

[AVUL deney dizini](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/arsiv/README.md) · [T170 sayımları](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T161-T170/sonuclar/T170.json) · [Tekrar komutu](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T161-T170/tekrar.sh)

## Açık soru

T140 sonrasındaki [bekleme denemesinde](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T131-T140/kod/sure.py) dokuz ziyarete yayılan destek beklemek sekiz tur süren yanıltmada 64 hasarı sıfıra indirdi. Yanıltma 12 tur sürünce 80 kaydın 77’si bozuldu. T170’te de bütün kaynaklar aynı hatayı taşıdığında koruma zayıfladı. **Ağ yeni öğrendiği doğru bilgiyi de ilk anısı kadar iyi koruyabilir mi?**

**Araştırma devam ediyor.**
