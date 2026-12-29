# T07–08 · Yeniden nereye bakmalı?

**Ağ hangi bölgeye ikinci kez bakacağını öğrendi. Aynı duyargaya tekrar bakarak kalıcı bir duyarga kusurunu sahnedeki değişimden ayıramadı.** Kusurlu ve sağlam duyargalar aynı sahne noktasına yöneltilebildiğinde, ikinci ölçümü sağlam duyargaya taşımak hatalı alarmı 4.381’den 521’e düşürdü. Bu sonuç, iki sinyal kaynağını özellikle birbirine benzettiğimiz yapay deneye ait.

## T07 · Sekiz bölge, tek karar

BAG-0005’te bir bölgeyi saklamak başka bir sorunun ayrıntısını kaybettirebiliyordu. Bu kez ilk ölçümü gördükten sonra nereden yeni bilgi alacağımızı sınadık. İstenen yanıt sekiz bölgeden hangisinin kalıcı biçimde aydınlandığı veya karardığı. Hiçbir şey değişmediyse yanıt “değişim yok”. Başarı için hem bölge hem yön tutmalı.

- **Eski görüntü.** Sekiz tekdüze gri bölgenin her biri için 64 eski okumanın ortalaması bir bayta yuvarlandı. Toplam 512 ölçümden elde edilen 8 bayt yazılıp tekrar açıldı. Aynı referansı bütün yöntemler kullandı.
- **Yeni ölçüm.** Her bölgeden önce 8 örnek alındı. Seçilen tek bölgeden 16 yeni örnek veya sekiz bölgenin her birinden ikişer yeni örnek alındı. Eşit bütçeli kollar toplam 80 ölçüme erişiyor. Simülatör karşılaştırma için olası bütün ölçümleri önceden üretir. Seçici ilk 64 okumayı görür. Sonraki hesap yalnız seçilen ek ölçümleri okur. Modelin işlem süresi ve geçici belleği eşitlenmedi.
- **Sinyal.** Sahnelerin yarısında tek bölge kalıcı olarak 5 gri düzeyi değişti. Diğer yarısı değişmedi. 0–255 aralığındaki okumalara standart sapması 6 olan bağımsız normal gürültü eklendi. İlk taramada rastgele bir bölgenin iki ölçüsüne ayrıca aynı yönde 24 düzeylik geçici parazit eklendi. Parazit gerçek değişimin üstüne de gelebilir.
- **Öğrenme.** Her bölgede eski kayda göre mutlak ortalama fark, mutlak medyan, uçlardan ikişer gözlem atılmış mutlak ortalama, standart sapma, işaretlerin uzlaşması ve açıklık hesaplandı. Bu altı ölçüyü biz belirledik. Ortak 16 tanh birimi her bölgeye puan verdi. Eğitimde softmax dağılımından bir bölge çekildi. İkinci bakışın ortalama farkı mutlak 3 düzeye ulaştığında değişim önerildi. Ağ yalnız seçimin sonucunda doğru veya yanlış ödülü aldı. Doğru adres kendisine gösterilmedi. REINFORCE güncellemesinde taban 0,5 ve entropi katsayısı 0,02, Adam adımı 0,018 idi. Sınamada en yüksek puanlı adres seçildi.
- **Boyut.** 6 × 16 giriş ağırlığı, 16 sabit terim ve 16 çıkış ağırlığı 128 adet float32 olarak 512 bayta çevrilip tekrar açıldı. Bu, sekiz baytlık referansa ek ortak model maliyeti. Sınamada hesaplar float64. Sürüm bilgisi, yöntem başına karar eşiği, program ve işlem tamponları bu sayıya dahil değil.
- **Ayrım.** Sekiz başlangıcın her birinde 32.768 eğitim, 2.048 ayrı eşik ayarı ve 2.048 ayrı sınama sahnesi var. Her yöntemin eşiği ayarlama kümesindeki toplam doğruya göre 0–10 arasında 0,25 adımlarla seçildi. Eşitlikte büyük eşik alındı. Ana ağın eşikleri 3–3,5 arasında kaldı. Bütün zor koşullarda aynı eşikler korundu.

### Olağan koşul

İlk iki sayı değişmiş 8.192 sahne, yanlış alarm değişmemiş 8.192 sahne üzerinden. Toplam 16.384. “Adres” henüz değişim ilan edilmeden önce seçilen bölgedir. Eşit dağıtımda adres tüm 80 okumadan sonra belirlenir.

| Yöntem | Adres | Doğru adres ve yön | Yanlış alarm | Toplam doğru |
|---|---:|---:|---:|---:|
| Rastgele yer | 1.079 | 733 | 110 | 8.815 |
| Eğitim ödülleri karıştırılmış ağ | 1.829 | 1.444 | 156 | 9.480 |
| En büyük ortalama fark | 3.093 | 2.581 | 321 | 10.452 |
| En büyük medyan farkı | 4.315 | 3.651 | 435 | 11.408 |
| Kırpılmış ortalamayla seçim | 4.492 | 3.840 | 472 | 11.560 |
| Eşit dağıtım, 10 okumada kırpılmış ortalama | 5.266 | 3.245 | 1.305 | 10.132 |
| **Öğrenilmiş seçim** | **4.792** | **4.136** | **533** | **11.795** |
| Kırpılmış seçim ve iki bakışı birleştirme | 4.492 | 3.954 | 395 | 11.751 |
| Öğrenilmiş seçim ve iki bakışı birleştirme | 4.792 | 4.246 | 428 | 12.010 |
| Değişim varsa konumu verilen kontrol | 8.192 | 7.331 | 716 | 14.807 |
| İlk taramadan karar, 64 okuma | 4.492 | 2.067 | 1.113 | 9.146 |
| Ağın seçtiği ilk sekiz okumayı kopyalama, 64 okuma | 4.792 | 2.651 | 2.287 | 8.556 |

