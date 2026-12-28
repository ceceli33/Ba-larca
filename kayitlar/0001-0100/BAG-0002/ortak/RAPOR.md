# Ortak kod neyi koruyabildi?

## DK2-T06 · İki algı yolu ve yazı

Türkçede sıfırdan dokuza on sözcük seçtik. Her yazılı sözcüğün UTF-8 biçiminden SHA-256 ile 32 sabit işaret aldık. Bu işaretler sözcüklerin anlamlarını veya sayıların sırasını taşımaz. Yalnızca sabit, ayırt edilebilir hedefler sağlar. Sözlüğe yeni bir ifade eklemek, onu duyu ağlarına kendiliğinden öğretmez.

El yazısı ve konuşma için iki ayrı ağ kurduk. Her biri 64 gizli birim, tanh ve 32 çıkış kullanır. Açıkça verdiğimiz sınıf etiketleriyle örnekleri doğru Türkçe kelimenin koduna yaklaştırdık. Girişler el yazısında 64 piksel ölçüsü, seste 130 spektral ölçüdür. Kimlik, konuşmacı veya dosya adı ağa girmez. Eğitimde kosinüs puanlarından çapraz entropi ve Adam ile 28 tur güncelleme uyguladık. Modelin ağırlıklarını 8 bite indirip bayt dizisinden yeniden açtık. Ana değerlendirmede her çıkış bileşeni 4 bit aldı. En yüksek puanda eşitlik varsa yanıt verilmedi. Bir görsel dosya türü denetimi ilk başta ret etiketini kabul etmedi. Ret için −1 desteklendi ve kayan nokta eşitlikleri için puanlar 12 ondalığa yuvarlandı.

**Öğrenme sınırı.** Eşlemeler için aynı rakam etiketi verildi. Konuşma ve el yazısı farklı kaynaklardan ve farklı olaylardan geliyor. Bu görevde on seçenekten doğru kavramı seçiyoruz. Bir hareketin anlamını fotoğraftan keşfetme veya Türkçe konuşma tanıma ölçülmedi.

## DK2-T07 · Denetimler

Ana başlangıç 711. Her hücrede doğru seçim adedi veriliyor.

| Karar | Görüntü / 547 | Bilinen konuşmacı / 80 | Yeni konuşmacı / 100 |
|---|---:|---:|---:|
| 1 bit × 32 | 504 | 75 | 60 |
| 2 bit × 32 | 508 | 76 | 60 |
| 4 bit × 32 | 506 | 77 | 63 |
| 8 bit × 32 | 508 | 77 | 64 |
| 32 bit × 32 | 508 | 77 | 64 |
| Eğitim etiketlerini karıştırma | 75 | 10 | 9 |
| Ağsız, sınıf ortalamasına yakınlık | 472 | 73 | 74 |
| Karşı duyunun öğrenilmiş örnek ortalamasına eşleme | 507 | 76 | 65 |
| 32 bileşenin 8’ini yok sayma | 505 | 76 | 66 |
| 32 bileşenin 8’inin işaretini tersine çevirme | 426 | 63 | 40 |
| 32 bileşenin 16’sının işaretini tersine çevirme | 23 | 1 | 11 |

Aynı test örneklerinde beş eğitim başlangıcı kullanıldığında 4 bit ile el yazısında 504–508, bilinen konuşmacıda 75–78 ve yeni konuşmacıda 63–70 doğru seçim yapıldı. Bunlar beş farklı veri kümesi değildir. Yeni konuşmacılarda basit sınıf ortalaması her başlangıçtaki öğrenilmiş yöntemi geçti. İki yeni konuşmacının sonuçları 35/50 ve 28/50. Sözlü sayıdaki başarının tüm dillere veya konuşmacılara genellenmesi için kanıt yok.

Bir bileşeni eksik işaretlemek ile yanlış değeri güvenle kullanmak farklı sonuçlar verdi. Kayıp ve ters işaret denemeleri her örnekte aynı konumları seçti. İki bozulma da öğrenim sonrasında, kod üzerinde uygulandı. Bu deneme rastgele fiziksel bit arızası oranını ölçmüyor.

