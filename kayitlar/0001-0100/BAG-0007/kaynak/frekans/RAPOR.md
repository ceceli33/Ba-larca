# T02–T04 · Frekans sınırları hangi gürültüyü ayıklar?

**Alt ve üst frekans sınırı kullanmak iki uçtaki parazitlerde işe yaradı.** Gürültü hem çok alçak hem çok yüksek frekanslara yerleştirildiğinde, sistem 80 arşiv kaydından 58'ini ilk sırada buluyordu. 180 Hz altını ve 3.000 Hz üstünü birlikte zayıflatınca 80'ini de buldu. Güven denetimi bunlardan 47'sini kabul etti. Aynı bantta bir başkası konuştuğunda bu yöntemle doğru aday sayısı 27'den 25'e düştü.

**Mühendislik önerisi.** İlk kayıtta uçlardaki bilgiyi koruyalım. Sorgu esnasında gürültülü kanallara daha az ağırlık vermeyi sınayalım. Ek kontrolde, yalnız orta bantları okumak iki uçtaki paraziti gidermeye yetti. Hangi bantların güvenilir olduğunu sistem henüz kendi seçmiyor.

[Deney planı](PLAN.md) · [Seslerden ölçü çıkarma](hazirla.py) · [Deney ve denetimler](deney.py) · [Sayımlar](sonuc.json)

## İnsan işitmesinden hangi fikri aldık?

Bir sesi duyabilme sınırıyla iki sesi birbirinden ayırabilme becerisi farklı ölçümlerdir. İnsan deneylerinde sesin frekansına bağlı olarak birden çok seçici aralığın etkisi gözlenir. Konuşmadaki yararlı bilgiler, ilk bakışta gereksiz sandığımız uçlarda da taşınabilir.

