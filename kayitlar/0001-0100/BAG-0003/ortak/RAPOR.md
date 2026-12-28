# T01, T02 ve T10 · Bir sözcüğü bulmak, bir olayı bulmak

**Ana karar.** Bu düzenekte her kavramın etrafına birden fazla duyuyu toplamak mümkün. Küçük bir kodu hem kavram bulmaya hem olayları ayırmaya zorladığımızda iki işin gereksinimleri çatıştı. Bir sonraki kıyasta ortak kavram, kaynağa özgü ayrıntı ve kararın dayandığı kanıt ayrı ölçülmeli.

## İki sinir ağına ne öğrettik?

Önceki seride hedef vektörler verilmişti. Bu kez on Türkçe rakam adının 32 bileşenli vektörlerini rastgele başlattık. Bir ağ 64 piksellik el yazısını, diğeri İngilizce tek rakam sesinden çıkarılmış 130 ölçüyü okuyor. Her birinde 64 tanh birimi, ardından 32 çıkış bulunuyor. Eğitim ortalamasıyla ölçeklenmiş girdilerden çıkan birim vektör ile sözcük vektörü arasındaki kosinüs benzerliğini 7 ile çarpıp olasılığa dönüştürdük. İki ağla sözcük tablosu aynı anda 16 geçiş boyunca Adam ile güncellendi.

Örneğin bir sahnede üç yazı, üç ses ve “iki, beş, yedi” sözcükleri var. Her duyu içinde sıra karışık. Her örnek için üç sözcüğün her birine 1/3 hedef ağırlığı atanıyor. Simülatör bu kümeleri gerçek sınıf bilgisiyle kuruyor. Ağın eğitimine örnek başına doğru sözcük verilmiyor. Sözcük dağarcığı hazır. Bu nedenle deney zayıf gözetimli öğrenmedir. Ortak sözcük listesini seçmek doğrudan ses ve görüntü arasında serbest çeviri anlamına gelmez.

400 sahnede 1.200 farklı yazı ve 120 farklı ses kullanıldı. Her ses on sahnede yer aldı. Testte 547 farklı yazı, eğitimde duyulan dört kişiden 120 ve eğitimde duyulmayan iki kişiden 60 yeni ses var. Rakamlar 0–9. Rastgele zorunlu seçimde beklenen oran %10. Eşit en iyi puanlara doğru sayılmayan bir ret verildi. Görüntü ve ses ölçümlerinde eğitim ve sorgu kümeleri arasında birebir kopya bulunmadı.

## T01 · Bir duyusal ipucu için kaç bayt?

Ana başlangıç 3101. Aşağıda üçlü kümelerle eğitilen aynı ağın çıktısı paketlenip açıldıktan sonra on sözcükten doğru olanı seçme sayısı var.

| 32 bileşen için alan | El yazısı /547 | Tanıdık /120 | Eğitim dışı /60 |
|---|---:|---:|---:|
| 4 bayt, birer bit | 178 | 46 | 17 |
| 8 bayt, ikişer bit | 267 | 65 | 20 |
| 16 bayt, dörder bit | 381 | 102 | 22 |
| 128 bayt, float32 | 382 | 103 | 23 |

Üç kümenin her birinde 16 bayttan 128 bayta geçiş yalnız bir doğru kazandırdı. 3101–3105 başlangıçlarının 16 bayt aralıkları sırasıyla 381–432, 100–107 ve 17–30. Eğitim grupları da değişir. Aynı sınamalar tekrarlandığı için beş işlem sorgu sayısını beşe katlamaz. 16 bayt bu ağ için makul bir deneme noktası. Evrensel bir alt sınır belirlenmedi.

[Tekrar sırasında](../tekrarla.py) geçici olarak üretilen model iki ağ, eğitim ölçekleri, on sözcük ve sözlük vektörleriyle 69.715 bayttır. Başlığı ve sayısal dizileri [deney.py](deney.py) içindeki reload okur. Bu modelin dosya boyutuna özellik çıkarma kodu, işlem sırasında ayrılan tamponlar, olayın adresi, kaynak, zaman, güven ve arama dizini dahil değildir.