**Maliyet.** Ağ parametreleri görmede 6.240, seste 10.464. Paketlenmiş giriş normalleştirmesi, ağırlıklar, yanlılıklar ve ölçekler sırasıyla 7.052 ve 11.804 bayt. On adet ikili sözcük kodu ek 40 baytla gösterilebilir. 16 baytlık duyu izi, 2 baytlık ifade kaydı ve 160 baytlık odak deneyi ayrı ölçümlerdir. Bunların tamamının tek 16 bayt içinde çalıştığını göstermedik. Örnek olay zamanları, kaynak kimlikleri, görüntü çözücü, işletim sistemi ve çalışma RAM’i bu sayıların dışındadır. Tek bir onlu sınıfı dört bitle isimlendirmek mümkündür. 32 bileşenli vektör, adaylar arasındaki benzerliğin de tutulabildiği bir deneydir.

## DK2-T10 · “Oraya gideceğim”

Kapalı dünyada tabelalar ve sesle söylenen İngilizce rakamlar yapay duraklara atandı. 1 park, 2 okul, 3 iskele, 4 istasyon. Bu ilişkiyi biz verdik. Türkçe metin çözümleyici “Oraya gideceğim” ve “Oraya gitmeyeceğim” ifadelerini okur. Kodun görsel işaret ve önceki söz alanlarına, tanınan durağın adı yazılır. Duyu türü ayrıca deney kolundan bilinir. İki bayt tek başına özgün işitsel kanıtı taşımaz.

Her sınıfta ilk on görsel ve ilk on yeni konuşmacı kaydı kullanıldı. Görsel ve ses bilgisini eşlemek için gerçek etiket kullanıldı. Girdi tahminleri doğru veya yanlış diye önceden seçilmedi.

| İpucu | Doğru | Yanlış | Hedef belirsiz |
|---|---:|---:|---:|
| El yazısı | 36 | 0 | 4 |
| Ses | 26 | 3 | 11 |
| İkisi de aynı hedefi söylemeli | 25 | 0 | 15 |
| Önceden kayıt yok, ipucu yok | 0 | 0 | 40 |
| İkisi de aynı yanlış durağa kaydırıldı | 0 | 25 | 15 |

Ayrı duraklardan iki ipucu yan yana getirilince 40 çiftin ikisi yanlış biçimde aynı hedefi destekledi. Birbirini doğrular görünen iki kaynak da aynı nedenle yanılabilir.

Önce görsel ipucuyla kaydedip sonra yeni görüntü ve ses olmadan verilen adresteki iki baytı açtığımızda 36 doğru hedef ve 4 belirsizlik korundu. Sesle yazılmış kayıtta üç yanlış da geri geldi. Her iki kolda 40 olumlu ve 40 olumsuz cümlenin kişi, yön, zaman ve olumsuzluğu geri açıldı. Adres verilmesinden bağımsız olay arama deneyini ayrıca DK2-T08’de yaptık. Görüntü canlandırma, konuşma üretimi ve bağımsız düşünme bu deneyin dışında kaldı.

## Veri ve yöntem kaynakları

- El yazıları, E. Alpaydın ve C. Kaynak’ın [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) verisinin [scikit-learn kopyası](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html). Bu deney kendi alt bölmesini kullanır. Eğitim ve sınamada aynı yazarın hiç yer almadığı gösterilmedi.
- Sesler [Free Spoken Digit Dataset v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) çalışmasından. Kaynak ve türetilmiş ölçüm tablosu için [veri notu](VERI.md).
- Benzerlik yoluyla eşleme için [Radford vd., 2021](https://proceedings.mlr.press/v139/radford21a.html) ve [Girdhar vd., 2023](https://openaccess.thecvf.com/content/CVPR2023/html/Girdhar_ImageBind_One_Embedding_Space_To_Bind_Them_All_CVPR_2023_paper.html). Bu çalışmalardaki büyük modelleri kullanmadık. Buradaki sayımlar kendi küçük deneyimize aittir.
