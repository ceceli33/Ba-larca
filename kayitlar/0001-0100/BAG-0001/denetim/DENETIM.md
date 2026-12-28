# Eski pilotun bağımsız denetimi

**Sonuç.** Eski pilotun beş sınaması yeniden üretildi. Aynı olayın arka plan gürültüsünü değiştirince tekil olayı tanıma oranı ciddi biçimde düştü. Ses için küçük bir ikili iz denemesi, dalga zamanlamasının da ayrıca sınanması gerektiğini gösterdi. Bunlar bağımsız CPU kontrolleri. AVUL öğrencilerine ağırlık yazılmadı.

## Önceki deney

[Beş pilot testi](../kaynak/pilot/dogrula.py) ilk dört deneyde toplam sayımları, zaman deneyinde ayrıntı ve ayarları karşılaştırır. Python 3.12.16 ve NumPy 2.3.5 ile ilk dört deneyin toplamları ve zaman deneyinin tüm JSON içeriği eşleşti. İlk dört deneyin hızı ve her ara katsayısı karşılaştırılmadı.

[Olay belleği deneyi](../kaynak/pilot/piksel/ani.py), 8 tohumun her birinde 32 ayrı belleğe 16'şar olay yazıyor. Bir bellekte dört türden dörder örnek var. Her yöntem ve yönde 4.096 eski sorgu ile 4.096 yeni sorgu sınanıyor. Sıralama karışık. Eşik, her tohum ve yöntem için ayrı 512 yeni geliştirme sorgusunun en yüksek 26. benzerliği. Yalnız eşiği aşanlar kabul ediliyor. Hedef en fazla 25/512 yanlış kabul. Bu sınır sınamada garanti edilmiyor. Aynı bellekteki sorgular birbirinden bağımsız sayılmamalı.

İlk iki yöntem bir olay için iki ayrı sekizli float64 vektör saklıyor. Bir olayın sayısal verisi 128 bayt, 16 olaylık bankanın verisi 2.048 bayt. Tam yöntem 144 parlaklık bileşeni ve 16 ses bandı ile 1.280 bayt/olay tutuyor. Asıl girdi 12 × 12 tek kanallı kare ve 1.024 adet 16 bit örnek ile 2.192 bayt. Tam özellik yöntemi de ses dalgasını saklamıyor. Yalnız olay dizilerini saydık. Öğrenilmiş iki kodlayıcının 2.848 float64 katsayısı 22.784 bayt, sabit izdüşüm matrisleri 1.280 float64 ile 10.240 bayt daha tutuyor. Öğrenilmiş tek bağ matrisi de bellekte tutulursa 512 bayt ekleniyor. Olay sorgusunda bağ kullanılmıyor. Ara diziler, kütüphaneler, indeksler ve süreç belleği ayrıca ölçülmeli.

## Arka planı değiştirince

Üreteç olaya önce gürültü ekliyor. Eski sınama kayıtta ve sorguda bu ilk gürültünün aynısını taşıyor. İkinci bir gürültü her ölçümde bağımsız ekleniyor. Bu yöntem bir sayısal kaydı sonradan tanımayı ölçmek için anlamlı. Başka koşullardaki algıyı ne ölçüde temsil ettiğini ayrıca sınadık.

`gurultu.py`, ilk ek gürültüyü de sorguda yeniden çekiyor. Pikselde 14 düzeylik, seste normalleştirilmiş kaynak üzerinde 0,72 standart sapmalı gürültü yenilendi. Kaynak dalgasının kendisi, çizgi, ölçek, kayıtlar, geliştirme örnekleri ve yeni sorgular aynı kaldı. Eski kod, dönen diğer duyu vektörünün hedefle eşitliğini sayıyor. Biz kayıt satırının kimliğini doğruladık. Bu ayrım, aynı kısa kodu paylaşabilecek iki olayda önemli. İlk ölçümde tüm eski sayımlar bu yolla da doğrulandı.

| Yöntem | Sorgu | İlk gürültü ortak | İlk gürültü de yenilendi | Yeni sorguda yanlış kabul |
|---|---|---:|---:|---:|
| Öğrenilmiş | Ses | %36,30 | %4,76 | %4,81 |
| Sabit izdüşüm | Ses | %72,85 | %8,52 | %5,74 |
| Tam özellik | Ses | %92,04 | %11,38 | %4,64 |
| Öğrenilmiş | Görüntü | %60,28 | %14,60 | %4,91 |
| Sabit izdüşüm | Görüntü | %73,24 | %11,96 | %5,62 |
| Tam özellik | Görüntü | %100,00 | %41,97 | %4,39 |

