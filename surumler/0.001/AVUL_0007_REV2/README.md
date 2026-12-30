# AVUL 0.007 REV2 · Ağ bir tek görüş isteyecekse hangi yolu seçer?

**Mustafa Akbaş · AkbasCore AI · Bağlarca 0.001 · 30 Aralık 2026 · Araştırma sürüyor**

[Önceki mimari](../AVUL_0006_REV1/) · [Sabit kaynak ve tekrar](https://github.com/ceceli33/Dibekgoz/tree/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/AVUL_0007_REV2.ipynb) · [Sınav koşulları](https://github.com/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/PLAN.md) · [Bağlarca 0.001](../)

Bir çocuk ilk cevabında tereddüt edince iki arkadaşına birden soruyordu. Şimdi o soruda hangi arkadaşının daha yararlı olacağını tahmin edip tek birine soruyor. Arkadaşının cevabını duyunca kendi cevabında da kalabilir. Deneydeki arkadaşlar aynı ağın ortak bir katmanı paylaşan iki çıkış grubu.

![Önceki temsil, ikinci temsil, durma kapısı, tek çıkış grubunun seçimi ve son karar](karar.svg)

## 1 · Ne değişti?

| Bileşen | 0.006 REV1 | 0.007 REV2 |
|---|---|---|
| Duyusal giriş | İlk temsil | Aynı paketlerden önceden hazırlanan iki temsil |
| Durma kararı | İlk yanıtın etkinliğinden öğrenilen G | Aynı G, aynı ilk yanıt |
| Ek görüş | Her açılışta iki görüş | Sonuçları görmeden bir grup seçiliyor |
| Kabul | İlk yanıt ve iki görüş arasında | İlk yanıt ve seçilmiş görüş arasında |
| Son 430.080 kararda ek görüş sayısı | 264.482 | 132.241 |

**Paket** 28 bayt. Tek görüntü 85 paket, tek ses 33 paket. Bu alan ağın tüm parametrelerini veya çalışma belleğini içermez. Birinci temsil ilk kararı ve puanlama uzayını korur. İkinci temsilde ses ile görüntünün önceki ortak konumu öğretmen görevi görür. Doğrusal izdüşümler ve küçük bir işitsel evrişim ağı bu konumu aynı ham veriden kestirir. 4.608 eğitim çiftinin 922’si ayar seçimine ayrıldı. Ses ağının karışımdaki öğrenilmiş payı yaklaşık %43,05. Sonra tüm eğitim çiftleriyle yeniden öğrenildi.

**Hücre** iki duyusal değeri alır. 84 öğrencideki 461 hücre içinden öğrencilerin en az %90’ında benzer tepki gösterenler birleştirildi. Dört ortak tepki, sekiz gizli yön ve tepki benzerliğine göre iki çıkış grubu elde edildi. Ortak ilk katmandan sonra seçilen grubun iki çıkışı kullanılır. Her grup içinde birden çok birleşim denenebilir.

**Öğrenme** sırasında iki gruptan yalnız birinin sonraki gözleme uyduğu örnekler seçim sinyali verir. 62–48–2 seçici hangi grubu çalıştıracağını, 33–20–2 kabul ağı ilk cevabı koruyup korumayacağını öğrenir. 100 turda 537.600 gözlem ve ağ başına 800 güncelleme yapıldı. Sınavda ağırlıklar donduruldu. Yolların sayısını, hücre düzenini ve eğitim hedefini araştırmacılar belirledi. İlk cevaptan sonra hangi gruba gidileceğini soru türüne bağlayan bir kural yok.

## 2 · Seçim gerçekten işe yaradı mı?

Aynı kapı 297.839 soruda ek görüş istemedi. Açılan soruların 82.370’inde ilk, 49.871’inde ikinci grup seçildi. Açık kalan soru kümesi değişmeden aşağıdaki sonuçlar ölçüldü. Sayılar kapalı sorular dahil tüm son cevapları kapsıyor.

| Yöntem | Doğru / 430.080 |
|---|---:|
| Yalnız ilk grup | 407.999 |
| Yalnız ikinci grup | 408.186 |
| Aynı sayıda rastgele grup seçiminin beklentisi | 408.086,68 |
| Seçim için eğitim hedefleri karışık | 408.005 |
| **Öğrenilmiş tek grup ve kabul** | **410.432** |
| İki grup birlikte ve aynı kabul ağı | 413.330 |
| Önceki sabit ikili, eski algı | 407.479 |
| Önceki sabit ikili, yeni algı ve ona bağlı ön hesap | 417.013 |

Öğrenilmiş seçim, daha başarılı sabit gruptan **2.246** fazla doğru üretti. Önceki 0.006 REV1 bu sorularda 404.966 doğru verdi. Yeni sürümün kazancı 1,271 yüzde puan. 12 eş başlangıç üzerinde 20.000 tekrar ile %95 aralık +1,173 ile +1,365. Aralıklar çoklu karşılaştırmaya göre düzeltilmedi. Her iki havuzda 84 öğrenci de ilerledi ve 20 alanı geçti. İlk 10 alandaki 61.440 karar ayrı korunmuş kolda aynı kaldı. Tek tek alanlarda gerilemeler görüldü.

**Kırmızı takımın bulgusu** yeni algıyı eski sabit ikiliye de verdiğimizde 9.534 ek doğru gelmesi. Bu ek kontrol, ana yöntemi 6.581 doğru geçti. Tüm sorularda tüm çıkışlar çalıştırılınca sonuç 423.073 oldu. Bu iki kontrol ana kararlara geri beslenmedi. Ek uzman sayısı yarıya indi. Algı hazırlama, ortak katmanlar, ara panolar ve bellek trafiği toplam maliyete ayrıca giriyor.

[Öğrenme ve denetim](https://github.com/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/METHOD.md) · [Yol seçimi](https://github.com/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/src/route2.py) · [Fiilî çağrı sayacı](https://github.com/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/kayit/live.json) · [Ek kontroller](https://github.com/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/kayit/extra.json)

## 3 · Bir hücre daha uzun bir matematik ilişkisine taşınabilir mi?

Ayrı pilotta üç girdili eğitimden gelen ortak hücreyi dört girdide tekrar kullandık. Altı gösterim bir duyudan, soru diğer duyudan geliyor. Aşağıdaki sayı tablosu okuyucu için sonradan çözüldü. Ağa sayıları yazıyla veya işlem adlarıyla vermedik.

| B havuzu, kayıt 0 | Dört girdi | Sonuç |
|---|---|---:|
| Görüntü 1 | 2, 6, 2, 9 | 5 |
| Görüntü 2 | 11, 9, 11, 1 | 1 |
| Görüntü 3 | 11, 3, 10, 6 | 2 |
| Görüntü 4 | 6, 7, 10, 5 | 6 |
| Görüntü 5 | 8, 11, 7, 6 | 5 |
| Görüntü 6 | 3, 1, 11, 1 | 1 |
| **Sesli soru** | **1, 3, 10, 7** | **?** |

<details><summary>Örüntüyü ve ağın yanıtını gör</summary>

İlk ve son sayı arasındaki uzaklık 6. Ortadaki iki sayının küçüğü 3. Bu iki sonucun arasındaki uzaklık **3**. Bu açıklama örneklerle uyumlu bir insan çözümüdür. Ağın içte aynı formülü izlediği çıkarılamaz. Ürettiği yön (−0,692272, 0,721637) en yakın 3 merkezine düştü. Dış puanlayıcı 8, 1, 3, 10 arasından 3’ü seçti.

A havuzu kayıt 14’te ise 2, 12, 7, 10 için hedef 2 iken ağ 3 merkezine düştü ve 3 seçildi. Bu ayrım, sayı merkezini şıktan bağımsız ölçmenin neden önemli olduğunu gösteriyor.

</details>

Her soruda önceden tanımlanan **15 düzen ve 960 yol** tarandı. Bu pilot tek grup seçicisini kullanmıyor. Aynı işlem ailesi içinde 2.048 soruda 1.937 doğru şık, 1.841 doğru özgün sayı ve 1.762 doğru şık merkezine eşleşme bulundu. Son ölçü gürültülü şık kaydının merkezini temel alır. Gösterimler başka sorularla değişince doğru şık sayısı 539’a indi. Bu bulgular örneklerden yararlanmaya işaret ediyor. Yeni işlem keşfi ve genel matematik yeterliği henüz gösterilmedi. Sorular proje içinde üretildi.

[Matematik protokolü](https://github.com/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/MATH.md) · [Sayıları yeniden say](https://github.com/ceceli33/Dibekgoz/blob/c6dee28e1dc965d2e883383b5a43017d5cd7d995/avul/0.007/src/integer7.py) · [Önceki nokta kartları](https://github.com/ceceli33/Dibekgoz/blob/1a0891a0b4aa6227cff72a0b8e9d76037f4cb98f/avul/0.003/README.md#L47-L84)

## Bir sonraki araştırma sorusu

Yüzlerce yol içinden yalnız gerekenleri seçen bir ağ, en güç alanında bile tüm yolları kullanan karşılaştırmaya yaklaşabilir mi? Bir sonraki deneyde her alanı ve ön hesap dahil toplam maliyeti ayrı sınamak gerekiyor.
