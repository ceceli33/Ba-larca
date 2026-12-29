# T10 eki · Aynı sınırlar başka iki kişide işe yarıyor mu?

**Uçlarda gürültü varsa evet.** İki uç birlikte kirlenince doğru kayıt ilk sırada 42 yerine 80 kez geldi. Tek başına güven eşiği bu 80'in 71'ini onayladı, yanlış yeni kabulü yoktu. Konuşmanın ortasına yerleştirilen parazitte bu filtre tek bir doğru eski kabulü veremedi. Frekansları baştan kesmeden saklayıp sorgudaki zamansal değişime göre altı kanal okumak aynı 80 örnekte 47 doğru kabul verdi. Bir yeni sesi eski sandı.

[Ek plan](PLAN.md) · [Hesap](deney.py) · [Sayımlar](sonuc.json) · [Ek boyut kontrolü](boyut.json)

## Seçim ve sınırlar

İlk T02–04 ve T09 sonuçlarından sonra, aşağıdaki yeni 160 hedefin sayılarına bakmadan ek plan yazıldı. İki kişinin 23–30 grubunda seçilen eşikler kilitli. Bu kez o frekans ayarlamasında bulunmayan iki kişi, george ve nicolas, 39–46 kullanıldı. Bu isimler önceki projelerde bulunmuştu. 160 hedefin PCM özetleri BAG-0003/4/5 veya bu turun diğer ses gruplarıyla çakışmıyor. Konuşma karışımında arka plan sesleri önceki kaynaklardan. Her koşul 80 eski ve aynı kişilerden aynı rakamların farklı söylenişi olan 80 yeni kayıt. T02–04 gibi aynı 64 baytlık izler ve aynı filtreler.

**Okuma yöntemleri.** İç kanallar yaklaşık 250–3.000 Hz aralığındaki 11 kanaldır. Bir yöntemde dalga süzülür, diğerlerinde 16 kanalın tümü kayıtta tutulur. Zamansal okumada her frekansın sekiz zaman dilimindeki ortalaması kendi değerlerinden çıkarılır. Altı kanal yönteminde sorguda bu sekiz düzeyin varyansı en yüksek altı aralık seçilir. Sorgu ve adaylar bu aynı kanallarda yeniden ölçeklenir. Kural elde yazıldı. Gürültünün türü, doğru adres veya parazitin temiz örneği verilmez. Hızla değişen bir gürültü de seçilebilir.

Aşağıdaki her hücre **doğru ilk aday / doğru eski kabulü / yeniye yanlış kabul**. Üçüncü sayı küçüldükçe iyi. Güven, en yüksek kosinüs puanıdır. Eşik her yöntemde geliştirmedeki 13 koşulun her birinde en çok dört yanlış yeni kabulüne göre seçildi. Bu sınırın son grupta da tutulması garanti edilmedi.

| Okuma | Temiz | İki uç | Orta | Beyaz | İkinci konuşmacı |
|---|---:|---:|---:|---:|---:|
| Bütün kanallar | 80/80/2 | 42/0/0 | 14/0/0 | 46/0/0 | 43/0/0 |
| Dalga 180–3.000 Hz | 80/80/11 | 80/71/0 | 12/0/0 | 1/0/0 | 38/0/0 |
| İç 11 kanal | 80/80/6 | 80/79/6 | 6/0/0 | 33/0/0 | 33/0/0 |
| Zamansal, tümü | 80/80/2 | 79/12/0 | 69/0/0 | 31/0/0 | 38/0/0 |
| Zamansal, iç 11 | 80/80/2 | 80/74/2 | 45/0/0 | 30/0/0 | 32/0/0 |
| Zamansal, değişken 6 | 80/80/1 | 80/70/1 | 72/47/1 | 40/0/0 | 31/3/0 |

Parazit hedefle eşit güçte (0 dB). İç 11 kanalın iki uçta ilk gruptaki 80 doğru kabul, bir hata sonucu burada 79 doğru kabul ve altı hataya döndü. İki uçta çift sınır güçlü, temiz kayıtta ise 11 yeni sesi eski saydı. Tek başarı oranı bu iki durumu gizler. İlk iki adayın farkını kullanmak da genel çözüm getirmedi. Altılı yöntemin orta bantta 47 doğru ve bir hatası bu kez 28 doğru ve dört hataya döndü. Diğer koşullar ve +10 dB sonuçları dosyada. İki yöntemle aday hesapları ayrıca yeniden denetlendi.

## Sonuçlardan sonra eklenen kayıt alanı denetimi

[boyut.py](boyut.py) ile yalnız arşivdeki hassasiyeti değiştirdik. Sorgu aynı 64 bayt. Zamansal değişime göre altı kanal seçimi aynı. 16 baytlık kayıtta her hücre kanal ortalamasının üstünde veya altında diye bir bit kullanıldı. 32 baytta her kanalın standart sapmasına göre −0,8, 0, 0,8 sınırlarıyla iki bit ayrıldı. 64 bayt referansında dört bitlik düzeyler korundu. Kodlar baytlara çevrilip tekrar açıldı. Her sürümün eşiği aynı geliştirme kuralıyla yeniden seçildi. T09'un 16 baytlık düzeni farklıdır.

| Kayıt | Temiz | İki uç | Orta | Beyaz | İkinci konuşmacı |
|---|---:|---:|---:|---:|---:|
| 16 bayt | 69/1/1 | 67/1/2 | 67/0/1 | 29/0/0 | 16/0/0 |
| 32 bayt | 80/50/1 | 79/41/1 | 79/21/1 | 34/0/0 | 23/3/0 |
| 64 bayt | 80/80/1 | 80/70/1 | 72/47/1 | 40/0/0 | 31/3/0 |

Orta bantta 32 bayt ilk sıraya daha fazla doğru aday getirdi. Eşik sonrasında 64 bayt daha fazla doğru anı korudu. 16 baytın ilk sırada sıkça başarılı olduğu halde hemen hiçbir anıyı onaylayamaması temsille güven ölçüsünü birlikte sınamayı gerektiriyor. Bunlar aynı kayıtlar üzerindeki ek karşılaştırmalar. Bellek hesabı yalnız ses izini içeriyor. Evrensel bir alt sınır saptanmadı.
