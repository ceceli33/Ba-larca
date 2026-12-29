# T06–T07 · Başka bir duyargaya sormak neyi çözdü?

**İlk duyarga 24 adım boyunca bozulduğunda üç bağımsız ölçüm, 1.022 yanlış kalıcı yazmayı sıfıra indirdi.** Dünyanın kendisinde aynı uzunlukta bir olay gerçekleştiğinde iki duyarga da olayı gördü. Bu kez erken yazma 1.021 hataya yol açtı. Onaylı adayı geçici olarak kullanıp kalıcı kaydı ertelemek hatayı bire indirdi. Olay 28 adıma uzayınca aynı yöntem 863 hataya çıktı.

[Ön plan](PLAN.md) · [Hesap](deney.py) · [Sayımlar](sonuc.json) · [Önceki alarm ağı](../kaynak/degisim/deney.py)

## Düzenek

Her koşul 1.024 yapay dizi. Başlangıçlar 70621–70628, her birinde 128 akış var. Aynı 64 bitlik A kaydı, değişecek iki bit, başlangıç ve rastgele hatalar farklı sürelerde ve bütün kollarda eşleşiyor. Her dizi 88 adım. İlk 16–31 ölçümden sonra iki bit değişiyor, olay bitince A dönüyor. Her işaret %5 olasılıkla bağımsız ters çevriliyor. Zor kontrolde bu oran %12. İkinci duyarganın rastgele ölçüm hataları ayrı, tohumu 70651. İki duyarga aynı anda aynı işaretleri ölçebiliyor. Gerçek bir cihaz kullanılmadı.

32 adım süren B'yi arşivlenmeye değer saydık. Daha kısa gerçek olayların ve her uzunluktaki duyarga kusurlarının kalıcılaştırılması bu görevde hata. Bu süre ölçütü bir deney tercihi. Ağın önünde ne kadar süreceği yazmıyor.

- **İlk alarm.** BAG-0006'nın eğitimden gelen 20 girdili, sekiz tanh birimli ağını aynı tohumlarla yeniden kurduk. Ağ geçmişteki 2.048 diziden 45.056 etiketli an gördü. Son 1, 2, 4, 8 ve 16 adımda A'dan sapmayı özetleyen girdilere bakıyor. Sabit eşiği 0,8785813684. Karşı alarm, herhangi bir bitin son sekiz ölçümde en az altı kez A'dan sapması. Her iki kola yalnız ilk alarm hakkı verildi.
- **Doğrulama.** Alarmdan 6, 7, 8 adım sonra üç kez ikinci duyargayı okuyabiliyoruz. Sekizinci adımda önceki sekiz ana okumanın bit çoğunluğunu alıyoruz. Eşit bitlerde A kalıyor. Aday A'dan farklıysa ve üç ek ölçümün toplam bit uzaklığı adaya daha küçükse onay veriyoruz. İkinci kaynakla görmemiz gereken bölgeyi deneyci belirledi. Ek okuma zamanı, onay, yazma ve bekleme kurallarını elle seçtik. Öğrenen bölüm ilk alarm.
- **Yazma.** Erken kol onayı alınca yazar. Gecikmeli kol alarmdan 24 adım sonra son dört ana ölçüm adayı A'ya tercih ederse yazar. Bu beklemenin bir sürümünde aday +8'den itibaren geçici olarak erişilebilir. Diğerinde onay kesinleşene kadar yalnız A okunabilir. İki sürümde kalıcı yazma kararları aynı.
- **Okuma.** A her zaman saklanır. Son dört ana ölçümün toplam bit uzaklığına göre erişilebilen en yakın kaydı seçiyoruz. Farklı iki kayıt eşit uzaklıktaysa yanıt vermiyoruz. Bütün 64 bit doğru olmalı. Gerçek olayın başlangıcı ve doğru cevap yalnız sonuçları puanlarken kullanılıyor.

## T06 · Duyarga kusuru

Aşağıdaki tabloda ilk alarmı ağ veriyor, onaylanan aday +8'de hemen yazılıyor. Kusur yalnızca ölçümü değiştiriyor. Her hücre 1.024 dizideki yanlış kalıcı kayıt sayısı.

| Onay yöntemi | 8 adım | 16 adım | 24 adım | 32 adım |
|---|---:|---:|---:|---:|
| Tek duyargayla onaysız yaz | 101 | 1.022 | 1.022 | 1.022 |
| İlk duyarganın üç ölçümünü kopyala | 14 | 1.017 | 1.018 | 1.018 |
| İkinci duyarga da aynı kusuru taşıyor | 1 | 1.020 | 1.021 | 1.021 |
| İkinci duyarga kusurdan bağımsız | 0 | 0 | 0 | 0 |

İki duyargada rastgele hata farklı olsa bile aynı sistematik kusur kalabiliyor. Bağımsız ve ortak kusurlu duyargalar aynı sayıda yeni ölçüm kullanıyor. Kopya kolu yeni bilgi almadan son üç ölçümü ikinci bir kuralla tartıyor. %12 rastgele hatada bağımsız ikinci duyargayla 24 adımlık kusurda altı yanlış erken kayıt kaldı.

## T07 · Geçici izin işlevi

