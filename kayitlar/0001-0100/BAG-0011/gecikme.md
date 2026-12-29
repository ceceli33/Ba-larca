# T05–T06 · Hangi sonuç hangi eylemden geldi?

Ana kümede **921 anının 55’inde eylem aslında işe yaramıyor**. Diğer 866 anıda etki bilgisi doğru. Üçünün içeriği ayrıca hatalı. Bu deney yalnız etki alanını sınar. Anı silinmez, 64 bitlik içerik sabit kalır. Dolayısıyla bu sayımlar tam anı onarımıyla toplanamaz.

## T05 · Sıranın bozulması

Her kayıt için sekizer eylemden iki dizi ürettik. Her dizide tüm kayıtların eylemleri karışık sırayla birer adım arayla gönderildi. İkinci dizi, ilkinin tüm sonuçları veya süre sonları beklendikten sonra başladı. Her eylem için rastgele seçilen yön ile işareti geri çevrilmiş ham değer kanala verildi. Alıcı, sonucu eşleştirdiği eylemin yönüyle yeniden çarptı. Yanlış eşleme işareti de bozabilir.

Ayrı ayar kümesindeki 2.608 etkili anının iki dizisinde en düşük %5’lik ortalama eşik olarak alındı. Dört ile sekiz gözlem için eşikler ayrı hesaplandı. Tam sekiz yanıtta eşik 0,5963. İki dizi de kendi eşiğinin altında ve her birinde en az dört yanıt varsa etki bilgisi “işe yaramıyor” olarak güncellendi. Yetersiz kanıtta kayıt korundu. Her durumda 16 deneme yapıldı. Eylem maliyetinden tasarruf eden bir yöntem sınanmadı.

| Teslim biçimi | Doğru bağlantı / 14.736 | Düzelen etki / 55 | Bozulan etki / 866 | Son hata |
|---|---:|---:|---:|---:|
| Sabit 4 adım, sırayla | 14.736 | 44 | 3 | 14 |
| 1–31 adım, sırayla | 530 | 45 | 696 | 706 |
| 1–31 adım, beklenen 16 adıma en yakın | 512 | 48 | 707 | 714 |
| 1–31 adım, tek aday varsa | 0 | 0 | 0 | 55 |
| 1–31 adım, tek kullanımlık kimlikle | 14.736 | 44 | 3 | 14 |

Her isteğin rastgele ve dizi içinde tekil bir numarası var. Çevrenin bu numarayı yanıtla birlikte iletebildiğini varsayıyoruz. Bir istek bir kez kapanıyor. Bir yanıtın geldiği anda yalnız o ana kadar gönderilmiş, süresi dolmamış ve açık istekler eşleşebiliyor. Geri gelen numara, yanıtın yararlı olup olmadığını göstermiyor. Bir sonucun nedenini ağın tek başına öğrendiği çıkarılamaz. 

## T06 · Kaybolan, tekrar gelen ve yanlış adrese giden sonuçlar

| Kimlikli akış | Doğru bağ | Yanlış bağ | Yeterli veri / 921 | Düzelen | Bozulan | Son hata |
|---|---:|---:|---:|---:|---:|---:|
| 4.346 ek kopya | 14.736 | 0 | 921 | 44 | 3 | 14 |
| %25 kayıp olasılığı | 10.971 | 0 | 874 | 38 | 3 | 20 |
| Kayıp ve kopya | 10.971 | 0 | 874 | 38 | 3 | 20 |
| En çok 12 adım bekle | 5.690 | 0 | 133 | 4 | 0 | 51 |
| Kayıp, kopya ve 12 adım | 4.192 | 0 | 34 | 0 | 0 | 55 |
| Yaklaşık %20 kimlik karışması | 11.788 | 2.870 | 921 | 46 | 51 | 60 |

Aksi belirtilmedikçe bekleme sınırı 31 adım. Kopya koşulunda her ulaşan sonucun %30 olasılıkla 1–12 adım sonra bir kopyası yollandı. Kimlik bozulmasında her on isteğin ilk iki yanıt numarası değiş tokuş edildi. Ulaşmayan, geç gelen veya kapalı isteğe ait sonuçlar yeni kanıt sayılmadı. Farklı bir açık isteğin numarasıyla ulaşan yanıt alıcıyı yanıltabiliyor. Aynı yanlış ölçümün yeni bir numarayla yeniden üretilmesi bu kopya kontrolünün dışında kalır.

Ek BAG-0010 kümesinde 67 etki hatasının 60’ı düzeldi, 3 doğru etki bozuldu. Ayrı kör kümede 59 hatanın 45’i düzeldi, 4 doğru etki bozuldu. Numara karışması durumunda düzelen ve bozulan sayıları sırasıyla 60 ve 56, kör kümede 50 ve 66 oldu. Bu benzetim, doğru eşlemenin güçlü etkisini gösteriyor. Gerçek ortamda kimlik sağlanıp sağlanamayacağı açık bir araştırma konusu.

## Yeniden çalıştırma

Paket kökünde `python -B gecikme.py` çağrısı `out/gecikme.json` dosyasını oluşturur. Her kümede kanal ve gözlem tohumları ayrı, koşulların temel çekilişleri ortaktır. Kaynak konumu ve gerçek etki etiketleri karar işlevine verilmez. Denetimlerde 810 küçük kimlikli aktarım, aynı geçmişte aynı karar, süre sınırı, kayıp, yinelenen ve bilinmeyen numaralar sınandı. Bağımsız tekrar aynı JSON baytlarını üretti.
