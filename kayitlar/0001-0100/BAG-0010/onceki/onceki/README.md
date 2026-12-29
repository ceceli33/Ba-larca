# Bağlarca • BAG-0008
29 Aralık 2026 · 10 tur, üç uzman ajan, ortak ses ağı ve ek denetimler · CPU

[Plan](PLAN.md) · [Veri ve lisans](veri/VERI.md)

**Bir sesin arşivdeki kaydını, ses seviyesi ve başlangıç zamanı değişse de bulmak.** Önceki +2 dB kırılmasında doğru ilk adayı bulup reddetmek temel sorundu. 47 profilli düzeltme bu eski koşulu düzeltti. Yeni dalgalar ve başka konuşmacılarda 8×8 enerji yöntemi hedefi kaçırdı. Sonradan eklenen 16 bantlı frekans izi, alt frekansları daha dar böldüğümüzde ayrılmış grupta 203/240 eski sorguyu doğru kabul etti ve 240 yeni sorgunun 3'ünü eskilerle karıştırdı. Yanlış adrese giden eski sorgu yoktu. 37 eski sorguyu reddetti. Toplam 440/480. Arşive alınan söyleyişler değişince 445/480. Bu sonuçlar aynı ses kayıtlarının üç farklı parazit altındaki tekrarlarıdır. Ağ rakamın anlamını öğrenmedi.

**Önemli sınır.** Kaydı yeniden örnekleyip %1 uzattığımız ve perdesini de değiştirdiğimizde doğru eski kabulü 1/240 oldu. Ek arama bunu 179'a çıkardı ancak 18 yanlış yeniye yol açtı. Bu arama varsayılan öğrenciye dahil edilmedi.

## Bu dizinin kullanımı

Bu alt dizin BAG-0010 deneyinin dayandığı önceki araştırmayı belgeler. Gereken veri ve modeller, [ana tekrar betiği](../../tekrarla.py) ile geçici bir dizinde oluşturulur. Çalıştırma ayrıntıları [kayıt kılavuzunda](../../README.md). Bu sürümün tüm deneyleri için bağımsız BAG-0008 kaydını kullanın.

| İnceleme | İçerik |
|---|---|
| [Kaynak](onceki/README.md) | BAG-0007 ve BAG-0006 kaynakları kullanıldı. T01 ana 473 ve ters 469 doğrulandı. |
| [Seviye](seviye/RAPOR.md) | T02–03. Doğru adresin neden reddedildiği. Önceki 16 baytlık kodla düzey ve eğim kontrolü. |
| [Akış](akis/RAPOR.md) | T04–05. Sonraki olayları görmeden ek ölçüm istemek. |
| [Yapay bellek](bellek/RAPOR.md) | T06–07. Eskiye dönüş ve kalıcı yazma. Ses deneyinin dışında. |
| [Ortak ses ağı](ortak/RAPOR.md) | T08–10. Dalga üzerinde kayma, göreli seviye, 13 konum, eğitim ve eşik ayrımı. |
| [Belirgin frekanslar](tepe/RAPOR.md) | Eşit ve değişken genişlikli aralıklar, ek 160 kayıt, hız ve kesme kontrolleri. |
| [Sayımlar](tepe/sonuc.json) | hold ayrılan grup, first ilk grup. main ana galeri, reverse ters galeri. narrow → neural → noise 203 doğru kabulün bulunduğu satırdır. |
| [Hız araması](tepe/hiz.json) | Ek taramanın değişen ve değişmeyen seslerde bedeli. |

Hiçbir dalgalı ses kaydı veya erişim anahtarı arşive eklenmedi. Frekans ve enerji ölçüleri kamusal veriden türetildi. İnsan sesine ait türetilmiş değerler için anonimlik garantisi verilmez. Veri koşulları ve kaynak dizini [veri notunda](veri/VERI.md).
