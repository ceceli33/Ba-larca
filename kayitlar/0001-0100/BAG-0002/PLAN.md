# Bağlarca BAG-0002 · Ortak temsil için on tur

Önceki kayıtta bir olayın görme ve işitme özetleri aynı satırdaydı. Şimdi ayrı yollarla gelen iki gözlemin aynı kavramı işaret edip etmediği ve o kavramın bir olayı tanımlamaya yetip yetmediği ölçülüyor. Bir sinir ağının kendiliğinden dil veya bilinç geliştirdiği sınanmıyor. Bu belge tüm deneylerin önceden kaydedilmiş protokolü değildir.

| Tur | Soru | Kod |
|---|---|---|
| DK2-T01 | Aynı el yazısını farklı görüntü biçimlerinden okuyabiliyor muyuz? | ortak/bicimler.py |
| DK2-T02 | Yedi metin biçiminden kişi, zaman, eylem ve olumsuzluk korunuyor mu? | dil/deney.py |
| DK2-T03 | “Oraya” bağlamı olmadan hedef bilinmiyor kalıyor mu? | dil/deney.py |
| DK2-T04 | Sabit bütçede odak ve arka plan nasıl paylaştırılmalı? | odak/deney.py |
| DK2-T05 | Dikkat yanlış bölgeye yönelirse sonuç ne olur? | odak/deney.py |
| DK2-T06 | Ayrı öğrenen iki giriş ağı aynı Türkçe sözcük koduna ulaşabiliyor mu? | ortak/deney.py |
| DK2-T07 | Bit azaltma, bozulma, yeni konuşmacı, yanlış eşleştirme ve basit yöntemler neyi değiştiriyor? | ortak/deney.py |
| DK2-T08 | Bir olayı bulma ile bir kavramı tanıma ayrılabiliyor mu? | bellek/deney.py |
| DK2-T09 | Hatırlanan bilgiyi yeni gözlem saymak neyi bozuyor? | bellek/deney.py |
| DK2-T10 | Yeni duyusal giriş olmadan hedef ve niyet ayrı ayrı geri okunabiliyor mu? | ortak/baglam.py |

Ortak ağ deneyi için ayırma kararı ilk eğitimden önce yazıldı. El yazısında orijinal dizinin ilk 1.250 görüntüsü eğitim, kalan 547 görüntü sınama. Dört konuşmacıdan 5, 6, 7 numaralı 120 ses eğitimde, 0 ve 1 numaralı 80 kayıt sınamada. Diğer iki konuşmacının 0–4 arası 100 kaydı yalnız sınamada. On kavramlı zorunlu seçim, rastgele beklenti %10. Ana model tohumu 711, ikincil başlangıçlar 712–715. Karar ölçüleri her giriş türünde doğru sayısı, aralarında çelişki varsa ret ve kayıt maliyeti. Bir telefon üzerinde hız, enerji ve gerçek internet çapında kapsama sınanmıyor.
