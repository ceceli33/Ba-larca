# Bağlarca 9 ve AVUL M28-C

**BAG-0012 · Mustafa Akbaş · AkbasCore AI · 2 Ocak 2027**

**Aynı çizimde, aynı ağırlıklarla, altı karar nasıl değişti?** On dört noktalı bir taslakta altı hareket önerdik. Geçmişte hangi hareketin korunduğunu değiştirdiğimizde ağ başka parçaları korumaya değer buldu. Bugünkü çizime, ipuçlarına ve motorun ağırlıklarına dokunmadık.

[**Araştırmayı oku**](kayitlar/0001-0100/BAG-0012/) · [28 baytlık vektör](kayitlar/0001-0100/BAG-0012/BELLEK.md) · [Tek motorun denklemleri](kayitlar/0001-0100/BAG-0012/MOTOR.md) · [Deneyler ve sınırlar](kayitlar/0001-0100/BAG-0012/DENEY.md) · [ZIP ve SHA-256](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0012-r01) · [Atıf](kayitlar/0001-0100/BAG-0012/ATIF.md) · [AVUL M28-C](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/)

![İlk geçmişle 1 ve 13 korunuyor. Aynı çizim farklı geçmişle 2, 6, 8 ve 9'u koruyor.](gorseller/bag-0012/gecmis.svg)

Bağlarca 9’da bir satır 28 işaretli bayt, beş satır bir olaydır. Bağımsız bellek tek ipucuyla 4.000 sentetik olay arasında arama yapar. AVUL için uyarlanan bellek sekiz geçmiş olayı açar. Tek bir sinir ağı bu geçmişteki ilişkilerle bugünkü hareketleri birleştirip 14 eylem ve 14 konum üretir.

| Sınama | Sonuç |
|---|---|
| Bir kanal görünürken diğer 112 baytı tam geri çağırma | Üç belleğin her birinde 20.000/20.000 temiz sorgu |
| Aynı ilk ipucuna yanlış ek bağlam verme | Üç belleğin her birinde 200/200 kez diğer olay çağrıldı |
| Dört hareketi yeniden kurup ikisini koruma | Üç eğitimde ayrı ayrı 512/512 tam çizim |
| Hareket ve ipuçlarını birlikte yarıya indirme | Her eğitimde 0/128 tam çizim, kurala erişen ayrı kontrolde 128/128 |

Tek motorun kaynakları, bir ağırlık dosyası ve sekiz olaylık bellek kaydı 74.630 bayt tutar. Çalışma belleği bu hesaba girmez. [Tekrarlanabilir paket](kayitlar/0001-0100/BAG-0012/) her iki uygulamayı sıfırdan kurar. Gerçek bir resmin estetik değerine karar verme bu deneyin kapsamı dışındadır.

---

# Bağlarca 8 · Bir ipucundan dört eksik kanala

**Mustafa Akbaş · AkbasCore AI · Bağlarca 0.001 · 1 Ocak 2027**

Bir olayın beş kanalını ağa bir kez gösterdik. Ağ 2.000 olay öğrendikten sonra kapatılıp açıldı. Her olay için önceden seçtiğimiz tek kanalı verdik. Geri kalan **112 baytın tamamını** doğru üretmesini ve yanıtı kabul etmesini istedik. Üç ayrı ağın sonucu **2.000, 1.992 ve 2.000 doğru** oldu. Her ağ 2.000 olayla sınandı.

[**Bağlarca 8 ve çalıştırma adımları**](surumler/0.001/Baglarca_8/) · [Mimari ve denklemler](surumler/0.001/Baglarca_8/MIMARI.md) · [Deneyler ve sınırlar](surumler/0.001/Baglarca_8/KANITLAR.md) · [Ölçümler](surumler/0.001/Baglarca_8/kanit/olcumler.csv) · [Atıf](surumler/0.001/Baglarca_8/ATIF.bib)

![İlk sentetik olayda ses olarak adlandırılan 28 sayının dört kanalı geri getirmesi](surumler/0.001/Baglarca_8/ornek.svg)

Bu deneyde kanal adları sentetik sayı dizilerini temsil ediyor. 975.942 bayt, tek ağın kaydedilmiş durumudur. Çalışma belleği ayrıca ölçüldü. Birbirine çok yakın seslerde yanlış kabul ve 2.000 olayın üzerindeki kapasite kaybı [sonuçlarda](surumler/0.001/Baglarca_8/KANITLAR.md) görülebilir.

---

# Bağlarca 5 · Bir kavramın 28 baytı

**Mustafa Akbaş · AkbasCore AI · Bağlarca 0.001 · AVUL X / M08–M10 · 1 Ocak 2027**

Bir sözcüğün dört kısa açıklaması 28 işaretli sayıya nasıl dönüşür? [Çalıştırılabilir örnek](surumler/0.001/Baglarca_5/) üç yapay kavramı sıfırdan eğitiyor. Aynı kavram uzayına metnin, görüntünün ve sesin nasıl bağlandığını aşağıdaki şema gösteriyor.

[**Bağlarca 5 vektör tasarımı ve mimarisi**](surumler/0.001/Baglarca_5/MIMARI.md) · [Kavram eğitimi](surumler/0.001/Baglarca_5/vektor_egit.py) · [Dil ve duyu çekirdeği](surumler/0.001/Baglarca_5/baglarca5.py) · [Atıf](surumler/0.001/Baglarca_5/ATIF.bib)

![Üç yapay kavramın vektörleri ve Bağlarca 5 mimarisi](surumler/0.001/Baglarca_5/mimari.svg)

Bir kavram satırı 28 bayttır. Uygulamadaki 48 satır toplam 1.344 bayt tutar. Kök adları, duyu prototipleri ve dil ağları ayrıca saklanır. Örnekler, özel eğitim verisine ve hazır ağırlıklara ihtiyaç duymadan çalışır.

---

# Bağlarca 0.001 · Hangi yol uyansın?

**Mustafa Akbaş · AkbasCore AI · Dibekgoz · AVUL 0.007 REV2 · 30 Aralık 2026 · Araştırma sürüyor**

İlk tahmininden sonra duran bir ağ, ihtiyaç duyduğunda iki ek yoldan birini sonuçlarını görmeden seçebilir mi? Aynı 28 baytlık paketleri iki biçimde okuyan ağ, 430.080 soruda 132.241 kez ek görüş istedi. Aynı açılışlarda sürekli daha iyi olan grubu kullanmaya göre **2.246 ek doğru** üretti. İki grubu da kullanan güçlü kontroller daha yüksek puan aldı.

[**Mimariyi ve dört sayılı örneği incele**](surumler/0.001/AVUL_0007_REV2/) · [Önceki mimari](surumler/0.001/AVUL_0006_REV1/) · [Sabit kod ve sonuçlar](https://github.com/ceceli33/Dibekgoz/tree/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/AVUL_0007_REV2.ipynb) · [Atıf](surumler/0.001/AVUL_0007_REV2/ATIF.bib)

![Duyu paketleri, öğrenilmiş kapı, seçim ve kabul](surumler/0.001/AVUL_0007_REV2/karar.svg)

---

# Bağlarca 0.001 · İlk cevap ne zaman yeniden düşünülmeli?

**Mustafa Akbaş · AkbasCore AI · Dibekgoz · AVUL 0.006 REV1 · 30 Aralık 2026 · Araştırma sürüyor**

K07 önce 4 yanıtını verdi. İki ek görüş istedi. Görüşlerden biri 4, diğeri 2’ye yakındı. **Neden çoğunluğa uymayıp 2’yi seçti?** İlk sinir ağı ek görüş isteyip istemeyeceğini, ikincisi hangi yanıtı kullanacağını öğrendi. Bu soruda doğruyu buldu. Başka bir soruda aynı mekanizma doğru yanıtını bozdu.

[**İki kararı adım adım incele**](surumler/0.001/AVUL_0006_REV1/) · [Önceki mimari](surumler/0.001/AVUL_0005_REV10/) · [Sabit Dibekgoz kodu](https://github.com/ceceli33/Dibekgoz/tree/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006/AVUL_0006_REV1.ipynb) · [Atıf](surumler/0.001/AVUL_0006_REV1/ATIF.bib)

![G kapısı ve H seçicisinin 430.080 son karardaki davranışı](surumler/0.001/AVUL_0006_REV1/karar.svg)

**REV10’dan gelenler** · 28 baytlık paketler, dönüştürücü, eski bağlantılar ve 20 alanın barajları korundu. **REV1'in eklediği** · Hangi soruda çalışmayı genişleteceğini ve hangi cevabı kabul edeceğini öğrendi. İki havuzda da 84/84 öğrenci geçti. Aynı sorularda ilk yanıta göre 1.760 doğru kazanıldı. Sabit ikili okuma bu sürümden 3.662 fazla doğru verdi. Açılış ağının doğruluk katkısı bütün kontrollerde ayrıştırılamadı.

---

# Bağlarca 0.001

**Mustafa Akbaş · AkbasCore AI**  
Dibekgoz · AVUL 0.005 REV10 · 30 Aralık 2026 · **Araştırma ve geliştirme sürüyor**

## Üç girdili ilişkiler, bağlamı hatırlama ve bağlantı seçimi

**Aynı sesli soru, aynı ağırlıklar. K07 neden önce 8, sonra 10 dedi?** Öğrenci iki görsel örnek grubunu da gördü. Son anda gösterilen dört resim, hangi grubun kullanılacağını değiştirdi. İpucu kaldırılınca iki yanıt da 9 oldu.

[**Mimariyi incele**](surumler/0.001/AVUL_0005_REV10/) · [Hesabı adım adım izle](surumler/0.001/AVUL_0005_REV10/HESAP.md) · [Etkileşimli örneği indirip aç](surumler/0.001/AVUL_0005_REV10/K07.html) · [Dibekgoz deney kodu](https://github.com/ceceli33/Dibekgoz/tree/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005) · [Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/AVUL_0005_REV10.ipynb)

![K07’nin gerçek görsel örnekleri ve sesli sorgusu. İlk ipucuyla birinci, ikinci ipucuyla ikinci geçmiş çağrılıyor.](surumler/0.001/AVUL_0005_REV10/ikiz.svg)

**0.004 REV2’den ne değişti?** Bağlarca’nın 28 baytlık biçimi, görüntü ve sesi aynı eksene taşıyan dönüşüm ve ilk on beceri korundu. Yeni kol üç girdili ilişkileri örneklerden çıkarıyor. Hangi ek bağlantıların kullanılacağı eğitimde belirleniyor. Sınavda gözleme göre hatırlanan bağlam ve etkin blokların oy ağırlıkları değişiyor.

| Şema | Açıklanan mekanizma |
|---|---|
| [Duyudan tahmine](surumler/0.001/AVUL_0005_REV10/mimari.svg) | İlk on becerinin korunan kolu ve eklenen üç girdili ilişki ağı |
| [Bağlantı seçimi](surumler/0.001/AVUL_0005_REV10/secim.svg) | K07’nin 20 aday arasından 5 ve 8 numaralı ekleri seçmesi |
| [Bir bloğun içi](surumler/0.001/AVUL_0005_REV10/blok.svg) | Öğrenilmiş iki girişli hücrelerden 408 olası yola ve 25 oya geçiş |
| [Gerçek soru çifti](surumler/0.001/AVUL_0005_REV10/ikiz.svg) | Aynı sesli sorunun iki farklı görsel geçmişle çözülmesi |

**[Deney sonuçları](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/ANA_SONUCLAR.csv)** · Ana ve ek havuzlarda 84/84 ağ yirmi alanı geçti. Ana doğruluk %93,34. Önceki dört havuzda geriye dönük geçiş 83/84 kaldı. Sabit ikiliye göre etkin dizi yükü %21,85 azaldı ve 4.552 doğru kaybedildi. Aynı bağlantılardan daha iyi yanıt çıkarma çalışması devam ediyor.

**Proje ve mimari fikri** Mustafa Akbaş · **Geliştirici** AkbasCore AI · **Mimari** Ba-larca (Bağlarca) 0.001 · **Model** AVUL 0.005 REV10

[Sabit teknik kayıt](https://github.com/ceceli33/Ba-larca/tree/6030983be170d0b73aa721bfb3df197ed0dbeaba/surumler/0.001/AVUL_0005_REV10) · [Değişiklik kaydı](https://github.com/ceceli33/Ba-larca/commit/6030983be170d0b73aa721bfb3df197ed0dbeaba) · [BibTeX](surumler/0.001/AVUL_0005_REV10/ATIF.bib) · [Dosya özetleri](surumler/0.001/AVUL_0005_REV10/SHA256SUMS) · [Bağımsız sayım](surumler/0.001/AVUL_0005_REV10/say.py) · [K07’yi yeniden hesapla](surumler/0.001/AVUL_0005_REV10/izle.py) · [20 alanın koşulları](https://github.com/ceceli33/Dibekgoz/blob/f9a9b0bbd4eafc3d5f83f928d055cb6254dc3a8a/avul/0.005/PLAN.md) · [Lisans](LICENSE.md)

---

## Önceki uygulama · AVUL 0.004 REV2

**Mustafa Akbaş · AkbasCore AI** — Dibekgoz · AVUL 0.004 REV2 · 30 Aralık 2026 · Geliştirme aşamasında

## 28 baytlık paketlerden görüntü ve ses arasında ilişki aktarımı

**Aynı sesli soruya niçin önce dört, sonra altı yanıtını verdi?** Ağ üç görsel örnek gördü. İkinci panoda yalnızca örneklerin sonuçları değişti. Ağırlıklar sabit kaldı. Görsel geçmiş, 16 kanallı geçici bellekte farklı değerler oluşturdu. Ağ aynı sesli sorgu için bu kez başka bir yön tahmin etti.

[**Mimariyi ve ağırlık hesabını adım adım incele**](surumler/0.001/AVUL_0004_REV2/) · [İki kararın görseli](surumler/0.001/AVUL_0004_REV2/akis.svg) · [Deneyi Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004/AVUL_0004_REV2.ipynb) · [Deney kodu ve sonuçlar](https://github.com/ceceli33/Dibekgoz/tree/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004)

Bir Bağlarca paketi 12 görsel ve 16 işitsel bayt taşır. Bu uygulamada bir görüntü 85, bir ses kaydı 33 pakettir. İki duyunun özelliklerinden ortak bir eksen öğrenilir. Ardından 4.882 parametreli ilişki ağı örneklerden sonraki gözlemi tahmin eder. 10 alanın ikisinde doğrudan duyu eşleştirme, sekizinde ilişki ağı sınanır.

İki sınav havuzunda **58.851 / 61.440 doğru (%95,79)**. Sabit kapılı kontrol %95,90 elde etti. [Teknik kayıt](surumler/0.001/AVUL_0004_REV2/README.md), aynı sorunun gerçek baytlarını, ağırlıklı toplamlarını, bellek adımlarını, karşılaştırmaları ve deneyin sınırlarını içerir.

**Proje ve mimari fikri** Mustafa Akbaş · **Geliştirici** AkbasCore AI · **Mimari** Ba-larca (Bağlarca) 0.001 · **Model** AVUL 0.004 REV2

[Sabit teknik kayıt](https://github.com/ceceli33/Ba-larca/tree/623796350cef7150067b778579783e132adbdb39/surumler/0.001/AVUL_0004_REV2) · [Değişiklik kaydı](https://github.com/ceceli33/Ba-larca/commit/623796350cef7150067b778579783e132adbdb39) · [Atıf için BibTeX](surumler/0.001/AVUL_0004_REV2/ATIF.bib) · [SHA-256 dosya listesi](surumler/0.001/AVUL_0004_REV2/SHA256SUMS) · [Doğrulama programı](surumler/0.001/AVUL_0004_REV2/izle.py) · [Lisans](LICENSE.md)

---

## İlk uygulama · AVUL 0.001

**Geliştirme aşamasında** · 30 Aralık 2026

| Geliştirici | YZ adı | Geliştirilen model | Mimari |
|---|---|---|---|
| AkbasCore AI | [Dibekgoz](https://github.com/ceceli33/Dibekgoz) | [AVUL 0.001](https://github.com/ceceli33/Dibekgoz/tree/main/avul/0.001) | Ba-larca (Bağlarca) 0.001 |

**Bir kareyi farklı çizsem, ardından hangi şeklin geldiğini hatırlar mısın?** Bağlarca, bir gözlemi 28 baytlık bir sayılar dizisiyle anlatır. AVUL bu dizilerden öğrendiği benzerlikleri kullanarak ipucu ile karşılığı bir araya getirir.

**[Adım adım görsel anlatım](surumler/0.001/)** · [Döndürülebilen 3B dosya](surumler/0.001/Baglarca_3B.html) · [Yöntem ve akademik sonuçlar](surumler/0.001/AKADEMIK.md) · [Deneyi Colab'da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.001/AVUL_0001.ipynb)

![512 kartın üç boyutlu izdüşümü. 311 numaralı kareden 82 numaralı üçgene giden seçilmiş eşleşme.](surumler/0.001/kume.png)

Her nokta bir kart. Konumlar, 01B REV10 sınavındaki ilk öğrencinin ürettiği 32 sayının üç boyuta indirilmesiyle hesaplandı. Ok, ilk bölümde seçilen gerçek bir eşleşmeyi gösteriyor. Yeşil zeminli kareden sonra kırmızı zeminli üçgen geldi. [Aynı soru dört bölüm sonra nasıl yanıtlandı?](surumler/0.001/README.md)

Çizgiler gözlemleri temsil ediyor. Dört bölümde aynı 7.776 baytlık ortak bellek güncellendi. Gözlem başına **28 bayt**, modelin bütün ağırlıklarını kapsamaz. [Açık kod ve iki sınavın kayıtları Dibekgoz'da](https://github.com/ceceli33/Dibekgoz/tree/main/avul/0.001). [Sıradaki tek hedef](https://github.com/ceceli33/Dibekgoz/blob/main/avul/HEDEF.md) gerçek değişimi geçici algı hatasından ayırmak.

---

## Önceki Bağlarca deneyleri

Eski deneylerin numaraları ve kayıtları aşağıda korunuyor. Yeni mimari sürümünün başlangıcı [Bağlarca 0.001](surumler/0.001/).

<!-- ARSIV -->

**Derin Kod Araştırma Hattı** · Görüntü, ses, Türkçe ve küçük bellekler üzerine tekrarlanabilir CPU deneyleri

Bir rakamı tanımak ile aynı rakamın daha önce gördüğümüz yazısını bulmak arasında nasıl bir fark var? Bağlarca, telefon veya sıradan bir bilgisayar için küçük belleklerde hangi bilgilerin korunması gerektiğini araştırıyor.

[Deney kitabı](KITAP.md) · [Deney dizini](kayitlar/) · [Kayıtları tabloda ara](kayitlar/katalog.csv) · [Sürümler](https://github.com/ceceli33/Ba-larca/releases) · [Dosyalama düzeni](ARSIV.md) · [Lisans](LICENSE.md)

**12 kayıt** · [Son kayıt · BAG-0012](kayitlar/0001-0100/BAG-0012/) · [ZIP ve SHA-256](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0012-r01)

**AVUL ile ortak çalışma** · [T101–T170 kitap bölümü](KITAP.md#avul) · [T170 sınaması ve tekrar komutları](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T161-T170/SONUC.md)

## BAG-0012 · Vektörden karara

[Deney defteri](kayitlar/0001-0100/BAG-0012/) · [Sürüm notları](kayitlar/0001-0100/BAG-0012/SURUM.md) · [Ölçümler](kayitlar/0001-0100/BAG-0012/DENEY.md) · [AVUL M28-C](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/tree/2c02046912dc1947e7afa694f1b3e39fd7e18510/deneyler/M28_C/)

Ağ girişinde sekiz olayın sırası ters çevrildiğinde aynı kararlar çıktı. Eski sonuçların hareketlerle eşleşmesi ters çevrildiğinde 512 dünyanın her birinde altı hareketin kararı değişti.

## BAG-0011 · Yanlış anıyı yeni deneyimle düzeltmek

[Deney defteri](kayitlar/0001-0100/BAG-0011/) · [Sürüm notları](kayitlar/0001-0100/BAG-0011/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0011-r01)

![Seçici doğrulama 26, herkese 16 eylem uygulamak 10 hata bıraktı. Ortak sapmada 849 hata kaldı.](gorseller/bag-0011.svg)

Ana grupta 55 yanlış eylem beklentisi ve üç hatalı içerik düzeldi. Sistem bu sırada altı sağlam kaydı bozdu. Ayrı 12 grupta sekiz eylemden sonra yalnız şüpheli durumlarda 16’ya tamamlamak 824 hatanın 800’ünü düzeltti ve 10.437 sağlam kaydın ikisini bozdu. 11.261 kayıtta 26 hata kaldı. Hiçbir anı silinmedi.

İki ölçüm aynı yönde sistematik hata taşıdığında toplam hata 824’ten 849’a yükseldi. Bu deney aynı olaya yeniden erişilebilen yapay bir ortamda yapıldı.

[Yöntem](kayitlar/0001-0100/BAG-0011/hata.md) · [Sayımlar](kayitlar/0001-0100/BAG-0011/out/ek.json) · [On oturumun planı](kayitlar/0001-0100/BAG-0011/PLAN.md)

## BAG-0010 · Güven ve anıların doğrulanması

[Deney defteri](kayitlar/0001-0100/BAG-0010/) · [Sürüm notları](kayitlar/0001-0100/BAG-0010/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0010-r01)

Bellek benzetiminde farklı bir yoldan gelen gecikmeli sonuç, 1.024 yanıltıcı olayda yanlış kalıcı yazmayı 877’den 41’e indirdi. Yararlı olaylardaki doğru yazma da 874’ten 863’e düştü. Ayrı ses deneyinde hız ve perde değişirken iki grubun doğru eski kabulleri 84 ve 79’dan 167 ve 140’a çıktı.

Ortak hata gecikmeli kaynağa da ulaştığında 866 yanlış kayıt yazıldı. Olağan ses hızında önceki yöntemin üstün olduğu koşullar sürdü.

## BAG-0009 · Seçici ikinci dinleme ve hız değişimi

[Deney defteri](kayitlar/0001-0100/BAG-0009/) · [Sürüm notları](kayitlar/0001-0100/BAG-0009/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0009-r01)

160 yeni ses kaydından üretilen 480 sorgunun 60’ında ikinci ölçüm istendi. Doğru karar sayısı 443’ten 449’a çıktı. Öğrenilen bant sınırları beyaz gürültüde beş eski kaydı daha tanırken tüm parazitler birlikte sayıldığında üç net doğru kaybetti.

Hız değişimi, perde ve ortak ölçüm hatası hâlâ sorunlu. Ek ölçüm aynı sesin başka bir parazitle tekrar gözlenebildiğini varsayıyor.

## BAG-0008 · Değişen ses düzeyinde doğru anıyı bulmak

[Deney defteri](kayitlar/0001-0100/BAG-0008/) · [Sürüm notları](kayitlar/0001-0100/BAG-0008/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0008-r01)

Alt frekansları daha dar aralıklara ayıran 16 bantlı iz, ayrılan gruptaki 240 eski sorgunun 203’ünü doğru kabul etti. 240 yeni sorgudan üçü eski sanıldı. Toplam 440/480 doğru karar elde edildi. Galeri ile yeni söyleyişler yer değiştirince 445/480 doğru çıktı.

Dalgayı %1 uzatıp perdesini de değiştirince doğru eski kabulü 1/240’a indi. Ek arama bunu 179’a çıkardı, ancak 18 yeni sorguyu eski sandı.

## BAG-0007 · Ağ ne zaman yeniden dinledi?

[Deney defteri](kayitlar/0001-0100/BAG-0007/) · [Sürüm notları](kayitlar/0001-0100/BAG-0007/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0007-r01)

Ek deneyde ağ bir sesi kabul etme, reddetme veya yeniden dinleme seçeneklerine puan verdi. 120 ek ölçümle 480 sorguda doğru karar sayısı 471’den 473’e çıktı. 240 eski sorgunun 236’sı tanındı. 240 yeni sorgunun üçü eski sanıldı.

Ses düzeyi 2 dB yükseldiğinde doğru eski kabulü 236’dan 51’e düştü. Bu nedenle sonuç girdi düzeyine duyarlı.

## BAG-0006 · Gürültüyü gerçek değişimden ayırma

[Deney defteri](kayitlar/0001-0100/BAG-0006/) · [Sürüm notları](kayitlar/0001-0100/BAG-0006/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0006-r01)

Uç frekanslarda parazit varken 180–3.000 Hz aralığını korumak, 80 eski ses içinde doğru ilk aday sayısını 58’den 80’e çıkardı. Ağ bu doğru adayların yalnızca 47’sine yeterince güvendi. İkinci konuşmacı grubunda ilk aday 42’den 80’e, doğru kabul 0’dan 71’e çıktı.

Beyaz gürültüde ve rakip konuşmada aynı filtre yetersiz kaldı. Sınırların dışında kalan yararlı ses ayrıntıları da kaybolabiliyor.

## BAG-0005 · Hata, eksik duyular ve seçici bellek

[Deney defteri](kayitlar/0001-0100/BAG-0005/) · [Sürüm notları](kayitlar/0001-0100/BAG-0005/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0005-r01)

Aynı 160 uyarı hakkıyla önceki güven puanı 232 hatanın 103’ünü, öğrenilen hata tahmini 149’unu yakaladı. Ayrı bir sınamada yalnız sesle 640 kararın 505’i doğruydu. 160 ek görüntüyü beklenen kazanca göre seçince 554, sonradan denenen belirsizlik kuralıyla 568 doğru karar elde edildi.

Bir duyudan üretilen tahmini bağımsız bir gözlem gibi yazmak gerçek düzeltmeyi geciktirdi. Dört deneyin her biri ayrı bir mekanizmayı sınadı.

## BAG-0004 · 16 baytta aynı kavramın farklı anılarını ayırmak

[Deney defteri](kayitlar/0001-0100/BAG-0004/) · [Sürüm notları](kayitlar/0001-0100/BAG-0004/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0004-r01)

**16 baytlık olay kaydı** iki bayt başlık, yedi bayt görsel iz ve yedi bayt ses izinden oluşuyor. İkinci grupta 80 farklı olay dörder kez sorgulandı. Sistem 306/320 doğru adres buldu. Adres ve kayıtlı kavram birlikte 291/320 kez doğruydu. Gürültü artınca bu sayı 76’ya indi. İlk gruba geri dönüldüğünde yeni olayların 53/320’si eski sanıldı. Telefon performansı ölçülmedi.

[QHM incelemesi](kayitlar/0001-0100/BAG-0004/qhm/RAPOR.md) · [AVUL incelemesi](kayitlar/0001-0100/BAG-0004/avul/RAPOR.md) · [İnsan sinirbilimi ve yanlış eşleme](kayitlar/0001-0100/BAG-0004/sinir/RAPOR.md) · [Kayıt biçimi ve tam karşılaştırma](kayitlar/0001-0100/BAG-0004/ortak/RAPOR.md)

## BAG-0003 · Ortak kavram, tekil olay ve gerektiğinde hatırlama

[Deney defteri](kayitlar/0001-0100/BAG-0003/) · [Sürüm notları](kayitlar/0001-0100/BAG-0003/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0003-r01)

Her sahnede üç yazı, üç ses ve üç sözcük vardı. Hangi sözcüğün hangi örneğe ait olduğu tek tek söylenmedi. Aynı el yazısını 500 adaydan bulmada dört baytlık ağ izi 373/4.000, aynı boyuttaki görsel ayrıntı izi 3.062/4.000 doğru verdi. Farklı anıları ayırmak için kavramın yanına ayrıntı eklemeyi öneriyoruz.

## BAG-0002 · Görüntü, konuşma ve yazı için ortak temsil

[Deney defteri](kayitlar/0001-0100/BAG-0002/) · [Sürüm notları](kayitlar/0001-0100/BAG-0002/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0002-r01)

İki ağ el yazısı ve İngilizce rakam seslerini on Türkçe sözcükle eşliyor. 16 baytlık ipucuyla 547 el yazısının 506’sı doğru tanındı. Eğitim dışındaki iki kişide ağ 63/100, basit sınıf ortalaması 74/100 doğru verdi. Altı görüntü biçimi, Türkçe olumsuzluk, bağlam ve görsel dikkat ayrıca sınandı.

## BAG-0001 · Görüntü ve ses için 32 baytlık olay belleği

[İlk kayıt ve deney defteri](kayitlar/0001-0100/BAG-0001/) · [Sürüm notları](kayitlar/0001-0100/BAG-0001/SURUM.md) · [R01 paketleri](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0001-r01)

Yarım saniye boyunca bir görüntü ile kısa bir ses örneği topladık. Görüntüden 24 parlaklık ve renk ölçüsü, sesten 32 enerji ölçüsü çıkardık. Her ölçüyü 0 ile 15 arasında bir tam sayıyla sakladık. Ölçülen 125 olayın tamamı başlık ve boş yuvayla birlikte **4.096 bayt** tuttu.

| Bir ipucu verildiğinde | Olağan tekrarda doğru | Zor tekrarda doğru | Yeni olayı eski sanma |
|---|---:|---:|---:|
| Görüntüden ses özetini bulma | %97,0 | %44,2 | %2,2 |
| Sesten görüntü özetini bulma | %100,0 | %85,6 | %2,6 |

Son ölçümde sekiz belleğin her birine 125 olay kaydedildi. Her duyu için 1.000 eski, 1.000 bağımsız yeni sorgu denendi. [Sayımlar](kayitlar/0001-0100/BAG-0001/sonuc/oran_1200.json) ve [yazma izni deneyi](kayitlar/0001-0100/BAG-0001/sonuc/koruma.json) ayrı yayımlandı.

**Araştırma kararı.** 50 MB sentetik girişten kısa bir arama belleği oluşturuldu. Özgün ses veya fotoğraf bu kayıttan geri üretilemiyor. Görüntü yer değiştirdiğinde başarı düştü. Yapay sesler üretilirken ve ölçülürken aynı frekans aralıkları kullanıldı. Telefon performansı ve gerçek ortamda tanıma henüz ölçülmedi. Sürekli yazımda sabit dosyada son 63 saniye kalır.

## Son kaydı çalıştırma

Depo kökünden Linux ve Python 3.12 ile çalıştırın. Sürüm ZIP’inde doğrudan `BAG-0012` klasörüne geçin. NumPy kurulduktan sonra denetimler çevrimdışı çalışır. Şekil komutu yeni bir `sekiller` dizini oluşturur.

```sh
cd kayitlar/0001-0100/BAG-0012
sha256sum -c SHA256SUMS
python3 -B sekiller.py
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

İlk kayıt için `python3 -B tekrarla.py --parallel` kullanılabilir. FSDD’den türetilen ölçümler CC BY-SA 4.0, UCI el yazısı verisi CC BY 4.0 kapsamındadır. Her kayıtta bu veriler kullanıldığında kaynak ve dönüşüm bilgileri yer alır.

## Diğer çalışmalarla ilişkisi

Bağlarca bağımsız numaralandırılır. BAG-0001 ile BAG-0011 arasında her kayıtta on araştırma oturumu var. BAG-0012, iki uygulamayı üç ayrı çalıştırmada inceleyen bir yöntem kaydıdır. İlk kayıtta [AVUL](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-) T100 ile bağlantı [iki duyusal üreteç ve önceki pilotun karşılaştırma kodlarıyla](kayitlar/0001-0100/BAG-0001/KAYNAKLAR.md) sınırlıdır. BAG-0004, QHM ve AVUL’un kodlarını da inceler. Tekrar için başka depo, hesap veya hazır model gerekmez.

Bağlarca, AVUL, [Dibekgöz](https://github.com/ceceli33/Dibekgoz) ve [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) ile aynı AkbasCore Araştırma Yazılımı Lisansı koşullarını kullanır. Araştırma ve bağımsız tekrar serbesttir. Lisansın tanımladığı konsolide yıllık brüt geliri 50.000.000 ABD dolarına ulaşan veya bu eşiği aşan kuruluşların ticari kullanım için ayrı lisans alması gerekir. [Tam metin](LICENSE.md)

**Araştırma devam ediyor.**
