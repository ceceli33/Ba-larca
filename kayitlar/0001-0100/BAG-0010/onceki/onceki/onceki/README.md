# Bağlarca • BAG-0007
29 Aralık 2026 · CPU · 10 tur ve ek kontroller · 3 uzman ajan ve ortak öğrenci

**Ağ bu deneyde bir sesi eski sayma, reddetme ya da tekrar dinleme seçeneklerine birlikte puan verdi.** Eylem ağının ilk başlangıcında 240 eski sorgunun 236'sını doğru hatırladı. 240 yeni sorgunun 3'ünü tanıdık sandı. Eski sorgularda ayrıca 1 yanlış adres ve 3 ret var. Toplam 473/480. Ek ölçümsüz aynı ağ 471 doğru verdi. Bu sonradan eklenen öğrenci, ana deneyin ilk sonucu olan 238 doğru kabul ve 14 yanlış yeni kabulünden ayrı tutuldu. Sorgunun gücü 2 dB artırıldığında 236 doğru kabul 51'e indi.

[On tur](PLAN.md) · [Veri ve lisans](kaynak/veri/VERI.md)

## Bu dizinin kullanımı

Bu alt dizin BAG-0010 deneyinin dayandığı önceki araştırmayı belgeler. Gereken veri ve modeller, [ana tekrar betiği](../../../tekrarla.py) ile geçici bir dizinde oluşturulur. Çalıştırma ayrıntıları [kayıt kılavuzunda](../../../README.md). Bu sürümün tüm deneyleri için bağımsız BAG-0007 kaydını kullanın.

| Bölüm | Ne öğrendik? | İnceleme |
|---|---|---|
| T01 | BAG-0006'nın yedi sonuç dosyası yeniden üretildi. | [Korunan kaynak](kaynak/README.md) |
| T02–03 | Alt ve üst sınırı birlikte kaydırmak, 64 baytlık ayrı deneyde 284 doğru kabulü korurken yanlış yeniyi 22'den 15'e indirdi. İki parçaya bölme tutarlı bir katkı vermedi. | [Frekans](frekans/RAPOR.md) · [Aktarım](frekans/EK.md) |
| T04–05 | Eski izde yalnız eşik değişince 43, kod uyumunu öğrenince 158 doğru kabul elde edildi. | [Güven](karar/RAPOR.md) |
| T06–07 | Bağımsız duyarga ve gecikmeli yazma farklı hataları azalttı. İki duyargada görülen 28 adımlık olaya karşı başarısız. | [Yapay bellek](degisim/RAPOR.md) |
| T08–10 | Yeni iki bitlik kod ve hücre tahmini ilk adayı iyileştirdi. İlk güven eşiği yanlış kabul hedefini kaçırdı. | [Ortak deney](ortak/RAPOR.md) · [İkinci hesap](karar/denetim.json) |
| Ek | Eşik, eylem ve zaman hassasiyeti ayrıldı. | [Ek plan](ortak/EK_PLAN.md) · [Eylem](ortak/eylem.json) · [Dayanıklılık](ortak/saglamlik.json) |

Aynı kişinin aynı rakamı farklı söylemesi yeni kayıttır. Doğru cevap sesin tam olarak hangi kayda ait olduğu veya arşivde bulunmadığıdır. Anlam, konuşma üretimi ve yeni kelime öğrenme ölçülmedi. Kalıcı yazma ile ilgili tüm sonuçlar ayrı bir yapay deneyden gelir. Gerçek ses belleğinde otomatik yazma etkinleştirilmedi.

## Kaynak ve kullanım

BAG-0006 deneyinin kaynak kodları ve sonuçları `kaynak/` altında yer alır. Özgün kayıtlar Jakobovski ve Free Spoken Digit Dataset katkıcılarından, [FSDD v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282). Ölçü tabloları, kaynak kayıtlar ve uyarlanmış ses verileri [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamında. Ham WAV yok. Bu sürümde mevcut ölçülerden yeniden kodlanan galeri, yapay bozulmalar ve eğitim yoluyla küçük parametre dosyaları üretildi. Kamusal özgün ses verileri dışındaki özel kayıtlar, bulut erişim bilgileri veya önceki özel model ağırlıkları bulunmuyor. Ayrıntılar [veri notunda](kaynak/veri/VERI.md). Bu paketteki çalışmayla proje kodu için yeni bir lisans belirlenmedi.
