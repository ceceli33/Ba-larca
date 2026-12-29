# T01, T08–T10 · Bir anıdan yeni bir karara

Bir yazıyı ve sesi aynı anda gördük. Başka bir kayıtta aynı sesi bir yere bağladık. Sonra yalnız yazıya bakarak o yeri seçtik. Bu çalışmada hipokampüs benzeri belleğe verdiğimiz en açık işlem görevi buydu. Diğer iki görev, anı adayının doğruluğunu kestirmek ve eksik duyunun ne zaman dışarıdan isteneceğini seçmekti.

[Ön plan](../PLAN.md) · [Kod](deney.py) · [Ana sayımlar](sonuc.json) · [Keşif denetimleri](denetim.json) · [Ayrı okuma](secim.py) · [Veri ayrımı](../veri/VERI.md)

## T01 · Eski kaydı yeniden kurma

BAG-0004'ün 64 tanh birimli iki sınıflandırıcısını ve 56 eksenli izdüşümlerini yeniden oluşturduk. Sınıflandırıcı kavramı öğreniyor. Tekil olayın işaretleri girdinin eğitim kümesinden hesaplanmış, kısmen beyazlatılmış ve döndürülmüş izdüşümünden geliyor. Uçtan uca eğitilmiş tek bir ağ yok. Model 100.443 bayt, 80 olayın toplamı 1.280 bayt. Eski model ve galeri SHA-256 özetlerinin ikisi de birebir aynı. Son grupta ağ aynı, galeri yeni.

Her olayda birinci baytın alt dört biti iki olasılık dağılımının ortalamasından kavramı, iki bit hangi duyuların olduğunu, birer bit sınıf uyumunu ve 0,65 güven koşulunu taşır. İkinci baytta iki sınıf tahmini vardır. Kalan 14 bayt, 56 görüntü ve 56 ses işaretidir. Gerçek etiket yazılmaz. Bir sorgunun sürekli izdüşümü ile bu işaretlerin kosinüs benzerlikleri iki ayrı 80 sütunlu puan dizisi verir.

- Önceki son grupta eski yöntem olağan gürültüde 306 doğru adres, 14 ret, 291 doğru adres ve kavram verdi. Sırayla tamamen yeni, eşleri değişmiş, sesi yeni, yazısı yeni olaylardan 12, 1, 36, 32 tanesini kabul etti. Zorda adres ve kavramı birlikte 76 kere buldu. Bu grup şimdi yalnız eşik seçmekte kullanıldı.
- Asıl son grupta 160 yeni ses ve merkez deneyinin önceki bölümlerinden ayrı 160 yazı var. Aynı rakam içinde yapay eşleşme kuruldu. Seksen çift temizken kaydedildi, seksen çift kaydedilmedi. 320 sorgu aynı 80 örneğin dört gürültü tekrarını temsil eder. Tüm sorguların bağımsız olduğunu varsaymıyoruz.

## T08 · Gerçek sonuç gelmeden adayı denetleme

İlk aday iki benzerliğin toplamı en büyük olan adres. Öğrenilecek hedef, bu adayın gerçekten doğru anı olup olmadığı. Önceki iki grupta olağan ve zor koşullarda toplam 4.000 sorguya ait geçmiş geri bildirim var. Üç sinir ağı için aynı 8 tanh birimi, lojistik çıkış, 45 geçiş, Adam ve 0,006 öğrenme oranı kullanıldı. Girişler yalnız geçmiş gruplara göre standartlaştırıldı.

1. Kavram ağının sekiz ölçüsü iki sınıflandırıcının ayrı ayrı en yüksek olasılığı, ilk iki olasılığın farkı ve entropisi ile iki çıkışın iç çarpımı ve en olası sınıfların eşitliğidir.
2. Yerel puanlar her duyunun en yüksek adres benzerliğini ve en yakın rakiple farkını ekler. Toplam 12 girdi vardır.
3. Birlikte işleyen ağ 19 girdi alır. İki birincinin eşitliği, her duyunun diğerinin birincisine desteği, toplamda birincinin puanı ve ikinciyle farkı, bu ortak adaya iki duyunun ayrı desteği eklenir. Dışarıda aynı ölçüler ters sıralı galeriden de hesaplandı. Her sütun aynı çıktı. Bu bir uygulama eşdeğerliği kontrolüdür. Bir beynin içinde devrelerin yerini sınamıyor.