## T02 · Hangi bilgiye dayanıyor?

| Yöntem | El yazısı | Tanıdık | Eğitim dışı |
|---|---:|---:|---:|
| Tekil etiketli ağ, 16 bayt | 503 | 116 | 44 |
| Üçlü kümeli ağ, 16 bayt | 381 | 102 | 22 |
| Sözcük kümeleri karıştırılmış ağ, 16 bayt | 46 | 14 | 6 |
| Üçlü kümelerden sınıf ortalaması, tam puanlar | 457 | 107 | 45 |
| Sonradan eklenen bire bir atama, tam puanlar | 468 | 109 | 46 |
| Aynı atama, 4 baytlık göreli puanlar | 445 | 102 | 42 |

Son üç satır ayrı yöntemlerdir. Aynı eğitim kümeleri kullanılsa da kodlama maliyetleri farklı. Atama her sahnede her sözcüğü yalnız bir kez kullanır. Altı olası sıralamayı sekiz kez yeniden karşılaştırır. Sırası gelen sahnenin katkısı merkezlerden düşülür. Başka sahnelerdeki aynı ses kalır. Atama eğitimde yazıların 1.192/1.200'ünü ve ses sunumlarının 1.188/1.200'ünü doğru eşledi. Sorgu başarısı için yalnız ayrı sütunlardaki sınamalar geçerlidir.

Dört baytlık atama kodu 10 sınıfın her birine 3 bit göreli puan ve toplam 2 bit dolgu ayırır. Sorgu içindeki en düşük ve en yüksek puandan ölçeklenir. Mutlak güven bilgisi kaybolur. Sözlük sırasına bağımlıdır. T01'deki 32 işaretle aynı içeriği taşımaz. [Sayımlar](sonuc.json) · [Ek hesap](../denetim.py)

## T10 · Öğretici ipuçları ve yeni kayıtlar

Aynı eğitim sesinin bulunduğu sahnelerin sözcük kümelerini kesiştirdik. Başlangıç 3101'de tek olasılığa inen ses sayısı bir sunumdan sonra 0, iki sunumda 65, üçte 105, beşte 119, onda 120 oldu. Her yazı yalnız bir sahnede yer aldı. Aynı sesin on kez görülmesi dolaylı yoldan güçlü bir öğretmen sağladı. Bu hesap ağın kesişim işlemi yaptığını göstermez. Her sesin yalnız ilk kümesini kullanan ortalama 60'lık sınamada 45 yerine 40 doğru yaptı.

İlk sonuçlardan sonra ek denetim planı yazıldı. İki eğitim dışı kişinin 11–14 numaralı kayıtları ayrı tutuldu. Aşağıdaki 80 örnekte hedef 64 doğruydu.

| Yöntem | Doğru /80 |
|---|---:|
| T04 konuşmacı bazında seçilen aday | 61 |
| Tekil etiketli sınıf ortalaması | 59 |
| Üçlü sahnelerden bire bir atama | 59 |
| Atama puanları 4 bayta inince | 53 |
| Üçlü sahne ortalaması | 56 |
| İlk sahneye sabitlenen ortalama | 52 |
| Üçlü kümeli ağ, 16 bayt | 33 |
| Sahne sözcükleri karışmış atama | 9 |

Bire bir atama ile tekil etiketli sınıf ortalaması 80 örneğin tümünde aynı seçimi yaptı. Yanlış 21 seçimin de tamamı ortaktı. İki sonucu bağımsız destek gibi sayamayız. Dört baytlık atama sürümünde 15 ret ve 12 yanlış var. İlk 60'taki T04 sonucunu son 80 ile değiştirmedik. Her iki küme de aynı iki kişiden geliyor. [Tüm sonuçlar](../denetim.json)

### Karar hatası

