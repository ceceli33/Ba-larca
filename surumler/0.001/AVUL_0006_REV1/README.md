# AVUL 0.006 REV1 · İlk cevap riskliyse ne olur?

**Mustafa Akbaş · AkbasCore AI · Bağlarca 0.001 · 30 Aralık 2026 · Araştırma sürüyor**

[Önceki mimari](../AVUL_0005_REV10/) · [Deney kodu](https://github.com/ceceli33/Dibekgoz/tree/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006) · [Sınav planı](https://github.com/ceceli33/Dibekgoz/blob/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006/PLAN.md) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006/AVUL_0006_REV1.ipynb)

**Bir soruyu tekrar düşünmeye değer mi?** REV10, öğrendiği bağlantılarla bir yön üretiyordu. REV1 bu yönü ilk cevap olarak kullanır. Bir sinir ağı ek görüş isteyip istemeyeceğini belirler. Açılırsa ikinci sinir ağı, ilk cevap dahil üç aday arasından seçim yapar. Bu davranış sentetik ses ve görüntü görevlerinde sınandı.

![430.080 ilk yanıtın karar yollarına dağılımı](karar.svg)

## Değişen parça nerede?

| Parça | 0.005 REV10 | 0.006 REV1 |
|---|---|---|
| Ortak dil | Her paket 28 bayt | Aynı biçim, aynı dönüştürücü |
| Geçmiş | İpuçlarına göre ilgili panoyu çağırır | Aynı işlev korunur |
| Öğrenci | Eğitimde hangi blokları kullanacağını seçer | 84 öğrencinin ağırlıkları sabit tutulur |
| Hesabı büyütme | Öğrencinin kayıtlı yolu çalışır | G, her soru için durmayı veya iki ek yolu birden çalıştırmayı seçer |
| Cevap | İlk yolun ürettiği yön | Açıkken H, ilk yön veya iki ek yönden birini seçer |
| İlk on alan | Korunan ayrı yol | 61.440/61.440 eski kararla birebir aynı |

**Bağlarca paketi.** Görüntü için 12, ses için 16 baytlık yer ayrılır. Kullanılmayan kısım 136 ile doldurulur. Bir görsel kaydı 85, bir işitsel kaydı 33 paket taşır. 28 bayt tek bir paketi belirtir. Öğrencinin ağırlıkları, bağlam ve çalışma belleği bunun dışındadır.

**G nasıl öğreniyor?** İlk yönün merkeze uzaklığı, oyların yayılımı ve yolun iç kanıtları 27 sayı verir. 24 ara birimden sonra iki puan çıkar. Büyük olan eylemi belirler. Açma puanı eksi durma puanı, olasılık olarak yorumlanamaz. Eğitimde ilk yönün sonraki gözlemle aynı merkeze düşüp düşmediği kullanılır.

**H nasıl öğreniyor?** İkili yol iki ek bağlantı bloğu kullanır. Damıtılmış yol önceki ağın davranışından eğitilmiş bir modeli çalıştırır. Ortak geçmiş kullandıkları için hataları bağımsız değildir. 66 ölçü, 40 ara birim ve üç puanla sonuçlanır. Eğitimde bir veya iki aday doğru merkeze düşüyorsa hedef payı bu adaylar arasında bölünür. Diğer panolar H için ayırt edici hedef vermez. Sınavda G ve H ağırlıkları değişmez.

### K07'nin iki gerçek kararı

A havuzunda alan ve sıra düzenine göre ilk düzeltme ile ilk bozulmayı aldık. Aşağıdaki sayılar insanın okuması için duyusal yönlerden çevrildi. Model sayı listesini, işlem adını ve seçenekleri görmedi.

| İlk düzeltme · Alan 12, sıra 49 | Gözlem |
|---|---:|
| (1, 5, 3) | 6 |
| (5, 2, 7) | 7 |
| (9, 4, 3) | 7 |
| (6, 6, 9) | 12 |
| (5, 3, 8) | 8 |
| **Soru (4, 1, 1)** | **?** |

Bu örneklere uyan bir işlem, birinci ve üçüncü değerin küçüğünü ikinciye eklemek. Soru için 1 + 1 = 2. Dış değerlendiricinin seçenekleri sırasıyla 3, 4, 9 ve 2. İlk yanıt 4’e yakındı. G’nin farkı +1,5504 çıkınca iki ek yol da açıldı.

| Aday | En yakın değer | H puanı |
|---|---:|---:|
| İlk yanıt | 4 | −0,5168 |
| **İkili okuma** | **2** | **+0,0416** |
| Damıtılmış ağ | 4 | −0,2520 |

İki aday 4’e yönelse de H tek kalan 2’yi seçti. Bu örnek çoğunluğa uymanın zorunlu olmadığını gösterir. Ağın yukarıdaki işlemi sembolik olarak keşfettiğini kanıtlamaz.

**İlk bozulma, alan 11, sıra 56.** (2, 5, 4) sorusunda ilk yol ile ikili yol doğru olan 1’e yakındı. G +1,2831 farkla açtı. H’nin puanları −0,0833, +0,0183 ve +0,8652 oldu. Damıtılmış yol seçildi, doğru yanıt 6’ya döndü ve puan kaybedildi. K07’nin A havuzunda 2.560 kararın 816’sı açıldı. 52 hata düzeldi, 28 doğru bozuldu.

## Güçlü kontrol ne söylüyor?

100 tur boyunca iki ortak ağı eğittik. A ve B havuzlarında ayrı ayrı 84/84 öğrenci 20 alanı geçti. Beş yeni koşul sağlandı. 430.080 son kararın 5.906’sında ilk hata düzeldi, 4.146'sında doğru bozuldu. İlk yanıta göre net +1.760 doğru ve +0,409 yüzde puan elde edildi. Bu fark için 12 başlangıç sırasını eşleyen %95 aralık +0,263 ile +0,541 puan.

| Deneme | Doğru | Yorum |
|---|---:|---|
| İlk yanıt | 395.734 | Önceki sürüm, aynı sorular |
| G ve H | 397.494 | Önceden seçilen ana yöntem |
| H hep açık | 397.394 | Farkın aralığı sıfırı içerir |
| G aynı, H karıştırılmış hedefle eğitildi | 395.229 | H’nin eğitimi 2.265 ek doğru sağladı |
| G karıştırılmış hedefle eğitildi, açılma sayısı sonradan eşitlendi | 397.621 | G’nin üstünlüğü belirsiz |
| G aynı, hep ikili yol seçildi | 400.872 | Seçicinin geliştirilmesi gerekiyor |
| Sabit ikili her soruda | 401.156 | En yüksek doğruluk bu karşılaştırmada |

G ilk hataları 0,723 AUROC ile sıraladı. 139.964 ek çağrı, sürekli açık düzene göre %67,46 daha azdır. Son sorulardaki matris çarpımlarının tahmini çarp-topla sayısı sürekli açık H’ye kıyasla %34,99 azaldı. İlk yola göre %44,72 arttı. Gerçek çalışma süresi ve enerji tasarrufu ölçülmedi.

**Sınırlar.** Araştırmacılar mevcut yolları ve eğitim hedefini belirledi. Hangi soruda ek yol açılacağını ve hangi yönün döneceğini ağlar öğrendi. Dışarıdan seçilen sabit ikili kontrol başarısı ana yönteme yazılmadı. Deneyde fiziksel kamera, büyük bir dil modeli veya sınırsız sayıda kendiliğinden oluşan katman yok. Bir sonraki araştırma sorusu, ağın iki yolu birden çalıştırmadan hangi ek yolun yararlı olacağını öngörüp öngöremeyeceği.

## Tekrarlama

[Dibekgoz’daki sabit kaynağı](https://github.com/ceceli33/Dibekgoz/tree/17cd114f8210935a314a522a0ba5b00f13d2c4ff) açın. Hızlı kontrol için aşağıdaki ilk komut yeterlidir. Diğer iki komut tam CPU deneyi içindir.

```bash
python -B avul/0.006/tekrar.py --hizli
python -m pip install -r avul/0.006/requirements.txt
python -Bu avul/0.006/tekrar.py --tam --cikti deney006
```

Hızlı kontrolde kayıtlı sayımlar incelenir. Tam deney eski sürümlerden itibaren model dosyalarını üretir. K07 örnekleri deney006/alt/R1/ornek.json içine yazılır. [Ağın karar kodu](https://github.com/ceceli33/Dibekgoz/blob/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006/alt/neuron.py) · [İşlem denetimi](https://github.com/ceceli33/Dibekgoz/blob/17cd114f8210935a314a522a0ba5b00f13d2c4ff/avul/0.006/alt/yuk.py) · [Önceki K07 örneği](../AVUL_0005_REV10/HESAP.md)