Ana ağ, bağımsız ikinci duyarga, %5 hata. Gerçek B 32 adım sürüyor. A8, A döndükten sonraki sekizinci ölçüm. “Kalıcı çift” hem B32 hem A8'de doğru okuyan ve ayrıca B'yi değişim sürerken eksiksiz kalıcılaştıran diziler. Son sütun ayrı bir karşı denemede iki duyarganın da gördüğü 24 adımlık geçici olayın yanlış yazılması.

| Kullanım | B16 | B32 | A8 | B32 ve A8 | Kalıcı çift | 24 adımda yanlış yazma |
|---|---:|---:|---:|---:|---:|---:|
| +8'de kalıcı yaz | 1.019 | 1.019 | 1.023 | 1.019 | 1.019 | 1.021 |
| +24'e kadar adayı gösterme | 0 | 1.018 | 1.023 | 1.018 | 1.018 | 1 |
| +8'de geçici kullan, +24'te doğrula | 1.019 | 1.019 | 1.023 | 1.019 | 1.018 | 1 |

Doğru kalıcı yazma ortalama 12,98'den 28,98'inci ölçüme kaydı. A döndüğü anda ağ yalnız 4 doğru, 995 yanlış, 25 ret verdi. A kayıtlı olsa da son dört ölçümün üçü B döneminden kalıyordu. Geçici erişim yanlış kalıcı kaydı engellerken o sıradaki okumayı değiştirebilir. 24 adımlık olayın 16. adımında 1.020 dizi A'dan farklı yanıt verdi. O anda olay gerçekten sürüyordu. Bu sayı, kalıcı A'ya göre farklı cevapları gösterir.

**Basit kuralın gücü.** Tüm kollar +8’de geçici erişim ve +24’te kalıcı onay kullandı. Son sütun dışındaki ölçümler bağımsız duyargayla yapıldı. Her biri en fazla üç ek ölçüm kullandı.

| Hata | Alarm | B16 | B32 ve A8 | Kalıcı çift | Geçici olay 24, yanlış yazma | Ortak kusur 32, yanlış yazma |
|---|---|---:|---:|---:|---:|---:|
| %5 | Ağ | 1.019 | 1.019 | 1.018 | 1 | 1.020 |
| %5 | Sekizde altı | 1.019 | 1.018 | 1.018 | 0 | 1.021 |
| %12 | Ağ | 734 | 888 | 729 | 4 | 861 |
| %12 | Sekizde altı | 886 | 875 | 875 | 12 | 944 |

“Ortak kusur” sütununda ikinci duyarga da bozuk. %12 hatada ağla 888 çift doğru okumanın yalnız 729'u zamanında kalıcı kayıtla birlikte gerçekleşti. Geçici erişim, kalıcı kayıttaki zayıflığı gizleyebilir. Bu yüzden iki ölçütü ayırdık.

## Sonradan eklenen süre kontrolü

Ana sonuçlardan sonra beklemeyi değiştirmeden 28 ve 30 adımı da çalıştırdık. Ağ, +8'de geçici erişim, +24'te kalıcı onay ve %5 hata. 24, 28, 30 adımlık gerçek geçici olayları sırasıyla 1, 863 ve 1.014 kez yanlış yazdı. Yalnız ilk duyargadaki kusurda üç sürede de sıfır yanlış yazdı. Zamanı uzatmak yanıltma sınırını öteliyor. İki duyarganın da aynı kusuru 32 adım taşıdığı dünyada kararlar gerçek B ile birebir örtüştü. Bir başka ipucu olmadan bu ikisi ayrışmıyor.

## Maliyet ve denetim

Her akışta 88 ana ölçüm var. Tam 32 adımlık B'de ağ ve kural 1.024 dizide 3.072 ek ölçüm aldı. Değişimsiz ve %5 hatalı 1.024 dizide ağ 30, kural 3 ek ölçüm aldı. Tamamlanamayacak kadar geç alarmlarda yeni istek açılmıyor. Tek ve kopya kollarında ek ölçüm yok. A ve aday gerçek baytlara çevrilip açıldı, toplam 16 bayt. Ek üç okumanın ham bit karşılığı 24 bayt, ağ geçmişi 128 bayt ve ortak ağ 868 bayt float32 karşılığı. Simülatör, sayaçlar ve çalışma dizileri bu hesaba girmiyor.

Eş başlangıçlı gözlem, puan, kayıt ve karar denetimleri geçti. İlk sonuçlardan sonra 640 eşlenmiş dizi sürümünde adım adım yürütme ile toplu hesap karşılaştırıldı. Alarmdan türeyen geçici açılış, kayıt içeriği, kalıcı yazma anı ve ek ölçüm adetleri aynı çıktı. İlk plandaki sayımlar ek kontroller sonrası değişmedi. Son iki tam çalıştırmanın JSON dosyası bayt düzeyinde aynı. Python ve NumPy yeterli. Burada açıklanan deneyin tam tekrarı için BAG-0007 bağımsız kaydını kullanın.

JSON'da `kosul` altında hata yüzdesi, alarm (`ag`, `p8`), ortam (`olay_32`, `kusur_24` gibi), onay (`tek`, `kopya`, `bagimsiz`, `ortak`) ve yazma (`hemen`, `gecici`, `bekle`) yer alır. Okuma üçlüleri doğru, yanlış, ret sırasındadır.