“Nereye gideceğim?” ve “Oraya gideceğim demedim.” gibi 12 seçilmiş karşı örneğin tamamında ilk sistem olumlu hareket bayrağı üretti. Yalnız eğitimdeki sözcüklere, iki cümle biçimine ve soru işareti kontrolüne dayanan ek kural bu 12 yanlış izni sıfırladı. Sekiz geçerli olumlu ifadenin dördünü de reddetti ve ters sıradaki 84 cümlenin hiçbirini geçirmedi. Bu açıkları gördükten sonra kurulan kontrolün gerçek metinlerde güvenilirlik iddiası yok. Hareket bayrağı yalnız simülasyon içinde hesaplandı. [Örnekler](../ifade.json)

### Kavram ve tekil yazı

Her rakamın ilk 50 sınama örneğiyle 500 adaylık sabit bir arşiv kurduk. Sorguda aynı piksel dizisine bağımsız normal gürültü ekleyip 0–16 aralığına kırptık. En küçük bit farkında eşitlik varsa cevap yok. Sekiz ayrı rastgele izdüşüm ve gürültü başlangıcıyla toplam 4.000 sorgu var. Her sorgunun karşılığı arşivde. Bunlar 4.000 farklı yazar veya yeni el yazısı değildir.

| Kayıt | Hafif gürültü, σ=1, doğru / yanlış / ret | Güçlü gürültü, σ=3, doğru / yanlış / ret |
|---|---|---|
| En iyi sözcüğün sıra numarası, 4 bit | 0 / 0 / 4.000 | 0 / 0 / 4.000 |
| Ağın 32 çıkışının işareti, 4 bayt | 373 / 1.893 / 1.734 | 91 / 2.100 / 1.809 |
| Sözcük için 4 bit ve 28 görsel işaret, 4 bayt | 2.577 / 501 / 922 | 926 / 1.486 / 1.588 |
| Ortalaması çıkarılmış piksellerin 32 rastgele izdüşüm işareti, 4 bayt | 3.062 / 328 / 610 | 1.257 / 1.303 / 1.440 |

Sözcük için modelin tahmini kullanıldı. Gerçek etiketler arşivi dengelemek dışında arama kararına girmedi. Küçük görsel farkları koruyan kod bu tekil eşleme işinde daha başarılı. Karma kodun yalnız ayrıntıya göre bedeli hafif gürültüde 485 doğru. Paylaşılan izdüşüm matrisi, model ve arşiv adresleri bu dört bayta dahil değil. [Deney](../olay.py) · [Sayımlar](../olay.json)

### Sonraki deney önerisi

Aynı toplam alan içinde 4, 8, 16 ve 32 bayta hem kavram hem ayrıntı hem kaynak işareti yerleştirin. Aynı sorguda kavramı bulma, doğru anıyı seçme ve yakın ama yeni bir örneğe hayır deme ölçülerini birlikte sonuçlandırın. Bir kişinin tüm seslerini geliştirme aşamasının dışında tutun. Tek bir eğitim sesini ayrı sahnelerde tekrar etmeden sınayın. Süre ve tepe bellek ölçümünü hedef telefonda ön uç dahil yapın.

## İlgili çalışma

- [Look, Listen and Learn](https://openaccess.thecvf.com/content_ICCV_2017/papers/Arandjelovic_Look_Listen_and_ICCV_2017_paper.pdf) ses ve görüntü birlikteliğinin öğrenme sinyali olarak kullanımına örnektir. Burada yapay sahneler ve hazır bir sözcük listesi verdik.
- [CMCL 2021 çalışması](https://aclanthology.org/2021.cmcl-1.24/) farklı karşılaşmalardaki olası anlamların sınanmasına ilişkin araştırma bağlamını verir.
- [Plate, Holographic Reduced Representations](https://pubmed.ncbi.nlm.nih.gov/18263348/) bağların ortak alanda saklanması için bir başka yöntem sunar. T09'da ikili işaretler ve çoğunluk oyu ölçüldü. Faz tabanlı bir yöntem ölçülmedi.
