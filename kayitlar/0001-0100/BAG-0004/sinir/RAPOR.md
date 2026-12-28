# Bağlarca · Tek bir şeyi nasıl görüyor, duyuyor ve hatırlıyoruz?

**DK4-T03 · İnsan verilerinin yorumu** ve **DK4-T09 · Yanlış eşleme deneyi**

Bir iskeleyi gördüğümüzde, adını okuduğumuzda ve orada duyduğumuz sesi hatırladığımızda üç soru birbirinden ayrılır. Hangi unsurlar aynı kavrama işaret ediyor? Şu anda hangi ses hangi nesneye ait? Aynı iskeleden geçen iki farklı günü birbirinden nasıl ayırıyoruz? Bir kavram için ortak bir işaret bulmak, bu üç soruyu birden çözmüyor.

**İnsan verilerinden çıkan en temkinli model**, belirli bilgilerde uzmanlaşan birçok bölge ve bunlar arasında göreve göre değişen bağlantılardır. Bazı hücreler farklı yollardan gelen bilgiyi aynı kavram altında birleştirebilir. Birlikte hatırlama sırasında birçok bölge yeniden etkinleşebilir. Bunun, bütün zihnin tek hücrede toplandığını veya tüm alanlarda tek bir sayısal kod bulunduğunu gösteren bir kanıtı yok.

## T03 · Önceki araştırmadan neleri ayırdık?

Yerel QHM 100 ve 110 raporlarını, 110’daki `bridge.c` kodunu, AVUL T100 raporunu ve `duyu100.py` kodunu açık depo kayıtlarıyla karşılaştırdık. Bunlar önceki sonuçlardır. Aşağıdaki T09 deneyinde bu öğrenciler yeniden eğitilmedi.

