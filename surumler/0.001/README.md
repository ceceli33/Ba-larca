# Bağlarca 0.001 · Bir şeklin hatırlanması

> **Güncel çağrışımsal bellek · Bağlarca 8** · [Tek gösterimle öğrenme](Baglarca_8/) · [Mimari](Baglarca_8/MIMARI.md) · [Örnek](Baglarca_8/ornek.svg) · [Bağlarca 6–8 karşılaştırması ve deneyler](Baglarca_8/KANITLAR.md) · [Kod](Baglarca_8/model.py) · [Atıf](Baglarca_8/ATIF.bib)

> **Güncel bütünleşik dil · Bağlarca 5 / AVUL X M08–M10** · [28 baytlık vektör](Baglarca_5/) · [Mimari](Baglarca_5/MIMARI.md) · [Şema](Baglarca_5/mimari.svg) · [Eğitim](Baglarca_5/vektor_egit.py)

> **Önceki uygulama · AVUL 0.007 REV2** · [Tek yol seçimi ve dört sayılı örnek](AVUL_0007_REV2/) · [Şema](AVUL_0007_REV2/karar.svg) · [Sabit deney kodu](https://github.com/ceceli33/Dibekgoz/tree/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/AVUL_0007_REV2.ipynb) · [Kaynak gösterimi](AVUL_0007_REV2/ATIF.bib)

> **Önceki uygulama · AVUL 0.006 REV1** · [Görüş çağırma ve son cevabı seçme](AVUL_0006_REV1/) · [Şema](AVUL_0006_REV1/karar.svg) · [Sabit deney kodu](https://github.com/ceceli33/Dibekgoz/tree/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006) · [Kaynak gösterimi](AVUL_0006_REV1/ATIF.bib)


**Geliştirme aşamasında** · Geliştirici **AkbasCore AI** · YZ **Dibekgoz** · Model **AVUL 0.001** · Mimari **Ba-larca (Bağlarca)**

[Üç boyutlu dosya](Baglarca_3B.html) · [Akademik inceleme](AKADEMIK.md) · [Çalıştırılabilir deney](https://github.com/ceceli33/Dibekgoz/tree/main/avul/0.001) · [Sınavı Colab'da aç](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.001/AVUL_0001.ipynb)

> **Önceki uygulama · 0.005 REV10** · [AVUL 0.005 REV10’da bağlam nasıl hatırlanıyor ve bağlantılar nasıl seçiliyor?](AVUL_0005_REV10/) · [K07’nin gerçek iki kararı](AVUL_0005_REV10/ikiz.svg) · [Dibekgoz deney kodu](https://github.com/ceceli33/Dibekgoz/tree/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/AVUL_0005_REV10.ipynb) · [Sabit teknik kayıt](https://github.com/ceceli33/Ba-larca/tree/6030983be170d0b73aa721bfb3df197ed0dbeaba/surumler/0.001/AVUL_0005_REV10)

> **Aynı mimarinin sonraki uygulaması** · [AVUL 0.004 REV2’de bir görüntü ve bir ses nasıl ağırlıklandırılıyor?](AVUL_0004_REV2/) Mustafa Akbaş · AkbasCore AI · [Sabit teknik kayıt](https://github.com/ceceli33/Ba-larca/tree/623796350cef7150067b778579783e132adbdb39/surumler/0.001/AVUL_0004_REV2)

## Birlikte bir soruyu çözelim

Önce üst sıraya bak. Sarı zeminli daire hangi ortamda olduğumuzu gösteriyor. Bu ortamda yeşil zeminli bir kare gördük. Ardından kırmızı zeminli bir üçgen geldi. Şimdi şekilleri biraz kaydırıp yeniden çizelim. Aynı ortamda yine kare varsa alttaki dört karttan hangisini beklersin?

![İlk eşleşme, yeniden çizilmiş soru ve dört yanıt. Ağın çıktısı üçüncü kart olan kırmızı zeminli üçgene en yakın.](ornek.png)

Öğrencinin ürettiği sayılar en çok **üçüncü karta** benzedi. İkinci kart da üçgendi, fakat zemini sarıydı. En yüksek benzerlik 0,9562 oldu. Bu sayı iki yönün ne kadar örtüştüğünü anlatır. Modelin yüzde 95,62 emin olduğu anlamına gelmez.

Bu, 01B REV10 sınavının 3 numaralı havuzunda ilk öğrencinin ilk akışındaki ilk sorudur. Örnek sırasıyla seçildi. Resimdeki numaralar bizim dosyadaki kartları bulmamızı sağlar. Öğrenciye kart numarası, isim veya doğru cevap gösterilmedi.

## 1 · Bir kart nasıl sayıya dönüşür?

Bağlarca, farklı duyumlardan çıkarılan küçük sayıların aynı düzende taşınmasını sağlar. Bu sürümde mimari, bu paketleri işleyen görme, seçme ve hatırlama bileşenlerini de kapsıyor. Program Python ile yazıldı.

| Paketteki yer | İçerik | Tutar |
|---|---|---:|
| 1–8. bayt | Resmin 16 bölgesindeki göreli aydınlık | 8 bayt |
| 9. bayt | İki renk farkı | 1 bayt |
| 10–12. bayt | Şeklin çevresindeki altı ölçü | 3 bayt |
| 13–28. bayt | Ses için 32 ölçü. Bu sınavda nötr | 16 bayt |
| **Toplam** | **56 ölçü, her biri 4 bit** | **28 bayt** |

Her ölçü 0 ile 15 arasında bir sayıya yuvarlanır. İki ölçü bir bayta sığar. #311 numaralı karenin 28 baytı aşağıda. Her iki karakter bir bayt gösteriyor. İlk satır görüntü, ikinci satır bu deneyde boş bırakılan ses alanı.

```text
C9 AC C0 0C C0 0C CC CC 00 14 19 14
88 88 88 88 88 88 88 88 88 88 88 88 88 88 88 88
```

Onaltılık düzende C, 12 demek. İlk iki ölçü 12 ve 9. Yeniden çizilen #293'te başlangıç `CA` oldu, yani 12 ve 10. Bir ayrıntı değişti ama öğrenci aynı ilişkiyi geri çağırabildi. Bu özetle asıl resmi eksiksiz geri çizmek mümkün değil. Bir sahne için birçok paket ve ayrıca öğrenilmiş ağırlıklar gerekir.

## 2 · Noktalar neden kümeleniyor?

![512 kartın üç boyuta indirgenmiş gösterimi. Yeşil zeminli kareden kırmızı zeminli üçgene seçilen gözlem bir okla işaretli.](kume.png)

Her nokta bir kart. Dört zemin rengi, dört şekil ve her biri için 32 çizim var. Toplam 512 kart ediyor. Noktanın rengini okumayı kolaylaştırmak için biz verdik. **Konumunu öğrencinin o kartı görünce ürettiği 32 sayıdan hesapladık.** Bu sayılar benzer olunca noktalar yan yana gelebilir. Aynı renkte birkaç küçük küme görebilirsin. Bir küme, öğrencinin o şeklin adını bildiğini tek başına kanıtlamaz.

32 yönü birden ekranda gösteremiyoruz. Sayıların karttan karta en fazla değiştiği üç yönü seçtik. Bu işleme temel bileşen analizi, kısaca PCA denir. Bu görünüm değişkenliğin %69,78'ini gösteriyor. Bazı noktalar gerçekte olduğundan yakın görünebilir. Sınav puanı 32 boyuttaki değerlerle hesaplandı.

## 3 · Bir bağ nasıl kurulur, sonra ne değişir?

İlk bölümün altıncı gözleminde öğrenci, #409 ile gösterilen ortamda #311 ve #82'yi art arda gördü. Bu çift o bölümde seçilen altı kayıttan biri oldu. Bellek, ortam ve ipucu birlikte geldiğinde karşılığa benzeyen bir çıktı üretecek şekilde güncellendi. Aynı kare başka bir ortamda farklı bir sonuca bağlanabilir.

![Birinci bölümde altı, ikincide beş, üçüncüde beş, son bölümde yedi gözlemin seçildiği dört aşama.](bolumler.png)

Her bölümde öğrenciye 12 çift sunuldu. Bu örnekte sırasıyla **6, 5, 5 ve 7** çift seçti. Çizgiler farklı kümelere ulaşıyor. Soluk çizgiler daha önceki seçimleri karşılaştırmak için çizimde kaldı. Her yeni seçim aynı sayısal belleği değiştiriyor. Bu dört bölümde ortak belleğin kapladığı yer **7.776 bayt** kaldı. Bir okun uzunluğu veya sayısı yeni bir sinir lifinin uzadığını göstermez.

Üç yeni bölüm gördükten sonra ilk soruya döndük. Öğrencinin yanıtı yine üçgene en yakındı. İkinci ve üçüncü okumayı yalnız değişimi görünür kılmak için ekledik. Bütün sınavdaki ortak bellek başarısı iki havuzda %80,88 ve %80,06 idi.

## 4 · Haritayı kendin incele

1. [Baglarca_3B.html](Baglarca_3B.html) dosyasını GitHub'da aç. **Download raw file** düğmesiyle indir ve tarayıcıda aç. Veriler dosyanın içinde, çevrimdışı inceleyebilirsin.
2. Haritayı sürükleyerek döndür. Bir noktaya dokunarak 28 baytlık paketi gör. #311 ve #293'ü karşılaştır.
3. Bölüm düğmeleriyle sırayla ilerle. **İlk soru** görünümünde aynı soruya verilen yanıtın nasıl değiştiğini izle.

[512 kart ve bölüm kayıtları](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/ornek.json) · [Hesaplama yöntemi](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/YONTEM_3B.md) · [Örneği üreten kod](https://github.com/ceceli33/Dibekgoz/blob/main/avul/0.001/ornek_3b.py)

## Sınav bize ne öğretti?

Öğrenci, kontrollü bir şekil dünyasında farklı çizimlerden ilişki hatırlayabiliyor. İki sınavda da altı ölçüt grubunun tamamı geçildi. Hatalar sürüyor. Bir görüntü değişince, değişimin kalıcı mı yoksa anlık bir yanılma mı olduğunu aynı akışta güvenilir biçimde ayırabildiğini henüz gösteremedik. [Bir sonraki sürümün tek hedefi](https://github.com/ceceli33/Dibekgoz/blob/main/avul/HEDEF.md) bu.

Bu sınav gerçek bir ormanı tanıma, konuşma anlama veya genel zekâ sınavı değildi. [Akademik incelemede](AKADEMIK.md) sayısal sonuçlar, bellek hesabı, eğitimde hangi bilgilerin kullanıldığı ve başarısız kontroller birlikte yer alıyor.
