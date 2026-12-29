# BAG-0005 · Veriler, ayrımlar ve atıflar

## Ses tabloları

İngilizce rakam kayıtları [Jakobovski ve Free Spoken Digit Dataset katkıcılarının v1.0.10 sürümünden](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) alındı. Özgün kayıtlar ve dönüştürülerek oluşturulan [fsdd4.csv](fsdd4.csv), [ek.csv](ek.csv) ve yerel olarak üretilen `yeni.csv` tabloları [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) koşullarına tabidir. Yazılımın lisansı bu üç tablonun lisansını değiştirmez.

Aşağıdaki ayrım T01 ve T08–T10 için geçerli. “Eski” o grupta arşive yazılan örneği, “yeni” aynı rakamın arşive alınmayan başka bir söylenişini belirtir. Bunlar bir araştırma serisinin ilk kez karşılaştığı kayıt anlamına gelmez. Eğitimden sonraki her grupta 80 arşivlik ve 80 arşiv dışı örnek bulunur.

| Grup | Tablo | Konuşmacılar | Rakam ve kişi başına kayıt numaraları | Özgün ses | Tablo satırı |
|---|---|---|---|---:|---:|
| Ana ağ eğitimi, `train` | fsdd4.csv | jackson, nicolas, theo, george | 5, 6, 7, 10 | 160 | 160 |
| Hata öğrenimi, `dev` | fsdd4.csv | Aynı dört kişi | 0–1 eski, 8–9 yeni | 160 | 480 |
| Hata öğrenimi, `test` | fsdd4.csv | lucas, yweweler | 15–18 eski, 19–22 yeni | 160 | 1.440 |
| Eşik seçimi, `verify` | ek.csv | Aynı iki kişi | 23–26 eski, 27–30 yeni | 160 | 1.440 |
| Son sınama, `last` | yeni.csv | Aynı iki kişi | 31–34 eski, 35–38 yeni | 160 | 1.440 |

Toplam 800 özgün ses ve 4.960 özellik satırı var. BAG-0004'ün ilk iki dosyası aynen korundu. O seride `test` ve `verify` olarak değerlendirilen örnekler burada sırasıyla hata öğrenimine ve eşik seçimine ayrıldı. Son 160 kaydın temiz PCM baytlarına ait SHA-256 özetlerinin hiçbiri BAG-0003'teki 560 veya BAG-0004'teki 640 özgün sesin özetleri arasında yok. BAG-0003 ile ortak 320 kayıt yalnız `train` ve `dev` gruplarında. Bu denetim ses dosyasının aynı örnek dizisini tekrar içerip içermediğini gösterir. Son sınamadaki iki konuşmacı önceki serilerde ve hata öğreniminde yer aldı. Yeni kayıtlar yeni kişiler anlamına gelmez.

## Ses ölçüleri nasıl üretildi?

Tek kanallı 8 kHz, 16 bit PCM verisini 25 ms pencere ve 10 ms adımla 24 mel bandında işledik. Enerji terimi dışındaki 13 kepstrum katsayısının sekiz zaman aralığındaki değerlerini ve genel ortalamalarıyla standart sapmalarını aldık. Her satır grup, arşiv durumu, kaynak dosya adı, temiz PCM özeti, koşul, tekrar numarası ve beş ondalık basamak duyarlılığında 130 ölçü içerir. Ham sesler pakette yoktur. Açık kaynaktaki konuşmacı adları dosya adlarında korunur. Tablolar anonim değildir.

Eğitimde temiz ölçüler var. Diğer gruplarda her özgün sesin temiz satırına ek olarak 30 dB ve 15 dB koşulları üretildi. `dev` için bir, diğerleri için dört tekrar kullanıldı. Her tekrarda aynı beyaz gürültü iki ayrı düzeye ölçeklenip sinyale eklendi. Hedef sinyal/gürültü oranları tamsayıya yuvarlama ve PCM aralığına kırpmadan önce ayarlandı. Aynı sesin farklı satırları bağımsız kayıt sayılmaz.

Pakette ilk iki CSV bulunur. [Tekrar betiği](../tekrarla.py), [listedeki 160 WAV](../fsdd_kaynak.csv) dosyasını kullanarak son tabloyu geçici çalışma dizininde yeniden üretir. Tüm grupların özgün WAV dosyalarını ayrıca edinmişseniz [hazirla.py](hazirla.py) ile bu dizinde de üç tabloyu üretebilirsiniz. Aşağıdaki komutlar WAV dosyalarının bu dizindeki `recordings` alt klasöründe olduğunu varsayar.

```sh
python3 -B hazirla.py yeniden.csv recordings
python3 -B hazirla.py ek_yeniden.csv recordings --ek
python3 -B hazirla.py son_yeniden.csv recordings --yeni
cmp fsdd4.csv yeniden.csv
cmp ek.csv ek_yeniden.csv
echo '7af6f1b474c0baee3b0eac0581d056b00ddd4ec5c4742d539182dbba331afa11  son_yeniden.csv' | sha256sum -c -
```

## El yazıları

8 × 8 piksel görüntüler [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) veri kümesinin [scikit-learn load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) sürümünden geliyor. Görüntüler bu pakette yeniden dağıtılmıyor.

**T01 ve T08–T10.** Önceki ana ağ için ilk 1.100 el yazısı kullanıldı. Sıfırdan başlayan satır numaralarıyla 1.100–1.449 arasındaki 350 yazıdan 160'ı `dev`, kalan 347 yazıdan ayrı ayrı 160'ı `test` ve 160'ı `verify` için seçildi. Bu dört gruptaki 1.580 görüntü birbirinden farklı. Geriye 190 + 27 = 217 yazı kalıyor. Son sınama için bu havuzdan rakam başına 16 olmak üzere 160 yazı ayrıldı. Seçilen 160 yazının 138’i ilk havuzdan, 22’si ikinci havuzdan geldi. Merkez deneyinde toplam 1.740 ayrı görüntü kullanıldı, 57 yazı kullanılmadı. Her rakamın sekiz görüntüsü arşivde, sekizi arşiv dışındadır. İngilizce sesler ve el yazıları aynı rakam içinde yapay olarak eşleştirildi. Kayıtlar doğal olarak aynı anda gözlenmiş bir olay oluşturmaz. Görüntüye eklenen gürültünün standart sapması olağan koşulda 1, zor koşulda 3 parlaklık düzeyidir.

**T02–T03.** [Hata tahmini](../hata/PLAN.md) aynı el yazısı veri kümesini kendi düzeninde kullanır. İlk 900 yazı sınıflandırıcı eğitimi, sonraki 450 geçmiş hata öğrenimi, sonraki 180 eşik seçimi, son 267 sınama içindir. Ses tablosu kullanılmaz. Bu ayrım merkez deneyinden bağımsız kuruldu. Merkezin son 160 yazısının 100’ü burada geçmiş hata öğreniminde, 43’ü eşik grubunda, 17’si sınamada yer alır. Deneyler model veya geri bildirim paylaşmaz. Sonuçları ayrı katılımcı gruplarından elde edilmiş gibi toplamak uygun olmaz. T04–T05 ve T06–T07 kendi yapay düzeneklerini kullanır.

UCI veri atfı — E. Alpaydin ve C. Kaynak (1998), *Optical Recognition of Handwritten Digits*. [DOI](https://doi.org/10.24432/C50P49) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