Doğru cevap, dosya sırası ve konuşmacı bilgisi modele verilmedi. Her yaklaşımda önceki grubun olağan koşulunda dört yanlış eş türünün her birinde en fazla 16 kabul verecek en gevşek sıralama sınırını kullandık. Her olumsuz gruptaki 17. yüksek puanın en büyüğünü aşmak gerekiyor. Eşik zorda da sabit. Eski yöntemin tek koşulu iki adresin eşitliği. Brier, tüm 1.600 örnek üzerinde adayın doğruluğuna verilen olasılığın ortalama kare hatası. Küçük değer iyi. Dört olumsuz gruba karşı bir olumlu grup kullanıldığı için toplam doğru ve Brier günlük kullanım sıklıklarını yansıtmayabilir.

### Olağan koşul

Eski ve dört olumsuz sütunun her birinde 320 deneme var. Olumsuzlarda küçük sayı iyi. Değişen eş, kaydedilmiş iki farklı olayın aynı rakamdan parçalarıdır. Tek duyunun yeni olduğu çiftte de doğru rakam değişmez. Birlikte sütunu adres ile kayıttaki kavramın ikisinin doğru sayısıdır.

| Yöntem | Eski doğru | Birlikte | İkisi yeni | Eş değişti | Ses yeni | Yazı yeni | Toplam doğru / 1.600 | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BAG-0004 | 312 | 300 | 20 | 3 | 37 | 30 | 1.502 | — |
| Kavram | 11 | 11 | 19 | 9 | 18 | 14 | 1.231 | 0,16051 |
| Yerel puanlar | 21 | 17 | 0 | 25 | 1 | 0 | 1.275 | 0,12993 |
| Birlikte işlem | 275 | 263 | 0 | 3 | 21 | 9 | 1.522 | 0,03519 |
| Aynı 19 girişle lojistik | 203 | 198 | 2 | 1 | 21 | 8 | 1.451 | 0,04881 |
| Geçmiş cevaplar karışık | 22 | 21 | 5 | 4 | 10 | 12 | 1.271 | 0,15580 |

**Önceden seçilen hedef kaçtı.** En az 288 doğru eski adres ve her olumsuz grupta en çok 16 yanlış kabul istedik. Ana ağ zaten eşik grubunda 282 eski adresi bulmuştu. Son grupta 275 buldu, yeni seslerin 21'ini kabul etti. Toplam yanlış kabuller 90'dan 33'e düştü, ancak 37 ek doğru anı reddedildi. Denetimden önce toplam benzerliğin adayı 320 eski örneğin tamamında doğruydu. Dolayısıyla ana ağın reddettiği 45 eski adayın tamamı doğruydu.

### Zor koşul

| Yöntem | Eski doğru | Birlikte | İkisi yeni | Eş değişti | Ses yeni | Yazı yeni | Toplam doğru | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BAG-0004 | 104 | 97 | 16 | 2 | 23 | 24 | 1.319 | — |
| Kavram | 13 | 12 | 6 | 12 | 9 | 10 | 1.256 | 0,15644 |
| Yerel puanlar | 0 | 0 | 0 | 0 | 0 | 0 | 1.280 | 0,15208 |
| Birlikte işlem | 22 | 18 | 0 | 0 | 3 | 1 | 1.298 | 0,11923 |
| Lojistik | 43 | 38 | 2 | 0 | 7 | 1 | 1.313 | 0,11787 |
| Geçmiş cevaplar karışık | 11 | 11 | 3 | 3 | 3 | 1 | 1.281 | 0,15606 |

Aday 310 kez doğruydu. Denetim bunların 288'ini reddetti. 10 yanlış adayı da reddetti. Her şeyi reddetmek bile 1.280 doğru getiriyor. Doğru eski anı sayısı ayrı izlenmeli.

