# Bağlarca · BAG-0001 · Deney planı

Yerel ön plan, 28 Aralık 2026. AVUL T100 sonrasındaki teknoloji denemesi. AVUL ana serisinin kabul kararı değişmeyecek. Bu plan dışarıda zamana damgalı bir ön kayıt değildir. Üç yardımcı araştırmacı ve bir yürütücü. On oturum birer deney/denetim aşamasıdır.

01. Eski beş CPU ölçümünü doğrula. Kayıtta tek olay ve genel tür ayrımını denetle.
02. T100 görme ve işitme kodunda şekil, renk ve ses için küçük kodları karşılaştır.
03. Önceki bağımsız sinir ağı pilotunu, sabit izdüşümü, ayrıntı ve karma saklamayı aynı olaylarda tara. Doğru satır kimliği ve yeni olay reddi ayrı.
04. Alan dışı bir yaklaşımı eş değer saklama bütçesiyle karşılaştır.
05. Gerçek 50.000.000 bayt sentetik girişi akışta işle. Atlanmış giriş yok. 125 yarım saniyelik dilim, dilim başına bir RGB kare ve 8.000 PCM16 örneği. Görsel 24, işitsel 32 değer, 4 bayt sıra ve geçerlilik, 64 bayt başlık. Sabit dosya hedefi 4.096 bayt. Kayıt sonrası eski sinyali geri üretmek hedef dışı.
06. Bir, iki, üç, dört ve sekiz bit ile float32 referansı. Eşleme, reddetme ve tekil anı hatırlama. Yalnız sesten ve yalnız görüntüden doğru satır. Sonuçları karıştırılmış eşlemeyle karşılaştır.
07. Aydınlık, renk ve sesin zaman sırasının katkısı. Ek kaydırma, gürültü, benzer yeni olay ve tamamen eksik duyu. Duyuların eşleme zamanı veriliyor.
08. Günlük yazma hesabı. Dairesel belleğin üst sınırını hızlandırılmış bir gün boyunca sına. Aynı olayın tekrarını azaltırken kaç gerçek değişim kaçıyor?
09. Bütünlük, bozma ve yeniden açma, CPU ve çalışma belleği. Başlık, zaman, geçerlilik ve boş yuvalar sayılacak. Kullanıcı cihazı, enerji, işletim sistemi ve tamamı AVUL öğrencisi ölçülmeyecek.
10. Sabit 4 bit adayı önceki testteki eşiklerle, ayrı tohumlarla dene. Zor koşullar ayrıca raporlanacak. Aday her iki yön için doğru eski satır ≥ %80 ve görülmemiş olayın kabulü ≤ %5 ve kalıcı dosya ≤ 5.000 B ise standart simülasyon ölçütünü geçer. Zor koşul başarısı ayrı karar. Yalnız eski örnekler üzerinde zorunlu seçim yardımcı ölçüdür. Diskte 3–5 KB sınırı bir 50 MB giriş içindir. Hedef bütün günün tamamını tutmak değildir.

Ana akış kalibrasyonu 701–704, sınama 801–808, tekrar 901–908. Her akış bağımsız sentetik 125 olay içerir. Kalibrasyonda yeni sorguların en düşük uzaklığa sahip yaklaşık %2,5’lik dilimi, standart testte sonradan eşik seçimi yok. Başlangıç örnekleri ve yöntemleri birbirine eşleştir. Tohum bazlı sayı ve değişimi koru. Engelleyici bir hata bulunursa düzeltmeyi kaydet. 

## DK-T10 ek kontrolü (ana tekrar sonrasında eklendi)

İlk eşikte 801–808 ve 901–908 için görüntü doğruları 732 ve 729 iken en yakın kayıt 998 ve 998 kez doğruydu. İlk kararı değiştirmeden aynı dosya bütçesinde ikinci okuma kuralı incelenecek. En iyi ve ikinci en iyi ortalama karesel uzaklığın oranı, mutlak uzaklığın yerine geçecek. Eşitlikte yanıt yok. Geliştirme akışları 701–704 ve alt %2,5 eşiği yeniden kullanılacak. 1001–1008 ve 1101–1108 yeni tohum, 4 bit ana, 3 bit ek karşılaştırma. Standart ve zor koşulda %80 doğru, %5 yeni yanlış üst sınırı korunuyor. Farklı eski çiftlerden bağlanmış sorguda iki duyunun aynı adresi ayrı ayrı seçmesi gerekecek. Bu denetim ikinci araştırma adayıdır.

## Uygulama düzeltmesi ve DK-T10 içindeki ek sınır testi

Doğrudan eşiğin ilk deneyi float32 olarak korunuyor. Oranlı yöntemin geçici ilk koşusunda 1001–1006 için ekrana yazılan görsel isabetleri gördükten sonra denetim önerisiyle, farklı donanımlarda eşitliğin bozulmasını azaltmak için en yakın iki uzaklık tamsayı kare toplamından hesaplandı. Oran ve karar eşiği float32. Aynı tohumların tamamı bu kez tamsayı uzaklıkla yeniden hesaplanıyor. Son bağımsız kontrol 1201–1208, bu verilerde daha önce hiçbir ayar yapılmadı. Bu grupta 4 bit, 3 bit, özgün mutlak eşik karşılaştırması, fazladan zor yeni ve benzer fakat farklı örnekler, tam sessizlik ve düz görüntü, zaman kayması. Küçük değişimin yeni bir olay sayılması ayrı bir yapay dünya kuralıdır. Bu ölçüm ilk onayı değiştirmez.

### DK-T10 içindeki ek güvenlik deneyi

1201–1208’de yakın yeni görüntü ve sesi ayrı ayrı kabul etme %69,2 ve %67. Yeni bir AVUL turu açmadan, önceden yazılmış satırı korumak için değişim kontrolü denenecek. İlk oran eşiği değişmeyecek. Tek ipucu eski satırı yalnız okumaya yarar. Gördüğü ile duyduğu aynı kayda işaret etse bile güncelleme izni için dört bölgenin her biri ve dört ses diliminin her biri yakın olmalı. Yerel en büyük kare fark toplamı için sınır, ayrı 711–714 standart eski sorgulardaki %97,5 yüzdeliği. 1301–1308’de bağ kurulmuş 1.000 eski ve 1.000 farklı çift, eşlerden yalnız sesi veya görüntüyü değiştirme ile ikisini değiştirme ayrı sınanacak. Aynı dünyada hem gerçek hareketi hem gürültüyü ayırma garantisi yok. Yalnız izin sayısı ölçülecek. Dosya büyüklüğü değişmeden iki sınır boş başlık alanlarına sığabilir ama teslimdeki C okuyucu bu ek öneriyi içermez.
