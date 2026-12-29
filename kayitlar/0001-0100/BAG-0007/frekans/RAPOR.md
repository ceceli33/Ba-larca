# T02–03 · Bir aralık mı, iki aralık mı?

**İki aralığı birden seçmek genel kazanç getirmedi.** Ağ orta frekanslarda parazit varken çoğunlukla kenarlara yöneldi. Ancak toplam altı kanalı iki üçlüye ayırmak, tek bir kayan altılıya göre 7 yanlışı düzeltirken 12 doğruyu bozdu. Beş başlangıcın ikisinde iki aralık öne geçti. Arşiv rolleri ters çevrildiğinde de sonuç yön değiştirdi.

**Daha umut verici yol**, ağın alt ve üst sınırı seçmesi ve eski benzerlik hesabıyla adres aranması. Bu sonradan eklediğimiz kontrolde, basit değişken altılıya göre aynı sayıda eski kaydı doğru kabul edip yedi daha az yeni sesi eski sandı. Bazı koşullarda yanlış kabul sınırı yine aşıldı.

## T02 · Sınırların hareketi

Her ses izi 16 frekans kanalı ve sekiz zaman bölümünde dörder bit, toplam 64 bayt. Bunlar 8 kHz sesin 256 noktalı dönüşümündeki sıfır dışındaki 128 katsayının sekizerli grupları. Her kanal yaklaşık 250 Hz genişliğinde. Ağ bunların zaman içindeki değişiminin temiz kayıtta ne kadar korunacağını tahmin eder. Örnek olarak 0 dB orta parazitte iki üçlü yöntemi en alt üç kanalı 160 sorguda sırasıyla 70, 71, 72 defa seçti. 7–9. kanallar yalnız 14, 12, 11 defa seçildi. İki uç birlikte bozulduğunda ise en üst üç kanal yalnız 1, 0, 0 defa seçildi. Aynı sesin iki farklı aralığına bakılıyor. İkinci bir fiziksel ölçüm yok.

Tahmin ağı 12 giriş, 12 tanh birimi ve tek tanh çıkışlı. Her kanalda ortalama, standart sapma, en küçük ve büyük değerler, ardışık mutlak fark, komşu düzey, komşu sapma, komşuyla zaman uyumu, kanalların ortalama sapması ve ortalama düzeyi, en yüksek sapma ve kanal konumu girdi. Geçmiş temiz ve karışmış kanalın zaman ortalaması çıkarıldıktan sonraki kosinüsü hedef. 160 kayıt × 13 koşul × 16 kanal üzerinden 32 geçiş, 256 örneklik gruplar, Adam adımı 0,005. Tahmin 0–0,985 ile sınırlandı. Ağ 169 parametre ve 24 ölçekleme sayısıyla float64 olarak 1.544 bayt. Buna eşik ve geçici alan eklenir.

Tek altılı için 11, iki üçlü için 66 olası yerleşim arasında tahmin kareleri toplamı en büyük olan seçilir. İki üçlü bitişik de olabilir. Orta parazitte 160 sorgunun 72'sinde araya boşluk girdi. Her sorguda seçimden önce bütün kanallar incelendi. Sabit altılı 2–7. kanallar. Serbest altılı bitişiklik şartı aramıyor. Seçilmeyen kanallar arşivden silinmedi.

## T03 · Arşiv kararı

FSDD'nin BAG-0006'da kullanılmış ölçüleri. 23–30 numaralı 160 kayıt öğrenme, 31–38 eşik, diğer iki kişinin 39–46 kayıtları son karşılaştırma. Eşik her yöntemde 13 koşulun her birinde en çok 4/80 yanlış yeni kabule izin verdi. Bu yüzden BAG-0006'daki farklı eşik grubuyla kabul sayıları doğrudan karşılaştırılamaz. 80 eski sorgu aynı dalganın bozulmuş biçimi, 80 yeni sorgu aynı kişi ve rakamın farklı söylenişi. Alt, üst, iki uç, orta, beyaz ve konuşma karışımları 0 dB. Aynı 160 kayıt altı kez kullanıldı. 960 karar bağımsız sesler sayılmaz.