Doğru kabul paydasına reddedilen eski sorgular da giriyor. Örneğin tam özellikli ses kolunda ikinci koşulda 466 doğru, 127 yanlış ve 3.503 ret var. Reddetme kaldırılırsa 3.073/4.096 doğru. Kaybın önemli bölümü eşikten kaynaklanıyor. Eşik gevşetildiğinde yeni sorguların kabulü de değişir. Kayıp tek başına kapasite ölçüsü sayılmaz.

## Ek sınama · İki örneğin farkı bir bit olabilir mi?

`ikili.py` iki konumun değerlerini karşılaştırıp büyük olanı tek bitle kaydediyor. Konumlar her duyu için bir kez sözde rastgele seçiliyor. Bu denetimde her duyu için 128 karşılaştırmayı 16 bayta paketledik. Birleşik kayıt 32 bayt, 16 olay için 512 bayt. İki duyuya ait konumlar birlikte uint16 ile 1.024 bayt yer tutabilir. Deneme kodundaki int64 konum tablosu iki duyu aynı anda tutulursa 4.096 bayt eder. Eşikler, üst bilgiler ve hesaplama dizileri ayrıca gerekir. Bu betik çevrimdışı karşılaştırma amacıyla belirli bir anda tek duyu üzerinde çalışır. İki kodun aynı olay satırını paylaşacağı varsayılır.

Eski satırın bulunması için bit farkı sayısı kullanılıyor. Eşit puanda ilk satır seçiliyor. Üç hizalamalı okumada bir önceki, aynı ve bir sonraki konumun en iyi sonucu alınıyor. Eşik, ilgili arama kuralına göre geliştirme kümesinde yeniden hesaplanıyor. Kaymada uçtaki değer tekrar ediliyor. Bir örnek seste 62,5 mikrosaniye, görüntüde bir sütun.

| Girdi, yenilenen gürültü | Kayma yok | 1 örnek kayma | 4 örnek kayma | Yeni sorguya yanlış kabul, aynı sırada |
|---|---:|---:|---:|---|
| Ses, tek hizalama | %97,85 | %36,60 | %24,71 | %3,05 / %3,54 / %3,00 |
| Ses, üç hizalama | %97,78 | %97,34 | %48,66 | %4,27 / %4,17 / %3,61 |
| Görüntü, tek hizalama | %19,21 | %8,01 | %1,37 | %3,88 / %3,91 / %0,98 |
| Görüntü, üç hizalama | %13,06 | %11,33 | %1,10 | %4,15 / %4,08 / %1,05 |

Bu karşılaştırma aynı sayısal kaynak dalgasının ikinci ölçümüne dayanıyor. Sesin özgün zaman örüntüsü korunuyor. Aynı türden yeni bir ses, bağımsız mikrofon veya konuşma tanıma denenmedi. Bir satırı seçmek, kayıp görüntüyü ya da sesi yeniden üretmiyor. Ham dalgaya doğrudan erişen ikili yöntem, eski 16 bant ölçümünden farklı bilgi kullanıyor. Yararın yalnızca bit sayısından geldiği söylenemez. Üç hizalama daha çok hesap gerektiriyor. Tüm genişlikler ve sayımlar `ikili.json` içinde. Bu ek analiz, önceki sayımlar görüldükten sonra aynı tohumlarda yapıldı. Başka ortamlarda yeni, önceden ayrılmış test gerekiyor.

## Tekrar

Bu üç komut `BAG-0001` dizininde çalışır. İlk komut referansları geçici bir dizinde denetler. Sonraki iki komut yeni sayımları belirtilen dosyalara yazar.

```sh
python3 -B kaynak/pilot/dogrula.py
python3 -B denetim/gurultu.py gurultu_tekrar.json
python3 -B denetim/ikili.py ikili_tekrar.json
```

Kayıtlı sonuçlarla otomatik karşılaştırma için [ana doğrulama betiğini](../tekrarla.py) kullanın.