**Ana ağın toplam doğruluğu %71,99.** Gerçek değişimleri hem konum hem yön olarak bulma oranı %50,49. Ağ 3.811 değişimi kaçırdı, 245’ini başka adrese bağladı. Doğru adreste ters yön hatası görülmedi. Kopyalama kontrolünde ilk sekiz sayı ikişer kez kullanılıyor. Yeni kanıt gelmiyor.

Ağ, rastgele seçimi sekiz başlangıcın sekizinde en az 10 puan geçti. En iyi basit eşit bütçeli yöntemi sekizden altısında geçti. En güçlü basit yöntemle toplam fark yalnız 44 sahne, yani 0,27 yüzde puan. Aynı sahnelerde yalnız ağ 765, yalnız o kural 721 doğru karar verdi. Genel üstünlük çıkarımı için yetersiz.

**Ek karşılaştırma.** İlk dört merkezi okumayı yeni 16 okumaya katınca öğrenilmiş seçici 12.010, aynı birleştirmeyi yapan basit seçici 11.751 doğru verdi. Birleştirme kolları ilk plandaki ana adayın dışındadır.

## T08 · Aldatıcı koşullar

| Ana ağ | Değişimde doğru adres ve yön / 8.192 | Yanlış alarm / 8.192 | Toplam doğru / 16.384 |
|---|---:|---:|---:|
| Olağan, 5 düzey | 4.136 | 533 | 11.795 |
| Zayıf, 2 düzey | 480 | 533 | 8.139 |
| İlk bakış boyunca 5 düzeylik yanıltıcı değişim | 3.196 | 497 | 10.891 |

Zayıf koşulda toplam doğruluk %49,68. Sürekli “değişim yok” diyen yöntem %50 alır. Son satırda geçici parazit bir bölgenin ilk sekiz örneğinin tamamında var, ikinci bakışta yok. Burada ilk ölçümleri birleştiren basit yöntem 10.992 doğru yaptı.

### Aynı görüntü, iki ayrı neden

Değişim bulunan 8.192 sahnenin her biri için ikinci bir dünya kurduk. Sahnenin kendisi eski halinde kalıyor. Eski kayıt alındıktan sonra duyarganın aynı bölgesine tam aynı işarette 5 düzey hata ekleniyor. Aynı gürültüyü ve paraziti kullanarak her iki dünyada da ilk ve ikinci ölçümleri ayrı ayrı hesapladık. Sabit duyargada bütün okumalar ve kararlar birebir eşleşti. Ortak gözlemden hareket eden bir yöntem her çiftte en fazla bir doğru karar verebilir.

| İkinci bakışta duyarganın hatası | Kusurlu ama değişmemiş 8.192 sahnede yanlış alarm |
|---|---:|
| Aynı 5 düzey hatayla devam | 4.381 |
| 2 düzey kalıntı, sonradan eklenen hassasiyet kontrolü | 1.443 |
| Hatasız diğer duyarga | 521 |

Ana ağın gerçek değişimlerdeki 4.136 doğrusu aynı kaldı. İki dünya birlikte değerlendirildiğinde aynı duyargayla 7.947/16.384, hatasız diğer duyargayla 11.807/16.384 doğru çıktı. İkinci durumda aynı nesne noktasını başka bir duyargaya tam hizayla düşürebildiğimizi varsaydık. Ağ bu hareketi öğrenmedi. Yalnızca **nereden** ölçüm alınacağını öğrendi. Duyarga değişimini deneyci uyguladı. Referansın yenilenmesi ve hareketli sahneler sınanmadı.

## İnsan görmesiyle ilişki ve tekrar

[Najemnik ve Geisler (2005)](https://pubmed.ncbi.nlm.nih.gov/15772663/) insanlarda gürültülü arka plan içinde hedef ararken bakış seçimini ideal gözlemciyle karşılaştırdı. [Rucci ve arkadaşları (2007)](https://pubmed.ncbi.nlm.nih.gov/17568745/) sabit bakış sırasındaki küçük göz hareketlerinin gürültü içinde ince uzamsal desenlerin ayırt edilmesine katkısını ölçtü. Buradaki sekiz bölge ve kusurlu duyarga bir mühendislik sınamasıdır. Bu çalışmalar göz hareketlerinin bizim hata modelimizi düzelttiğini göstermiyor.

[Plan](PLAN.md) ilk çalıştırmadan önce yazıldı. İlk kod denetiminde eşit dağıtım kolunun ek ölçümlerden sonra yeni adres seçebildiğini hesaba katmayan eşitlik sınaması düzeltildi. Aynı duyarga kontrolü her kolda iki dünyanın gerçek örnek dizilerini denetliyor. Ek ikili karşılaştırmalar ve iki düzey kalıntı kontrolü ilk sayımlardan sonra eklendi. Önceki sayımlar korundu. Son iki çalıştırmada JSON dosyaları bayt bayt aynı çıktı. Python ve NumPy ile çevrimdışı çalışır.

Burada açıklanan deneyin tam tekrarı için BAG-0006 bağımsız kaydını kullanın.

[Sonuç dosyasında](sonuc.json) toplam sayımlar `totals`, başlangıçlar `runs`, eşlenmiş duyarga deneyi `twins`, sonradan eklenen kontrol `residual_offset_false` alanlarında.