**Sonradan eklenen kontroller.** [denetim.py](denetim.py) ilk sayımlardan sonra yazıldı. İki adres uyuşsun ve iki benzerliğin küçüğü eşiği geçsin kuralı olağan koşulda 309 doğru eski, 38 yanlış kabul, toplam 1.551 doğru verdi. Yeni seslerde 25 hatayla o da sınırı aştı. En küçük fark kuralı 234 doğru eski ve 24 yanlış kabul verdi. 51800–51804 başlangıçlarında birlikte işlem 272–280 doğru eski, sesi yeni olanlarda 21–26 yanlış kabul verdi. Başlangıçların hiçbiri hedefe erişmedi. Son grupta eski ve yeni rollerini tersine çevirdiğimizde de beşinin hiçbiri iki şartı birlikte sağlamadı. Bu ek ölçümler aynı veri üzerindedir.

## T09 · Hipokampüs benzeri bağ kurma

Birinci tablodaki her eski yazının ses izi var. İkinci tablonun her kaydı aynı sesin farklı, 30 dB gürültülü ölçümünden 56 işaret ve 0–7 arası sembolik bir yer içeriyor. İki tablo birbirinden bağımsız karıştırılıyor. Her rakamın sekiz örneği sekiz farklı yere kurayla dağıtıldı. Yerler yapay simge. Görüntüden yere doğrudan eğitim yok. İkinci tablo 640 bayt. İki tablo 1.920 bayt. Sorgu yalnızca görüntü. İkinci tablo sabit kaldığından zor koşulda değişen tek girdi görüntü gürültüsü.

| / 320 | Yalnız doğru rakam | En yakın iki adres | Olasılıkları birleştir | Dışarıda aynı hesap | 128 karıştırma ortalaması |
|---|---:|---:|---:|---:|---:|
| Olağan | 40 | 300 | 299 | 299 | 40,05 |
| Zor | 40 | 288 | 283 | 283 | 40,61 |

İlk yol en benzer yazıdan onun sesine, oradan ikinci tablodaki en benzer sesin yerine gider. İkinci yol görsel benzerliklere ve sesler arası benzerliklere ayrı ayrı 15 katsayılı softmax uygular. Her iki bağı çarparak olası yolların desteklerini sekiz yere toplar. Önce birinci bağı, dış denetimde önce ikinci bağı toplayarak aynı yeri bulduk. Tablo dışında ayrıca bir öğrenme gerekmiyor. İki tablonun tüm kayıtları karşılaştırılıyor. Geçici matrisler kalıcı kayıt hesabında yok.

**Eşit puan denetimi.** 80 sesin dördünde en iyi iki aday eşit. İlk sıradakini alan ana yöntem olağan koşulda 300 verdi. Tabloyu 256 farklı sıraya koyunca 296–308, eşitlikte ret verince 296, eşit adaylar arasında kura beklentisi 302. Bu nedenle 300 ile 299 arasındaki farkı üstünlük saymıyoruz. Kaydedilen grup değişince 304 ve 301 bulundu. Kayıtları bağlamanın katkısı açık. Tek bir işlem bölgesinin zorunluluğu gösterilmedi.

## T10 · Sesten eksik yazı izini çağırma

Yalnız sesle en yakın kayıt seçildiğinde olağan koşulda 312/320 kez doğru satıra ve yazının 56 işaretinin tamamına ulaşıldı. 17.920 işaretin 17.774'ü doğru. Aynı rakamdaki kayıtlar kaydırılınca 10.667 doğru. Zorda sırasıyla 110 tam iz ve 12.481 doğru işaret var. Bu geri çağırma, özgün görüntünün piksellerini oluşturmaz.

Kayıt dışından gelen her sese zorla bir adres verirsek o adresteki görsel iz kendisini 320/320 doğruluyor. Böyle bir hesap **yeni kanıt sağlamıyor**. Bu özel kontrol güven eşiğini kapatır. Gerçek ses kararında, ayrı 8 birimli başlık sesin sınıf güveni, farkı, entropisi ve ilk iki adresin gücüyle doğruluk tahmin eder. Eşik önceki grubun yeni sesleriyle seçildi. Olağan koşulda 221 doğru eski kabulü, 36 yanlış yeni kabulü var.

### Ek görüntüyü ne zaman istemeli?

