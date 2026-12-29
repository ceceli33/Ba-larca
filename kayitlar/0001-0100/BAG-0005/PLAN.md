# Bağlarca BAG-0005 · On oturum

28 Aralık 2026. Yöntem notu. Dışarıda zaman damgalı bir ön kayıt değildir. T01 ve T08–10 yeni grubun sonuçlarını görmeden yazıldı. T02–07 için ayrı planlar ilgili klasörlerde. BAG-0004'ün sonuçları biliniyordu.

| Tur | Soru | Çalışma |
|---|---|---|
| T01 | 16 baytlık eski düzen birebir kurulabiliyor mu? Yeni grubun ortak hata düzeyi ne? | merkez |
| T02 | Bir tahmini yaparken güveni hata olasılığını yansıtıyor mu? | hata |
| T03 | Geçmişinde hangi tahminlerin yanlış çıktığını öğrenebiliyor mu? | hata |
| T04 | Eksik duyunun hangi bileşenleri çıkarılabilir? | duyu |
| T05 | İçeride üretilen bir yanıtı yeni kanıt sanırsa ne bozuluyor? | duyu |
| T06 | Önemli ayrıntıyı eşit alan içinde ödülden seçebiliyor mu? | dikkat |
| T07 | Yanıltıcı parlaklık veya görev değişiminde hangi bilgiyi kaybediyor? | dikkat |
| T08 | İki duyunun aynı olayı desteklemesini öğrenen bir işlem birimi hatayı fark edebiliyor mu? | merkez |
| T09 | Farklı kayıtlara konan iki bağı birleştirip daha önce doğrudan gösterilmeyen ilişkiyi kurabiliyor mu? | merkez |
| T10 | Sadece ses varken eksik görüntü izini getirmek ve en çok gerektiğinde gerçek görüntüye bakmak ne kazandırır? | merkez ve bağımsız denetim |

## T01 ve T08–10

BAG-0004 modelini 1.100 yazı ve 160 sesten tekrar eğit. Kod ve 16 baytlık galeri özetini eski kayıtla doğrula. Önceki deneydeki geliştirme ve ilk sınama gruplarını bu kez hata öğrenimi için kullan. Önceki son grupta eşik seç. Yeni sınamada FSDD lucas ile yweweler 31–38 numaralı 160 yeni İngilizce rakam sesi ve daha önceki üç gruptan ayrı 160 el yazısı kullan. Kimlikleri daha önce kullanılmış iki konuşmacı. Gerçek ses ve yazı, aynı rakam içinde yapay eşler. Önceki serilerin tümünde hiç kullanılmamış yazar iddiası yok. Her grupta on rakamın her birinden sekiz kayıtlı ve sekiz yeni örnek. Dört gürültü tekrarı. Normal koşulda 30 dB ve 1 piksel düzeyi standart sapma, zorda 15 dB ve 3. Bu dışarıda doğal olarak ölçülmüş ortam gürültüsü değildir.

T08. Her olayda ağın ilk adayı iki duyunun birim benzerlik puanları toplamının birincisi. Bu adaya güvenilirse doğru olayın seçilip seçilmeyeceğini önceden değerlendir. Doğru rakam, dosya adı, konuşmacı, eski/yeni bilgisi ve test cevabı giriş olamaz. İki ağın kavram güveni, birbirinden bağımsız en iyi iki adresin gücü, bunlara ek olarak hangi adayı ortak destekledikleri ve çapraz aday puanları ile aynı eğitim düzeninde kıyas. Aynı karşılaştırmanın dışarıdan hesaplanması ve geçmiş doğru-yanlış etiketinin karıştırılması zorunlu. Basit doğrusal kıyası ekle. Öğrenilen kararlar için ayarlama grubunda dört farklı olumsuz koşulun her birinde en çok %5 hatalı kabul sınırında en fazla eski doğru. Ana aday sekiz gizli birimli ağ. İlk hedef, normal koşulda 320'de en az 288 doğru eski adres ve dört olumsuz koşulun her birinde en fazla 16 yanlış kabul. Doğru kavram ayrıca raporlanır. Koşullar eşit ağırlıkta. Brier hatasını normal ve zor için ayrı ver. Zorda eşik yenilenmez.

T09. İlk oturumdan görüntü–ses izi, ayrı bir olaydan gürültülü ses–yer ilişkisi saklanır. Görüntü–yer doğrudan öğretilmez. Her yere eşit olasılık veren sekiz sembolik hedefi aynı rakam içinde karıştır. Yalnız kavram, tek adrese gitme, iki bağ üzerinden puanları birleştirme ve sahte bağ kontrolü. Kimlik ve satır sırasına güvenme. Ayrı ilişki tablosunun maliyetini göster. Dışarıdan aynı işlemi yapınca eşit çıkması sınanır. Başarı, işlemin belirli bir yerde yapılmasının zorunlu olduğunu göstermez.

T10. Sadece sesle eş yazının 56 işaretini getir. Adres doğruluğu, eşin işaretleri ve kayıt dışı sesi eski sanma ayrı. Ek bir deneyde 80 tanıdık ve 80 yabancı sesin en fazla dörtte birinde ek gerçek görüntü bilgisine erişim olsun. Yalnız ses, rastgele ek bakış, düşük fark, önceki hatalarından ek bilginin yararını tahmin eden ağ ve bütün görüntüleri gören kıyası. Ek bilginin getirisi eğitimde gerçek geri bildirimden tahmin edilsin. Bu deneyde dış bilgiye erişim ile iç tahmin ayrı. Ölçülen sonuçları görerek yeni yöntem eklenirse keşif diye ayrılmalı.