| Yöntem | İlk / 480 | Doğru kabul / 480 | Eski ret | Yanlış yeni / 480 | Toplam / 960 | Ters | +10 dB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sabit 180–3.000 Hz dalga filtresi | 291 | 214 | 266 | 25 | 669 | 667 | 687 |
| Zamansal değişken 6, eski kosinüs | 383 | 284 | 196 | 22 | 742 | 732 | 773 |
| Sabit 6, yeni puan | 335 | 97 | 383 | 12 | 565 | 569 | 571 |
| Değişken 6, yeni puan | 390 | 166 | 314 | 21 | 625 | 617 | 628 |
| Kayan 6, yeni puan | 384 | 171 | 309 | 25 | 626 | 621 | 633 |
| İki üçlü, yeni puan | 385 | 173 | 307 | 32 | 621 | 628 | 623 |
| Serbest 6, yeni puan | 388 | 180 | 300 | 33 | 627 | 633 | 633 |
| Yumuşak 16, yeni puan | 392 | 122 | 358 | 8 | 594 | 592 | 614 |
| 16, karışık hedef | 368 | 50 | 430 | 1 | 529 | 528 | 573 |
| 16, basit sapma | 397 | 24 | 456 | 2 | 502 | 504 | 509 |

0 dB'de yanlış adrese kabul sıfır. Yeni puan, kanalın tahmin edilen benzerliğini (r) yoğunluğa dönüştürür. k = r(7 − r²)/(1 − r²). Adayın o kanaldaki kosinüsü s için k·s − log E[exp(k·t)] değerlerini toplar. Burada t için (1 − t²)² ile orantılı bir yoğunluk varsayıldı. Sabit terim 64 noktalı sayısal integralle hesaplandı. Bu yaklaşık puanın güvenilir bir olasılık olduğu varsayılmamalı. Basit sapma kontrolünde r kanal varyansının, varyans artı bire bölümüdür.

## Ek kontrol · Seçimi koru, puanlamayı değiştir

İlk sayımlardan sonra aynı seçime BAG-0006'daki ortak kosinüsü uyguladık. Seçili kanalların zaman ortalamaları ayrı çıkarılır, ardından hepsi birlikte tek vektör gibi karşılaştırılır. Yumuşak yöntemde kanal ağırlığı r². Eşikler aynı geliştirme grubunda tekrar seçildi. Hücreler doğru eski kabulü / yanlış yeni kabulü, ikisi de 80 üzerinden.

| Okuma | Temiz | Alt | Üst | İki uç | Orta | Beyaz | Konuşma | 0 dB doğru / 960 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Değişken 6 | 80/7 | 74/7 | 79/8 | 73/6 | 53/1 | 0/0 | 5/0 | 742 |
| Kayan 6 | 80/5 | 73/4 | 80/5 | 74/5 | 48/1 | 0/0 | 9/0 | 749 |
| İki üçlü | 80/6 | 73/5 | 80/4 | 71/2 | 44/1 | 0/0 | 4/0 | 740 |
| Yumuşak 16 | 80/5 | 77/5 | 80/8 | 76/3 | 24/1 | 1/0 | 0/0 | 721 |

Kayan altılı 27 yanlışı düzeltti, 20 doğruyu bozdu. 284/480 doğru eski kabulü değişmedi. Yanlış yeni kabulü 22'den 15'e indi. İlk aday doğrusu ise 383'ten 361'e indi. Ters arşivde toplam 737 ve 732, +10 dB'de 770 ve 773. Beş başlangıçta kayan altılı 749, 748, 754, 745 ve 735 doğru verdi. İki üçlü sırasıyla 740, 734, 743, 727 ve 733. Yöntem seçmek için yeni kişilerle bağımsız kontrol gerekiyor. Özellikle beyaz gürültü ve karışan ikinci konuşmacıda yeterli bilgi kurtarılamadı.

[Plan](PLAN.md) · [Kod](deney.py) · [Koşul ve eşik sayımları](sonuc.json) · [Veri kaynağı](../kaynak/veri/VERI.md)

Ölçümleri üretip sonuçları denetlemek için bir üst dizinde `python3 -B tekrarla.py` çalıştırın.