- [QHM 100 · Dördüncü beceri](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-61-100/91-100/BECERI100.md). Ek kapasite kontrolünde 256 dünyanın 242’sinde dört doğru ilişki saklandı. 227 dünyada dördü de dönüşlerinin ilk 128 turunda çağrıldı. Saklamak ve doğru anda seçmek ayrı ölçümler. Bu kontrolün dört adresi, ana QHM 100 ağındaki bir etkin ve iki eski beceri düzeninden farklı.
- [QHM 110 · AVUL yardımcısı](https://github.com/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md). Karma görevde yardımcı 3,75 ve 3,70 yüzde puan kazandırdı. Beşli oylamayı çıkaran sürüme göre fark −0,043 ve +0,037 puandı. Yardımcı çalışsa bile katkıyı özellikle oylamaya bağlayamayız. Yanlı gürültüde gereksiz puan değişiklikleri de görüldü. Bu nedenle T09'da kararın bileşenlerini ayrı ayrı devre dışı bırakıyoruz.
- [AVUL T95–T100](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/seriler/T91-T100/SONUC.md). T95, dört gecikme olasılığını deneyerek öğrenci başına tek sabit gecikmeyi 8/8 buldu. T100 raporunda önceki şekil ve ses bilgisi korunurken aynı 1.536 sahnede ilk seçim doğruluğu %84,96’dan %49,09’a düştü. Karar tablosu, ipucu değerleri ve seçici ağırlıkları elle geri verildiğinde %82,55’e çıktı. Bu bulgu, tanımanın ve karar vermenin arasına ayrıca ölçülebilir bir eşleme basamağı koymayı destekler.
- İlk piksel ve ses pilotunda `ani.py` kayda ve sorguya aynı örnekten iki ölçüm üretiyor. DK3-T07’de ise eski kurala dönüldüğünü gösterecek yeni eşli gözlemler kesildiğinde her yönde 0/1.024 doğru görüldü. T09, eşlenmiş örneklerden öğrendikten sonra aynı sahnedeki iki sesin hangisinin hangi görüntüye ait olduğu sorusunu sınar.

## İnsan çalışmalarının gösterdiği ve açık bıraktığı noktalar

### 1. Tek hücreyle kavram arasındaki ilişki

[Quian Quiroga ve arkadaşları, 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC3032396/) insan medial temporal lobunda bir kişinin resimlerine, yazılı adına ve sesli adına seçici yanıt veren 17 birim raporladı. Bu sonuç, aynı kişiye farklı duyulardan erişilebildiğini destekliyor. Aynı elektrottan ayrıştırılan yakın hücreler farklı tercihler gösterebiliyor. Örneklenen bir hücrenin etkinliği bütün kavramın yalnız o hücrede bulunduğunu göstermez. Bu kayıtlar bir kavrama yanıt veren tüm hücreleri saymaya yetmez.

[Ison ve arkadaşları, 2015](https://pubmed.ncbi.nlm.nih.gov/26139375/) kişi ve yer fotoğraflarının yeni eşlerini öğretince, başlangıçta tek fotoğrafa yanıt veren bazı hücrelerin birkaç denemede eşine de seçici yanıt geliştirdiğini buldu. Böyle bir hücre, öğrenilmiş ilişkiye erişimin bir parçası olabilir. Hücrenin tek başına sahnenin her ayrıntısını ürettiği sınanmadı.

### Kavramsal yakınsama için bir sınama

[Pobric, Jefferies ve Lambon Ralph, 2007](https://pubmed.ncbi.nlm.nih.gov/18056637/) ön temporal loba tekrarlanan manyetik uyarım uygulayarak resim adlandırmada ve sözcük anlamını kavramada seçici yavaşlama bildirdi. Bu bulgu, duyular arasında ortak anlam işlemine bir katkıyla uyumlu. Her anının bütün içeriğini tek noktaya yerleştirmez. Ayrıca bir ağın çıktısını tek bir sayı dizisi olarak yazmak, belirli bir hasarın bütün özellikleri birlikte yok edeceğini gerektirmez. Farklı bileşenler ve farklı okuma yolları seçici kayba yol açabilir. T10 bu yüzden tek bir kayıt içinde ayrılabilir işaretler ve ayrı sorgu yolları kullanır.

### 2. İnsan fMRI çalışmalarında dağılım ve olayın tamamlanması

[Horner ve arkadaşları, 2015](https://www.nature.com/articles/ncomms8462) 26 katılımcıyla kişi, yer, nesne veya hayvan ilişkilerini sınadı. Öğeler arasındaki bağların kapalı bir çevrim oluşturduğu olaylarda bir çifti hatırlarken, görev için gerekmeyen üçüncü öğe türüyle ilişkili kortikal etkinlik de geri geldi. Bunun derecesi hipokampüs etkinliğiyle ilişkiliydi. Açık zincirler aynı sonucu vermedi.

Bu, dağınık öğelerin bir olay olarak yeniden etkinleşmesine uygun bir bulgu. fMRI kanın oksijenlenmesine bağlı değişimi ölçer. Buradan her hücrenin hangi milisaniyede ateşlendiği, bağlantının yönü veya hipokampüsün bütün içeriği sakladığı okunamaz. Bir sınıfa özgü örüntünün dönmesiyle özgün görüntünün tüm piksellerinin dönmesi de ayrı iddialardır.

### 3. Zamanlama, doğrudan elektrot kaydı ve eşzamanlılık

[Besle ve arkadaşları, 2008](https://pubmed.ncbi.nlm.nih.gov/19109511/) 10 hastada 932 derin elektrot temasından konuşma uyaranlarına yanıtları inceledi. Dudak hareketlerine ikincil işitsel alanlarda erken yanıt vardı. Ses başlangıcından yaklaşık 30 ms sonra bu alanlarda iki duyunun etkileşimi görüldü. Konuşma sırasında görsel bilgi, işitsel işlemenin erken aşamalarını etkileyebilir. Her temas ayrı bir katılımcı değildir.

[Vaz ve arkadaşları, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6478623/) 14 hastada beyin yüzeyindeki subdural elektrotlardan kayıt aldı. Sözcük çiftlerini başarılı hatırlarken medial temporal alanlar ve temporal ilişkilendirme korteksindeki kısa, hızlı elektriksel dalga olaylarının zaman bakımından birleşmesi arttı. Hatırlanan öğelere ait etkinlik örüntüleri de yeniden belirdi. Bu ECoG ölçümü, komşu hücre topluluklarının elektriksel etkinliğini izler. Ortak bir girdinin eşleşmeye katkısı veya gözlenen eşleşmenin sonuç yerine neden olup olmadığı tek başına bu kayıtla çözülemez.

**Üç zamanı karıştırmamak gerekir.** Dış ses ile ışığın geliş farkı, beyin bölgelerindeki elektriksel dalgaların zaman ilişkisi ve bir olayın hatırlanma sırası farklı ölçümlerdir. [Vroomen ve arkadaşları, 2004](https://pubmed.ncbi.nlm.nih.gov/15561498/) sabit ses–ışık gecikmesine maruz kalınca öznel eşzamanlılık noktasının o yöne kaydığını buldu. [Shams ve arkadaşları, 2002](https://pubmed.ncbi.nlm.nih.gov/12063138/) tek ışık çakmasının birden çok kısa sesle bazen çoklu çakma gibi algılandığını gösterdi. Yaklaşık 100 ms’lik etkileşim penceresi o göreve aittir. [Parise ve arkadaşları, 2012](https://pubmed.ncbi.nlm.nih.gov/22177899/) ayrıca ses ve görüntünün ince zaman yapısındaki benzerliğin kaynakları birleştirmeye katkısını ölçtü. Dışarıdaki iki sinyal aynı anda geldi diye aynı kaynaktan çıktıkları kesin değildir.

### 4. Lezyon ve müdahale hangi işlevin gerekli olduğunu nasıl sınar?

- [Friedman-Hill, Robertson ve Treisman, 1995](https://pubmed.ncbi.nlm.nih.gov/7638604/) iki taraflı parietal–oksipital hasarı olan bir hastada renklerin yanlış şekillere bağlandığını, konum yargılarının da bozulduğunu gösterdi. Tek olgu, tüm duyular için ortak tek bir bağlama merkezi belirlemez.
- [İnsanlarda sahne belleği ve amnezi çalışması](https://pubmed.ncbi.nlm.nih.gov/25068665/) bir eşyanın değişmesiyle aynı eşyanın yer değiştirmesini ayırdı. İlişkisel bellek özellikle etkilendi. Karmaşık sahnelerde öğe belleği de zarar görebiliyordu. Öğeyi ve ilişkisini büsbütün bağımsız iki kutuya ayırmak da güçlü bir varsayımdır.
- [Beauchamp ve arkadaşları, 2010](https://pubmed.ncbi.nlm.nih.gov/20164324/) kişiye göre fMRI ile belirlenen üst temporal oluk bölgesine tek darbeli manyetik uyarım uyguladı. Uyumsuz dudak ve ses birleşiminin algılanması ses başlangıcının yaklaşık 100 ms öncesiyle 100 ms sonrası arasındaki uyarımda azaldı. Kontrol bölgesinde aynı etki görülmedi. Müdahale belirli bir algısal birleşimde o bölgenin işlevsel katkısını sınar.
- [Suthana ve arkadaşları, 2012](https://pubmed.ncbi.nlm.nih.gov/22316444/) yedi katılımcılı çalışmada entorinal bölgeyi uyarırken öğrenilen bazı sanal konumlara sonradan daha verimli ulaşıldığını bildirdi. Doğrudan hipokampüs uyarımı aynı düzenli yararı göstermedi. [Jacobs ve arkadaşları, 2016](https://pubmed.ncbi.nlm.nih.gov/27930911/) farklı bir protokolde her iki bölgedeki 50 Hz uyarımla uzamsal ve sözel bellek başarısında azalma buldu. Bölgeyi daha çok etkinleştirmenin her görevde daha iyi sonuç vereceği çıkarılamaz.

### 5. Birleşik deneyim ve bilinç

[Cogitate işbirliği, 2025](https://pubmed.ncbi.nlm.nih.gov/40307561/) önceden belirlenen rakip öngörüleri toplam 256 katılımcıda fMRI, MEG ve kafa içi EEG ile karşılaştırdı. Görsel içeriğe ait bilgiler birçok bölgede izlenebildi. Bazı ön ve erken görsel alanlar arasında içeriğe bağlı eşzamanlılık bulundu. Beklenen sürekli arka kortikal eşzamanlılık ve uyaran bittiğinde beklenen yaygın etkinleşme gibi bazı öngörüler desteklenmedi. Bu çalışma bütünüyle bir bilinç teorisini doğrulamadı. Bir yazılımın işitsel ve görsel kayıtları birleştirmesi bilinç ölçümü değildir.

**Mühendislik çıkarımı.** Ortak bir kavram adresi bulunabilir. Her duyu ayrıntısını yerel olarak saklayabilir. Birlikte kaydedildiklerini gösteren ilişki ayrıca sınanabilir. Hipokampüse benzetilecek bir yazılım için ilk aday işlevler bağlama, benzer olayları ayırma ve eksik ipucuyla uygun örüntüyü yeniden çağırmadır. Bütün sistemi yöneten merkez olduğu varsayımını bu veriler gerektirmiyor.

## T09 · Zamanı doğru olan ses gerçekten doğru ses mi?

### Sınamanın kapsamı

Bu deney insan deneylerini sayısal olarak tekrar etmez. İnsan çalışmalarındaki öğeyi tanıma, ilişkiyi bağlama ve zaman ipucunu yanlış kullanma ayrımlarına karşılık gelen üç ayrı yazılım ölçümü yapar. İnsan sinyali, EEG kaydı, ses dalgası, gerçek kamera veya biyolojik nöron modeli kullanılmadı.

Sekiz başlangıçta 16 görsel ve 16 işitsel örneği temsil eden 32’şer ikili özellik üretildi. Her duyuda sekiz yakın çift var. Yakın çiftlerin imzaları dört işarette farklı. Duyuların imzaları ayrı rastgele üretildi. Her gözlemde her işaret bağımsız %10 olasılıkla değişti. Her başlangıçta 16 grup × 16 eğitim örneği sunuldu. İzole eğitimde hangi örneklerin birlikte olduğu ve iki bağlamdan hangisinin geçerli olduğu verildi. Eşleşen grupların adres sırası karıştırıldı. Çoğunlukla temsilci özellikler, aritmetik ortalamayla gecikmeler öğrenildi. Grupları sıfırdan keşfetmek sınanmadı.

Sınamada iki görüntü aynı anda geldi. İlk görüntünün hangi sese ait olduğu soruldu. Seçici yalnız sorgulanan görseli, iki sesi, geliş farklarını ve bir bağlam işaretini aldı. İkinci görsel ayrıca tanıma denetimine girdi. Seslerin sırası rastgeleydi. Gerçek bağlamda beklenti −80 veya +80 yapay zaman birimi, test sapması en çok 24 birimdi. Diğer ses normalde karşıt gecikmeyle geldi. Bu ayrımı kolaylaştıran uzaklıklar araştırma tasarımıdır. Birimler insan beyninden ölçülen milisaniyeler değildir.

- **Anlık, tek gecikme, bağlam** en yakın zamanı sırasıyla sıfıra, öğrenilen genel ortalamaya veya bağlama özgü ortalamaya göre seçer. 60 birimi aşınca reddeder.
- **İçerik** görseli en yakın görsel örnekle tanır. Bu örneğe bağlı ses kalıbına daha çok benzeyen sesi seçer. Yediden çok farklı işaret varsa reddeder.
- **Toplam** farklı işaret sayısına mutlak zaman sapmasının 30’a bölümünü ekler. En küçük puan sekizi aşarsa reddeder. **Uzlaşma** içerik ve bağlam-zaman kararı aynı adayı seçerse yanıt verir. Eşit en iyi puanlarda seçim yoktur.
- **Bağlar karışık** ses kalıplarının adresini bir sıra döndürür. Tek tek tanınabilir öğeler korunur. Bu, modelin bağlantılarını seçici olarak bozan bir yazılım kontrolüdür. İnsan lezyonunu taklit etmez.

### İlk grup · Her hücrede doğru / yanlış / yanıtsız

Her satır sekiz başlangıç × 512 sahne içerir. Aynı sahneler farklı müdahalelerde tekrar kullanıldı. Yanıtsızlık başarı paydasına dahildir. Zaman seçicisinin yüksek sayıları, gecikme aralıklarını özellikle birbirinden ayırdığımız koşullara özgüdür.

| Sahne | Anlık | Bağlama özgü zaman | İçerik | Toplam | Uzlaşma |
|---|---|---|---|---|---|
| Uzak çeldirici | 399/391/3306 | 4096/0/0 | 3853/0/243 | 3853/0/243 | 3853/0/243 |
| Benzer çeldirici | 399/391/3306 | 4096/0/0 | 3414/211/471 | 3850/4/242 | 3414/0/682 |
| Yanlış ses aynı anda | 0/4096/0 | 4096/0/0 | 3414/211/471 | 3830/46/220 | 3414/0/682 |
| Doğru ses aynı anda | 4096/0/0 | 0/0/4096 | 3414/211/471 | 3566/12/518 | 0/0/4096 |
| Her iki ses aynı anda | 0/0/4096 | 0/0/4096 | 3414/211/471 | 3311/172/613 | 0/0/4096 |
| Bağlam ters | 399/391/3306 | 0/4096/0 | 3414/211/471 | 732/2646/718 | 0/211/3885 |

Benzer çeldiricide genel ortalamaya bakan tek gecikme 357 doğru, 360 yanlış ve 3.379 ret verdi. İki zıt gecikmenin ortalaması neredeyse sıfırdı. İçerik yolunda yalnız bağları karıştırınca 3.414 doğru 17’ye indi.

**Kritik karşılaştırma.** Yakın çeldiricide 8.192 görselin 7.729’u ve 8.192 sesin 7.763’ü doğru tanındı. 3.284 sahnede dört öğe de doğru tanındı. Yalnız bu aynı sahnelerde toplam kuralı doğru bağlamda 3.257 doğru, sıfır yanlış ve 27 ret verdi. Sadece bağlam bitini ters çevirince 671 doğru, **2.184 yanlış bağ** ve 429 ret çıktı. Dört öğeyi bilmek bile ilişkinin doğru seçileceğini garanti etmiyor.

İlk grupta hedefin sesi yokken alakasız bir ses beklenen anda geldiğinde uzlaşma 3/4.096 yanlış yanıt verdi. Beklenen anda eşe çok benzeyen bir ses gelince 3.003/4.096 yanlış yanıt verdi. Yakınlık ve zaman aynı yanlış kaynağı destekleyebiliyor.

### Yeni sekiz başlangıçta ek denetim

İlk yanlış eşlemeleri gördükten sonra bir kural daha ekledik. Görsel ve işitsel girdiler önce **kendi duyularındaki 16 örneğin tümüne** göre ayrı ayrı sınıflanıyor. En fazla yedi işaret farkıyla yalnız bir ses adayı görselin öğrendiği eşe karşılık gelirse bu aday seçiliyor. İkinci sürümde ayrıca zaman onayı gerekiyor. Yeni kuralın eskilerle karşılaştırması, ilk gruptan ayrı 49101–49108 başlangıçlarında aynı sahnelerle yapıldı.

| Yöntem | Gerçek yakın eş, doğru / yanlış / ret | Bağlam ters, doğru / yanlış / ret | Yakın ama gerçek eş yok, yanlış kabul |
|---|---|---|---:|
| Toplam | 3849/2/245 | 746/2558/792 | 2897/4096 |
| İçerik ve zaman uzlaşması | 3380/0/716 | 0/232/3864 | 2896/4096 |
| İki ayrı kimlik | 3641/16/439 | 3641/16/439 | 38/4096 |
| İki ayrı kimlik ve zaman onayı | 3641/0/455 | 0/16/4080 | 37/4096 |

Yakın çeldirici varken gerçek eş bulunmadığında iki kimlik kontrolü sekiz başlangıcın her birinde daha az yanlış kabul üretti. Yanlışların toplamı 2.896’dan 38’e indi. Kuralın bedeli, iki sesi yalnız beklenen tek örneğe göre karşılaştırmak yerine her birini 16 adayla karşılaştırmak. Ayrıca iki ses aynı bilinen kimliğe aitse ayırt edilemeyebilir. Bu yaklaşım bilinen 16 bire bir eşleme varsayımından yararlanıyor.

**Karar önerisi.** Geçici bir çağrışımı kullanmak, bir hareket seçmek ve kalıcı kaydın üzerine yazmak için ayrı ölçütler sınanmalı. Burada kalıcı yazma güvenliği sınanmadı. Sonraki karşılaştırma aynı sesi çıkaran iki nesneyi, öğrenilmemiş kaynakları ve değişen gecikmeye uyumu içermeli. Katı zaman onayı yanlışları azaltırken yanıtın tamamen kesilmesine de yol açabildi.

## Tekrar

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

Python 3.12 ve NumPy 2.3.5 ile iki tekrar aynı sonuçları verdi. İlk grup 49001–49008, ek denetim 49101–49108 tohumlarıdır. `summary` ve `confirmation.summary` toplamları, `rows` ve `confirmation.rows` başlangıçları gösterir. `recognized_only` yalnız dört öğenin de doğru tanındığı alt kümedir. Hedefin hiç gelmediği iki koşulda her yanıt yanlıştır. Bu koşullarda doğru davranış `reject` alanında sayılır.