- [Moore, Peters ve Glasberg, 1990](https://pubmed.ncbi.nlm.nih.gov/2380441/). İnsanlarda hedef ses çevresinde boşluk bırakılan gürültüyle işitsel filtrelerin genişliği ölçüldü. Araştırmadaki iki gürültü düzeyinden düşük olanında 100, 200, 400 ve 800 Hz için ortalama eşdeğer genişlikler sırasıyla 36, 47, 87 ve 147 Hz çıktı. Bunlar dört ayrı merkez çevresindeki genişliklerdir. Kesim eşiği olarak kullanılamaz.
- [Ihlefeld ve Shinn-Cunningham, 2008](https://pubmed.ncbi.nlm.nih.gov/18537388/). İki işlenmiş konuşmanın frekansları az örtüştüğü halde konum ipuçları konuşmacıyı izlemeyi ve seçmeyi kolaylaştırdı. Bizim kayıtlar tek kanallı, iki kulağa gelen konum farkı yok.
- [Motlagh Zadeh ve arkadaşları, 2019](https://pubmed.ncbi.nlm.nih.gov/31685611/). Gürültüde rakamları anlama deneyinde 8 kHz'in üstündeki bilginin de katkısı görüldü. Bizde saniyede 8.000 örnek olduğundan 4.000 Hz üstünde hiçbir çıkarım yapamayız. 180 ve 3.000 Hz bu pilotun deneme değerleridir. İnsan kulağının genel alt ve üst sınırları veya herkes için en iyi aralık olarak önerilmez.

## T02 · Eşit güçte altı gürültü çeşidi

İki gerçek konuşmacının İngilizce rakam kayıtlarına yapay gürültü veya diğer kişinin gerçek konuşması eklendi. Temiz kontrol dışında girişte hedef ve gürültü eşit güçteydi (0 dB). İkinci koşulda hedefin gücü gürültünün on katıydı (+10 dB). Örneğin 0 dB, sessizlik anlamına gelmez. Birincil ölçü, iki uçta aynı anda parazit varken doğru eski kaydın birinci sıraya gelmesi. Hedef en az sekiz ek doğru aday ve 80 yenide en fazla dört yanlış kabuldü. 22 ek doğru, sıfır kaybedilen doğru ve sıfır yanlış yeni kabulüyle bu dar hedef karşılandı.

Her hücre 80 arşiv kaydından kaçında ilk adayın doğru olduğunu gösterir. Sesin anlamı veya rakam sınıfı puanlanmadı.

| Gürültü, 0 dB | Filtresiz | Alt sınır 180 | Üst sınır 3.000 | İki sınır | Dar 800–1.600 |
|---|---:|---:|---:|---:|---:|
| Temiz | 80 | 80 | 80 | 80 | 80 |
| 35–105 Hz | 78 | 80 | 76 | 80 | 80 |
| 3.400–3.900 Hz | 54 | 53 | 80 | 80 | 80 |
| İki uç aynı anda | 58 | 56 | 78 | 80 | 80 |
| 500–2.200 Hz | 16 | 17 | 20 | 21 | 2 |
| Beyaz gürültü | 46 | 49 | 5 | 5 | 1 |
| Diğer konuşmacı | 27 | 29 | 22 | 25 | 21 |

İki uç koşulunda konuşmacı başına doğru adaylar 26/40 ve 32/40'tan 40/40 ve 40/40'a yükseldi. Alt ve üst katkılar eşit değildi. Yalnız üst sınır 78 doğru verdi. +10 dB'de filtresiz ve çift sınırlı sayılar, iki uçta 71 ve 80, orta bantta 54 ve 38, beyaz gürültüde 71 ve 16, diğer konuşmacıda 64 ve 53 oldu. Orta banttaki küçük artış koşullar arasında korunmadı.

Çift sınırlı işlemde 160 son sinyaldeki ortanca sinyal/gürültü değişimi iki uçta +33,40 dB, orta bantta −0,59 dB, beyaz gürültüde +0,96 dB ve diğer konuşmacıda −0,13 dB. Parazit ve hedef ayrı ayrı bilindiği için bu güç ölçülebiliyor. Bu ayrım eşleştirmede kullanılmadı. Beyaz gürültüde enerji oranı biraz iyileşse bile 64 baytlık izi okuma başarısının bozulabileceğini gördük. Dar bant da gürültüyü azaltırken temiz konuşma gücünü ortancada 13,15 dB azalttı.

## T03 · İlk aday ile kabul arasındaki fark

Her yöntemin eşiğini ayarlama grubunda, her koşulda en çok dört yeni örnek kabul edilecek şekilde belirledik. Her koşuldaki beşinci yüksek yeni puanın en büyüğünü aşmak gerekiyor. Tekrarlı birincilikte karar yok. Son grupta aynı eşik korundu. Filtresizde eşik 0,96862, çift sınırda 0,97851 idi. Her satırda 80 eski ve 80 yeni örnek var. Yeni ses, aynı kişinin aynı rakamı ayrı bir zamanda söylemesi.

| 0 dB | Filtresiz doğru kabul | İki sınırla doğru kabul | İki sınırla eskiyi ret | Filtresiz yeniye hata | İki sınırla yeniye hata |
|---|---:|---:|---:|---:|---:|
| Temiz | 80 | 80 | 0 | 2 | 3 |
| Alçak | 24 | 79 | 1 | 1 | 2 |
| Yüksek | 0 | 4 | 76 | 0 | 0 |
| İki uç | 0 | 47 | 33 | 0 | 0 |
| Orta | 0 | 0 | 80 | 0 | 0 |
| Beyaz | 0 | 0 | 80 | 0 | 0 |
| Diğer konuşmacı | 0 | 0 | 80 | 0 | 0 |

Bu iki yöntemin tabloda yanlış adrese kabulü sıfır. Tüm eski sorguları geri çeviren okuyucu güvenli görünse bile işe yaramaz. Eski ve yeni kayıtların rolleri ayarlamada ve son grupta birlikte değiştirilince iki uçta filtresiz 52, çift sınırlı 80 doğru ilk aday, sırasıyla 0 ve 34 doğru kabul çıktı. Her iki yöntemde de yeni kabulü sıfırdı. Aynı sesler yeni rollerde kullanıldığı için bu bağımsız bir veri tekrarı değildir.

## T04 · Yararlı bir ayrıntı da kaybolabilir

160 son temiz sesin her birine, ayrı üç denemede konuşmanın 24 dB altında bir ton ekledik. Her frekans çiftinde 80 örnek ilk, 80 örnek ikinci tonu taşıdı. Süzme sonrası iki olası frekansta faza duyarsız enerji karşılaştırması yaptık. İkinci kontrolde süzmeden sonra konuşmanın ilk gücüne göre −24 dB beyaz okuma gürültüsü eklendi. Her iki yöntem aynı okuma gürültüsünü aldı. Bu deney 64 baytlık bellekten bağımsız olarak dalga üzerinde yürütüldü.

| Yararlı ton | Filtresiz | İki sınır | Filtresiz ve ek gürültü | İki sınır ve ek gürültü |
|---|---:|---:|---:|---:|
| 65 veya 105 Hz | 138 | 85 | 138 | 104 |
| 1.200 veya 1.500 Hz | 157 | 157 | 157 | 157 |
| 3.500 veya 3.750 Hz | 160 | 114 | 160 | 86 |

Her hücre 160 kararda doğru sayısı, rastgele beklenti 80. 3.500 ve 3.750 Hz tonlarının gücü tek başına sırasıyla 38,23 ve 74,85 dB azaldı. 65 ve 105 Hz'de kayıp 53,05 ve 28,12 dB. İki seçenek eşit zayıflamadığından basit okuyucu bir tarafa kayabiliyor. Ek gürültüde alçak frekans yanıtlarının 30'u ilk tonu, 74'ü ikinci tonu doğru buldu. Ölçülen kayıp bu özel okuyucuya ve gürültüye bağlıdır. Filtrelenen her işaretin sonsuza dek silindiği sonucuna varılamaz.

## Sonuçlardan sonra eklenen keşif kontrolleri

Beyaz gürültüde düşüşün okuma yöntemine duyarlılığını sınadık. Bu aşamada ilk sınama sonuçları biliniyordu. Aşağıdaki sayılar yeni konuşmacılarda doğrulanmalıdır.

1. **Okurken kanal seçimi.** Filtresiz 64 baytlık kaydın yalnız 250 Hz üstünden 3.000 Hz'e kadar olan 11 kanalını kullandık. Önceden belirlenen eşik ayarlama yöntemini bu yeni okuyucu için tekrar uyguladık. Çift uçta 80 doğru eski kabulü ve 1 yeni yanlış kabulü bulundu. Eski ve yeni rolleri tersine çevirince yine 80 ve 1 geldi. Bu sonuç, uç bilgileri kayıttan atmayı gerektirmiyor. Orta bantta 9, beyazda 42, diğer konuşmacıda 25 doğru ilk aday verdi. Bu üç koşulda doğru kabul sıfırdı.
2. **Aynı fiziksel filtre, başka okuma.** İki sınır uygulanmış 64 baytlık izde beyaz gürültüde 5/80 ilk aday doğruydu. Yalnız 11 iç kanal okununca 44/80 oldu. Tek başına güç oranı yeterli açıklama sunmuyor. Mutlak kabul eşiği yine hepsini geri çevirdi.
3. **Her kanalın kendi zaman ortalamasını çıkarma.** 16 kanalın tamamında filtresiz kayıtla, orta bantta 16/80 doğru ilk aday 74/80'e çıktı. Mutlak eşik bütün sorguları reddetti. Ayrıca en iyi iki puanın farkını kullanmayı denedik. Ayarlama grubunda aynı hata sınırını uygulayıp bu kez 19 doğru eski ve sıfır yanlış yeni kabul elde ettik. Ters grupta 22 doğru eski ve bir yanlış yeni kabul vardı. Fakat ters grupta başka konuşmacı koşulunda 9 yanlış yeni kabulü çıktı. Yeni yöntemi genel bir çözüm olarak seçmedik.

## Veri, yöntem ve yeniden çalışma

[Free Spoken Digit Dataset v1.0.10, Jakobovski ve katkıcılar](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282). Özgün sesler ve bunlardan türetilen değiştirilmiş sayısal ölçüler [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamındadır. Ham WAV içermez. Açık veri kümesindeki konuşmacı adları, dosya adları ve kaynak PCM özetleri izlenebilirlik için tutuldu. Kayıtları yeniden kimliksizleştirme garantisi yok.

- İki konuşmacı lucas ve yweweler, 10 rakam. Her kişi ve rakam için 23–26 ayarlama arşivi, 27–30 ayarlama yenileri, 31–34 son arşiv, 35–38 son yeniler. Karıştırıcı konuşma ayrı dosyalardan, diğer kişi ve bir sonraki rakamdan geldi. Dokuzdan sonra sıfır kullanıldı. Ayarlamada 15–18, son sınamada 19–22. 320 hedef ve 160 karıştırıcı. 480 kaynak PCM özetinin tümü ayrı. Aynı karıştırıcı iki hedefte kullanıldı. Önceki BAG-0005 sesleri yeni bir deney düzeninde kullanıldı. Her koşul aynı sesleri tekrar ölçüyor.
- Tek kanal, 8 kHz, 16 bit özgün sesler. Genlikler kök ortalama kareye göre eşitlendi. Gürültü için beyaz gürültünün Fourier katsayılarını ilgili aralık dışında sıfırladık. İki uçta alçak ve yüksek bileşenler eşit güçte. Konuşma paraziti kısa ise döngülendi, uzun ise hedef süresine kesildi. Küçükten büyüğe bütün süzme koşulları aynı karışımları aldı. Bu sesler doğal çevre kaydı gibi değerlendirilmemeli.
- Her sınır altıncı derece nedensel Butterworth süzgeciyle uygulandı. Çift sınırda iki kademe ardışık. Sıfır başlangıç durumu, kayıt sonuna ek kuyruk yok. Bu geçişler de ölçümün içindedir. Doğrusallık sayesinde hedef ile parazit ayrı süzülüp toplandı. Güç hesabındaki ayrı bileşenler sınıflandırıcıya gösterilmedi.
- 256 örnekli Hann penceresiyle eşit aralıklı 32 çerçeve alındı. Dörder çerçeve ve sekizer pozitif Fourier kutusu başına güç ortalaması hesaplandı. 8 zaman × 16 frekans hücresi elde edildi. Her kayıt kendi tepesine göre 0 ile −60 dB aralığına kırpılarak 4 dB basamakla 4 bite çevrildi. 128 değer gerçekten 64 bayta paketlendi. Her yöntemin 80 kayıtlık arşivi başlık ve arama maliyeti hariç 5.120 bayt. Sorgunun ve arşivin global ortalaması kendi kaydından çıkarıldı. Karıştırılmış galeride en yüksek kosinüs puanı seçildi. Kimlik puanlamaya girmedi. Eski sorgu ve karşılık gelen kayıt aynı uzunluk ve zaman yapısındaki sesin iki sürümü. Bağımsız bir tekrarı eskiymiş gibi tanımak burada hata kabul ediliyor.
- Bu dalda sabit sinyal işlemleri ve yakınlık araması var. Frekans aralığını öğrenen yeni bir sinir ağı eğitilmedi. Telefon maliyeti ve bağımsız insan işitme performansı ölçülmedi.

Tüm tabloları ve sayımları yeniden üretmek için bir üst dizinde `python3 -B tekrarla.py` çalıştırın. Yalnız bu deneyi çalıştırmak için özgün FSDD dosyalarını bu klasör altında `recordings` dizinine yerleştirin.

```sh
python3 -B hazirla.py recordings --output olcum.npz
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

`olcum.npz` yalnız sayısal ve karakter dizileri içerir, pickle kullanmaz. `packed` sıkıştırılmış sorguları, `gain` bileşenlerin ölçülen güç değişimlerini, `detected` ve `targets` ton kararlarını ve gerçek tonları saklar. `names`, `masknames`, `files`, `pcm` kaynak kayıtları belgeler. `main` ile `reversed` ana ve ters gruplar, `exploratory` ve `margin_control` ek incelemelerdir.

Bu çalışmada iki kez üretilen NPZ'nin sekiz dizisi ayrı ayrı eşleşti. JSON çıktıları bayt düzeyinde aynıydı.
