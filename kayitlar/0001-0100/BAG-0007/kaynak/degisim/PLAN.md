# DK6-T05 ve T06 · Test öncesi plan

29 Aralık 2026. Bu yerel not deney yazılmadan ve yeni sonuçları görmeden hazırlandı. Bağımsız bir ön kayıt değil.

Tarih düzeltmesi. İlk kayıtta 28 Aralık yazıyordu. İlk ölçümlerden sonra İstanbul yerel tarihine göre 29 Aralık olarak düzeltildi. Araştırma sorusu ve ölçütler değişmedi.

**Soru.** Saklanmış bir örnekte 64 işaretten azı değişirse ne zaman ikinci bir kayıt açılmalı? Gerçek değişiklik geri çekildiğinde ilk kaydın korunması ne kazandırır? Yalnız geçmiş ve şimdiki ölçü kararın girdisidir. Değişen işaretin yönü, kimliği, olayın başlangıcı, kalma süresi ve doğru cevap ağa verilmez. Önceden bilinen A kaydı temizdir.

## Düzenek

Her dizi 88 adımdır. 64 ikili işaret bağımsız %5 ölçüm hatası taşır. 16–31 adım A'dan sonra 1, 2 veya 4 sabit işaret tersine döner. Kalıcı diye tanımladığımız B, 32 adım sürer, sonra A geri gelir. Ayrı karşı örneklerde aynı değişiklik hiç yoktur veya 1, 2, 4, 8, 16, 24 adım sonra biter. Kısa değişimler ölçüm yanılması sayılır. Bu sınıflar deney tercihi. Aynı başlangıç, aynı işaretler ve aynı gürültüyle her süreye ayrı akış üretilecek. İki akış ayrılana dek gözlemler ve kararlar eşit olmalı. Zor denetim %12 ölçüm hatasıyla aynı tasarım.

## T05 · İlk alarm

- Ağ eğitimi 2.048 dizi. Yarısı yaklaşık 32 adımlık B, geri kalanı değişimsiz veya 1, 2, 4 adımlık yanılma. Hedef, geçmiş örneğin o anda 32 adımlık B içinde olup olmadığı. Eğitim doğrusu sonradan sağlanır. Sınamada gelecek veya gerçek sonuç gösterilmez. Küçük ağ sekiz tanh birimi kullanır. Girdiler son 1, 2, 4, 8, 16 adımda eski kayıttan farklı işaretlerin toplamı, en çok ve ikinci en çok yinelenen fark, çoğunlukla değişen işaret sayısı. Hedefleri karıştırılmış aynı ağ da sınanır.
- Basit karşılaştırmalar, tek ölçümde toplam fark sayısı ve tek bir işaretin son pencerede en çok kaç kere farklı çıktığı. Sabit sekizli pencereden başka 4, 8, 12, 16, 24 arasından geliştirme grubunda en iyi pencereyi seçen kural da yer alır.
- Ayrı 1.024 olumsuz geliştirme dizisinde herhangi bir zamanda yanlış alarm veren dizi oranı en fazla %5 olacak en gevşek eşik. Ayrı 1.024 kalıcı değişimle kurallar arasında seçim. Ana kayıp ilk doğru alarm adımı, erken yanlış alarm veya B sırasında kaçırma için 33. Düşük değer iyi. İlk alarmdan sonra ikinci şans yok. İlk 4, 8, 16 ve 32 adımda tespit, erken alarm, alarm gecikmesi, kaçırma ve geçici olayda yanlış yazma ayrı.
- Son sınamada her koşul sekiz başlangıçta 128'er akış. Ana koşul iki işaret değişimi ve %5 ölçüm hatası. Diğer büyüklükler ve yüksek hata genelleme denetimi. Eğitim sonrası eşikler değişmez. Bir ağın tek ölçümden iyi olması basit zamansal kuralı geçtiği anlamına gelmez.

## T06 · Yazma ve dönüş

İlk alarmda son sekiz gözlemin bit çoğunluğu yeni kayıt olur. Eşit bitte A korunur. Sonraki okumada son dört gözlemin toplam bit farkı en küçük kaydı seçer. Eşitlikte farklı kayıtlar için ret. Kayıt düzeyinde 64 bitin tamamı doğru olmalı. B'nin 16. ve 32. adımlarında, A tekrar başladıktan 1, 4, 8 ve 16 adım sonra tüm akışları puanla. En önemli çift başarı B'nin 32. ve geri gelen A'nın 8. adımındaki iki doğru. A'yı saklayan iki kayıt, üstüne yazan tek kayıt ve hiç yazmama karşılaştırılacak. Üstüne yazan kol da ilk alarmı aynı veriden alır. Saklanan iz baytları ve geçici sayaç maliyeti ayrılacak.

Gelecekten bilgi sızıntısı için eş başlangıçlarda ilk alarm özdeşliği doğrulanacak. Sonuç dosyası yeniden üretilecek. Gerçek ses, kamera, uzun dönem hafıza veya biyolojik işlev iddiası yoktur.