Her tekrarda 80 eski ve 80 tamamen yeni ses verildi. Yalnız sesi gören seçici 40 ek görüntü isteyebilir. Bu görevde tek bileşeni yeni veya eşleri değişmiş örnek yoktur. Başarı doğru eski adres veya doğru yeni reddidir. İlk ve ikinci kararın doğruluk farkı, geçmişteki beş girdili ses ölçüleriyle tahmin edilmeye çalışıldı. Hedef farkı −1, 0, +1 değerlerinden 0, 0,5, 1 aralığına taşındı. Eğitim kararları geçmiş grupların kendisinden geldiği için aşırı uyum riski var. Son grup bu eğitime girmedi. Denemelerin sırası puan eşitliklerinde rastgele. Karar, 160 sesin birlikte sıralanmasını gerektiriyor.

| Görüntü politikası | Görüntü | Doğru eski | Yeniye yanlış kabul | Doğru / 640 | Zor doğru / 640 |
|---|---:|---:|---:|---:|---:|
| Yalnız ses | 0 | 221 | 36 | 505 | 321 |
| Kura, tam beklenen değer | 160 | — | — | 527,5 | 326,25 |
| En yakın iki ses puanı yakın | 160 | 236 | 36 | 520 | 322 |
| Kazancı öğrenen ağ | 160 | 249 | 15 | 554 | 336 |
| Her sorguda gerçek görüntü | 640 | 275 | 0 | 595 | 342 |

Ağ 49 hatayı düzeltti, doğru kararı bozmadı. Zorda 17 düzeltme ve iki bozulma var. Kura beklentisi yalnız ses başarısının dörtte üçü artı iki duyu başarısının dörtte biri. 256 çekilişin olağan ortalaması 527,20. Beş farklı T08 başlangıcında 546–564 doğru kararla her seferinde kendi kura beklentisini aştı. Yalnız kazanç ağının başlangıcını değiştirerek yapılmış bir sağlamlık deneyi yok.

**Keşif kontrolü.** Aynı ses doğruluk ağının tahmini 0,5'e en yakın olanlara bakan basit seçim 568 doğru, kabul sınırına en yakın olanlara bakan seçim 554 verdi. Zorda 335 ve 338. Eski ve yeni rolleri değişince olağan koşulda sırayla 596 ve 586, öğrenilen kazançla 579 bulundu. Bu sonuçlar aynı veri üzerinde yöntem seçmeye yeterli değildir. Eski BAG-0004 anlaşma kuralına bütün görüntüler verilse olağan iki grupta 312 + 300 = 612 doğru var. Tablodaki 595, seçili yeni karar ağının kendi sonucudur.

Ana deney karşılaştırma için bütün olası sonuçları önceden hesaplar. [Ayrı okuyucu](secim.py) önce seslerden karar verip yalnız seçtiği sorguların görüntüsünü işler. Görüntü, önceki sesle aynı senaryonun dışarıdan sağlanan yapay eşidir. Bir telefonda sensör, enerji, süre, işletim sistemi belleği veya 24 saat dayanıklılığı ölçülmedi.

## İnsan çalışmalarından hangi soruları aldık?

- [Duncan ve arkadaşları](https://pubmed.ncbi.nlm.nih.gov/21484934/) insanlarda yüksek çözünürlüklü fMRI ile CA1 etkinliği ve hatırlanan örnekle karşılaşılan örnek arasındaki farkı inceledi. T08'de iki ipucunun aynı anıya destek verip vermediğini sormak bu karşılaştırmadan esinleniyor.
- [Bakker ve arkadaşları](https://pubmed.ncbi.nlm.nih.gov/18356518/) benzer girdilerin ayrılmasını insan hipokampüsünde CA3 ve dentat girus düzeyinde inceledi. T04'te küçük gerçek değişimi gürültü sanmanın zararını ayrıca saydık.
- [Zeithamova ve arkadaşları](https://pubmed.ncbi.nlm.nih.gov/22794270/) ortak öğeli deneyimlerin bağlanmasında hipokampüs ve ventromedial prefrontal korteks etkinliğini yeni çıkarımla ilişkilendirdi. Bizim T09'da ikinci kaydın sesi ilk sesin gürültülü kopyasıdır. İnsanların daha soyut ilişkileri kurma becerisi sınanmadı.

Bu çalışmalar deney sorularını yönlendirdi. Modelde anatomik alt bölgeler, sinirsel eşzamanlama veya insanın öznel deneyimi ölçülmüyor.
