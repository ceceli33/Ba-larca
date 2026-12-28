# Bir bağlantı yeniden seçilince eski olay da geri gelir mi?

## T02 · AVUL kaydından çıkan ayrımlar

AVUL T91–T100 arşivinde 521, QHM 101–110 arşivinde 24 üyenin ZIP bütünlük denetimi geçti. İki arşivdeki QHM110 `engine.h` ve `bridge.c` kopyaları aynı. AVUL’un altı kilit dosyasını açık sürümle bayt düzeyinde karşılaştırdık. Aşağıdaki guven, avul02, adapter80, scheduler100, duyu100 ve gecikme kaynakları eşleşti. Açık agent100, T90 kayıtlarını doğrulama bölümünde farklı. T100 raporunu arşivdeki JSON toplamlarıyla kontrol ettik. Eski ağları yeniden eğitmedik.

- **Bir bağı uyutmak.** [T37](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/5A/t37.py#L83-L120) az katkı sağlayan bağın kimliğini, yönünü ve ağırlığını arşive ayırır. Tek başına T37 bütün kabul sınamalarını geçmedi. [AVUL 0.2](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/AVUL02/avul02.py#L11-L54), [adapter80](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/AVUL02/t80/adapter80.py#L10-L14) üzerinden [guven.py](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/AVUL02/core/guven.py#L9-L136) kullanır. Yalnız seçilmiş sonucun hatasından sekizer gözlemlik bloklar oluşur. İki bloğun işareti ve toplamı yeterliyse kayıtlı yöne en çok 48 seçimlik geçici oy hakkı açılır. Kalıcı açılış beş bloğun alarmını ve sonraki sekiz bloğun doğrulamasını bekler. Eski alt ağ varsa kopyalanır. Yoksa daha sıkı bir eşikten sonra yeni ağırlık tahmin edilebilir.
- **Eski bağı gerçekten yüklemek.** [T82–T87](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/seriler/T81-T90/SONUC.md#L13-L30) eğitim kayıtlarında 196.608 karar, 37 uyutma, 30 uyanma, 22 eğitimli alt ağ yüklemesi var. Geçici deneme sayacı 17.568, oylamayla değişen açgözlü tercih sayacı 1.143. Bu sayımlar yarar ölçmüyor. [QHM110 köprüsü](https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-101-110/bridge.c#L20-L65) ise 5 × 16 seçilmiş sonuçta 10 adayın işaretleriyle tahmin hatasını karşılaştırıp puana katkı veriyor. [Oylama kapalı kontrolü](https://github.com/ceceli33/Qwen-H3-Memory-/blob/d5aaed993df992c5a7b88c553cd80cda907e4e27/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md#L15-L35) karma görevde çok yakın. Oy kuralının tek başına üstünlüğü belirsiz.
- **Hesaplamayı açmak.** T100’de [ilk seçici](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/scheduler100.py#L22-L64) tabloyu, [ikinci seçici](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/agent100.py#L69-L127) ağır ağı çağırır. [T99](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/seriler/T91-T100/SONUC.md#L41-L62) karar döngüsünde iki seçici 45,54 CPU saniyesi ve %63,71 ödül, yalnız tablo 5,27 saniye ve %64,04 ödül aldı. Telefonda enerji ölçülmedi. T100 kabul koşullarının 11/20’si geçti.
- **Kavram, zaman ve seçim.** [Ses–şekil öğrenmesi](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/duyu100.py#L38-L61) 0–3 adım arasından tek ortak gecikme seçiyor. [Ek kontrolde](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/bag100/BAG.md) 216 gözlem sonrası sabit ve oynak gecikmede aynı 1.192/1.440 şekil bulundu. Zaman isabeti 1.440’tan 359’a indi. [Donmuş ilk seçimde](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/seriler/T91-T100/SONUC.md#L76-L93) sekiz öğrencinin algı ve eşlemesi değişmeden T96’nın 1.305/1.536 doğrusu T100’de 754’e indi. Tablo, ipucu ve seçiciler elle geri verilince 1.268 oldu. Aynı T100 sahnelerinde [basit eşleme](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/1ee13bc1b411c3113e0b1ab5a529d4cbf1359d9f/deneyler/AVUL02/ilk100.py#L8-L27) 1.300 doğru verdi. Algı eşlemesi korunurken seçim bozulabiliyor.

## T08 · Eski bağı seçme deneyi

Her başlangıçta 16 yapay kavramın dörder ayrı olayı var. Görüntü ve ses yerine 64 bitlik bağımsız izler kullandık. İlk 32 bit kavram içinde ortak, kalanı örneğe özgü. İki duyusal ipucu aynı kaynak olayı gösterir. Aranan, bu olaya bağlı sonraki izin adresidir. A ve B aynı kavramın farklı örneklerine bağlanır. Eğitimde iki dönemin sınırını biz verdik. Her dönemin 64 temiz çiftinden ayrı bir tablo kuruldu. Deneme sırasında hangi dönemin geçerli olduğu söylenmedi.

Her yöntem aynı **1.680 bayt** dizisini okudu. Üç iz dizisi 3 × 64 × 8 = 1.536 bayt, iki yönlendirme tablosu 2 × 64 = 128 bayt, geçmiş sekiz adres çifti 16 bayt. Biçim sabit ve başlıksız. İşlem süresi, geçici bellek ve program bu sayıya dahil değil. Kayıtlı izler ve özgün tablolar 256 başlangıcın tümünde aynı kaldı. Hasar bir kopyaya uygulandı.

Son sekiz tamamlanmış çiftin her birinde %12,5 olasılıkla diğer tablonun hedefi gözlendi. Geçmiş ve sorgular farklı kavramlardan geliyor. Her sınama ipucunda üç bit ters çevrildi. Okuyucu en yakın Hamming adresini buldu. Pencere en çok destek alan tablodan okudu, eşitlikte B’yi korudu. Temkinli sürüm en az beş destek ve üç oy farkı aradı. Ayrıca mevcut her ipucunda en yakın tek adresin uzaklığı en çok yedi olmalı ve adresler uyuşmalı. Diğer yöntemler görüntü yoksa sesi kullandı, her durumda bir yanıt verdi. Eşit yöntemde iki tablo arasında kura çekildi.

### A → B → A dönüşünde doğru tekil adres sayıları

Her satır 256 ayrı başlangıç ve her başlangıç için aynı geçmişle verilen 32 karardan oluşuyor. Payda 8.192. Bağımsız geçmiş sayısı 256. Aynı sorgular farklı koşullarda tekrarlandı. Pencere son sekiz çifti tutuyor. İlk satırda tamamı B döneminden. Sorgular birbirine geri bildirim vermiyor.

| Yeni çift | Son tablo B | Eşit | Son kanıt | Pencere | Temkinli doğru | Temkinli yanlış | Ret |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 4.105 | 864 | 64 | 32 | 7.648 | 512 |
| 2 | 0 | 4.105 | 7.008 | 96 | 32 | 4.512 | 3.648 |
| 4 | 0 | 4.105 | 7.424 | 2.176 | 256 | 448 | 7.488 |
| 8 | 0 | 4.105 | 7.200 | 8.032 | 7.520 | 0 | 672 |
| 16 | 0 | 4.105 | 7.360 | 8.128 | 7.744 | 0 | 448 |

İlk kararda pencerenin 8.192 cevabının tamamı doğru kavramdaydı. Yalnız 64’ü doğru olayı gösterdi. Bağlam yeni değiştiğinde kısa geçmiş daha hızlı yön değiştirdi. Yeterli kanıttan sonra uzun geçmiş daha kararlıydı. B devam ettiğinde pencere 8.192 doğru yaptı. Sorgulanan kavramların yarısı A’ya dönüp yarısı B’de kalınca tek ortak seçim 4.096 doğruya düştü.

### On altı yeni çiftten sonra temkinli okuma

| Koşul | Doğru olay | Yanlış kabul | Ret |
|---|---:|---:|---:|
| Görüntü yok, ses sağlam | 7.744 | 0 | 448 |
| Yanlış görüntü, doğru ses | 0 | 0 | 8.192 |
| Yanlış görüntü, ses yok | 0 | 7.744 | 448 |
| Aynı kavramdan kayıt dışı yeni örnek | 0 | 32 | 8.160 |
| Sorgulanan A bağlarının dörtte biri yanlış | 5.808 | 1.936 | 448 |
| Kayıtta olmayan C eşlemesi | 0 | 0 | 8.192 |
| Geçmişte eşler bir adım kaymış | 0 | 0 | 8.192 |

**Sınır.** Köprü hasarında kabul edilen 7.744 cevabın hepsi doğru kavramdaydı. 1.936’sı yanlış olaya gitti. İki ipucunun uyuşması sonraki bağlantıyı doğrulamıyor. Eski örnekleri değiştirmeden seçim yapmak mümkün oldu. Bağlamın kendiliğinden keşfi, gerçek ses ve görüntüden iz öğrenimi, yeni bir C bağlantısının kurulması ve AVUL’a entegrasyon bu deneyin dışında.

İlk geliştirme 42001–42032 başlangıçlarıyla yapıldı. Yerel değişim kontrolünü ekleyip aynı karar kurallarını 43001–43256 ile iki kez çalıştırdık. JSON sayımları aynı. Bu dizinde Python ve NumPy ile `python3 -B deney.py --output sonuc.json` yeterli.
