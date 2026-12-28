# T100 duyularında kaç bit yeterli?

**Aynı türden görüntülerin ayrıntılarını ayırmak için ilk adayım ölçü başına 4 bit.** İki bit, dört sınıfı birlikte doğru tahmin etmede bu örneklemde en yüksek oranı aldı. Ancak aynı sınıftaki 12 görüntü arasından eski görüntüyü bulma oranı 4 bitte %93,67 iken 2 bitte %49,13’e indi. Birlikte tutulan ses, bu kaybı gizleyebiliyor.

## Ölçüm

T100’den alınan iki özgün üreteç ile yeni sentetik örnekler oluşturdum. Her biri 64 × 64 RGB8 kare ve 16 kHz tek kanallı 4.000 PCM16 örneği içeriyor. İki ham dizinin toplamı 20.288 bayt. T100’ün 16 görüntü ve 20 ses özelliğini hesapladım. Kodları gerçekten baytlara paketleyip geri açtım. Her kayda 4 bayt zaman, 2 bayt akış kimliği, 1 bayt sürüm ve 1 bayt kod türü ekledim. Saat ve kimlik, sınıflama veya eşleştirme puanına girmedi.

Ayrı 8 başlangıçta 180’er etiketli örnekle özgün T100 yöntemine göre en yakın sınıf merkezlerini öğrendim. Her bit genişliğinde kalibrasyon verisini de aynı şekilde yuvarladım. 54 olası şekil, renk, görünür boyut ve ses türü birleşiminin her biri için 12 zorlu örnek sundum. Toplam 5.184 test çifti, bütün kodlar için aynı kaldı. İçeriğe göre düzenlenmiş bu eşleşmelerde görüntünün boyutu ile sesin yakınlık değişkeni ortaktır. Önceki AVUL ağırlıklarına dokunulmadı.

| Ölçü başına | Toplam bayt/kayıt | Şekil % | Renk % | Boyut % | Ses % | Dördü doğru % | Eskiyi yalnız görüntüden bulma % | Yalnız ses % | İkisi birlikte % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Float64 | 296 | 98,30 | 100,00 | 99,94 | 82,52 | 81,23 | 96,55 | 99,98 | 98,24 |
| Float32 | 152 | 98,30 | 100,00 | 99,94 | 82,52 | 81,23 | 96,55 | 99,98 | 98,24 |
| 8 bit | 44 | 98,30 | 100,00 | 99,94 | 82,56 | 81,27 | 96,53 | 100,00 | 98,24 |
| 4 bit | 26 | 98,26 | 100,00 | 99,94 | 82,75 | 81,46 | 93,67 | 99,86 | 98,24 |
| 2 bit | 17 | 98,15 | 100,00 | 99,36 | 85,51 | 83,80 | 49,13 | 91,04 | 96,51 |
| 1 bit | 13 | 98,38 | 100,00 | 99,36 | 82,87 | 81,25 | 46,71 | 71,25 | 92,35 |
| Yalnız sınıf | 9 | 98,30 | 100,00 | 99,94 | 82,52 | 81,23 | 9,03 | 14,32 | 15,06 |

Son üç sütunda aynı sahnenin ikinci ölçümünde kamera foton ve okuma gürültüsünü, mikrofonun ek gürültüsünü bağımsız olarak yeniden ürettim. Konum, ışık, nesne, ses kaynağı ve oda aynı kaldı. Her sorguda doğru kayıt, tamamı aynı dört sınıfa ait 12 aday arasında vardı. En küçük karesel uzaklıkta eşitlik çıkınca doğru aday eşitler arasındaysa eşit aday sayısının tersini puan olarak verdim. Şans %8,33. Yeni bir olayı reddetme, sahneyi başka açıdan tanıma ve bir duyudan öbürünü üretme bu testin dışında. Karşılaştırma amacıyla doğrudan ilk dijital kayda küçük gürültü eklediğim daha kolay denemenin sonuçları da JSON’daki `image_id`, `sound_id`, `pair_id` alanlarında bulunuyor. Tablodaki son sütunlar `read2_` ile başlıyor.

Yalnız sınıf seçeneğinde Float64 sınıflayıcısının dört tahminini bir bayta yazdım. Oradaki doğru sınıf oranı bu nedenle aynı. Bu kayıtta ayrı bir görüntünün veya sesin ayrıntıları kalmıyor. Yalnız sınıfla eski kaydı bulma oranının şansın üzerine çıkmasında, bazı örneklerin aynı biçimde yanlış sınıflandırılması etkili olabilir.

## Bellek hesabı

4 bit × 36 ölçü, 18 bayt veri ve 8 bayt başlıkla **26 bayt** yapar. 2.464 çiftin ham boyutu 49.989.632 bayttır. Hepsi kaydedilirse 64.064 bayt gerekir. Paylaşılan 92 adet Float64 sınıf merkezi değeri ayrıca 736 bayt tutar. Böylece 3.000 baytlık alana 87, 5.000 baytlık alana 164 kayıt sığar. Bu hesapta merkezler bir kez yer alır. Program, dizin, dosya sistemi, geçici RAM ve AVUL’un kalan katmanları dışarıdadır. Bütün zaman dilimlerini kaydetmek yerine hangisinin kalacağı ayrıca araştırılmalı. Özgün fotoğraf ve sesi geri kurmak mümkün değil.

## Tekrar

`BAG-0001` dizininde Python 3.12.16 ve NumPy 2.3.5 ile `python3 -B duyu/kodla.py` çalıştırın. Çıktı `duyu/tekrar.json` dosyasına yazılır. Betik, [görüntü üretecini](../kaynak/vision.py) ve [ses üretecini](../kaynak/hearing.py) kullanmadan önce içerik özetlerini doğrular. Özgün kaynaklar T100’ün `gorme100/vision.py`, `ses100/hearing.py` ve sınıf seçimi için `duyu100.py` kodudur. Ham kayıtlar diske yazılmadı. Deney telefonda ölçülmedi.
