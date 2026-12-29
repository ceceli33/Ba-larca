# T02–T03 · Hangi anıdan şüphelenmeli?

Bir anı iki açıdan yanlış olabilir. Beklenen eylem işe yaramayabilir veya saklanan 64 bitin bir bölümü hatalı olabilir. Bu deney yalnızca eylemin işe yarayacağı beklentisini denetledi. Ana grupta 921 kalıcı kaydın 55’inde bu beklenti yanlıştı. Kalan 866 kaydın 3’ünde içerik hatası vardı. **Alarm vermek kaydı değiştirmez.**

## Nasıl öğrendi?

T02’de BAG-0010’un eski onay puanının düşüklüğü tek başına şüphe nedeni sayıldı. T03’te ağ bu puanın yanında yeni eylem sonuçlarının ortalamasını, standart sapmasını, en küçük değerini ve sıfırın altında kalanların oranını gördü. Sonuçlar ihtiyaç ve eylem yönleriyle çarpıldığından, yüksek değer beklenen etkinin gerçekleştiğine işaret ediyor.

Eğitimde 3.750 ayrı kayıt için sekizer yeni deneme dizisi üretildi. Her kaydın hedefi, bu dizilere dahil edilmeyen sonraki 64 eylemin ortalaması 0,5’i geçmezse “beklenti hatalı” oldu. Böylece eğitimde 30.000 satır, 3.750 ayrı hedef vardı. Ağ, gerçek olay türünü, kayıt kimliğini ve doğru bitleri girdi olarak almadı.

4, 8 ve 16 eylem için aynı dizinin başından gözlem alındı ve ayrı ağlar eğitildi. Her ağda 5 girdi, 8 tanh birimi, 1 lojistik çıkış ve 57 öğrenilen sayı var. Bir kontrol yalnız yeni sonuçların ortalamasını kullandı. Diğerinde eğitim hedefleri kayıtlar arasında karıştırıldı. Her yöntem için 2.797 ayrı ayar kaydında yararlı görünenlerin en fazla %5’ine alarm veren en gevşek eşik donduruldu. Bu oran sınamada aşılabilir.

## Ne bulduk?

Hücrelerdeki ilk sayı fark edilen etki hatası, ikincisi yararlı anılara verilen yanlış alarm sayısıdır. İlk sütunda 55 hata ve 866 yararlı kayıt, ikinci sütunda 67 ve 873, üçüncüde 59 ve 883 var.

| Yöntem | Ana grup | BAG-0010 ikinci grup | Yeni grup |
|---|---:|---:|---:|
| Eski onay puanı | 25 / 47 | 40 / 48 | 23 / 41 |
| 4 eylem, ortalama | 48 / 37 | 56 / 57 | 42 / 53 |
| 4 eylem, ağ | 53 / 43 | 58 / 42 | 52 / 44 |
| 8 eylem, ortalama | 53 / 36 | 62 / 48 | 53 / 54 |
| 8 eylem, ağ | 55 / 35 | 64 / 33 | 56 / 46 |
| 8 eylem, karışık hedef | 3 / 36 | 11 / 40 | 11 / 46 |
| 16 eylem, ortalama | 55 / 44 | 67 / 37 | 59 / 51 |
| 16 eylem, ağ | 55 / 43 | 67 / 34 | 59 / 53 |

Ana grupta sekiz eylemden sonra ağın verdiği 90 alarmın 55’i etki hatası, 35’i sağlam anıydı. Yalnız içerik hatası olan 3 anıya alarm vermedi. Yeni grupta 8 eylemle yanlış alarm oranı %5,21’e çıktı. 16 eylemle basit ortalama da bütün etki hatalarını yakaladı ve yeni grupta ağdan iki az yanlış alarm verdi.

İkinci bir denetim olmadan her alarmda kaydı değiştirmek sağlam anıları riske atar. Simülasyon, eylemi yeniden deneyebildiğimizi ve denemeler sırasında dünyanın aynı kaldığını varsayıyor. Eşleştirilmiş dünyalar aynı rastgele çekilişleri paylaşıyor. Sayımlar birbirinden bağımsız kişiler veya ses kayıtları olarak yorumlanamaz.

## Tekrar

Bu dizinde `python -B hata.py` çalıştırılır. `out/hata_model.json` ağırlıkları ve eşikleri, `out/hata.json` bütün sayımları içerir. Modelin dosyadan geri açılması, kayıt sırasının değiştirilmesi ve tek kayıt üzerinde karar verme kontrolleri kodun içindedir. İki CPU çalışmasında iki JSON dosyası da bayt düzeyinde eşleşti.
