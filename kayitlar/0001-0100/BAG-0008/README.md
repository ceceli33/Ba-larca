# Bağlarca • BAG-0008
29 Aralık 2026 · 10 tur, üç uzman ajan, ortak ses ağı ve ek denetimler · CPU

[Plan](PLAN.md) · [Veri ve lisans](veri/VERI.md)

**Bir sesin arşivdeki kaydını, ses seviyesi ve başlangıç zamanı değişse de bulmak.** Önceki +2 dB kırılmasında doğru ilk adayı bulup reddetmek temel sorundu. 47 profilli düzeltme bu eski koşulu düzeltti. Yeni dalgalar ve başka konuşmacılarda 8×8 enerji yöntemi hedefi kaçırdı. Sonradan eklenen 16 bantlı frekans izi, alt frekansları daha dar böldüğümüzde ayrılmış grupta 203/240 eski sorguyu doğru kabul etti ve 240 yeni sorgunun 3'ünü eskilerle karıştırdı. Yanlış adrese giden eski sorgu yoktu. 37 eski sorguyu reddetti. Toplam 440/480. Arşive alınan söyleyişler değişince 445/480. Bu sonuçlar aynı ses kayıtlarının üç farklı parazit altındaki tekrarlarıdır. Ağ rakamın anlamını öğrenmedi.

**Önemli sınır.** Kaydı yeniden örnekleyip %1 uzattığımız ve perdesini de değiştirdiğimizde doğru eski kabulü 1/240 oldu. Ek arama bunu 179'a çıkardı ancak 18 yanlış yeniye yol açtı. Bu arama varsayılan öğrenciye dahil edilmedi.

## Deneyi yeniden çalıştırma

Bu klasördeki [tekrar betiği](tekrarla.py), gereken önceki ağları da yeniden eğitir. Başka bir Bağlarca sürümü indirmeniz gerekmez. Deney ortamı Linux, Python 3.12.16, NumPy 2.3.5 ve SciPy 1.17.0. GPU ve mikrofon kullanılmaz.

```sh
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py --is 2
```

[Free Spoken Digit Dataset v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) kayıtları ilk çalıştırmada otomatik indirilip yerel önbellekte tutulur. Özgün sesler elinizdeyse klasör yolunu belirterek çevrimdışı çalıştırabilirsiniz.

```sh
FSDD_RECORDINGS=/yol/recordings python3 -B tekrarla.py --is 1
```

Betik geçici bir çalışma kopyasında 14 ölçüm tablosu ve 6 model dosyası üretir. [Ölçüm özetleri](olcum_ozetleri.json) her dizinin adını, sayı türünü, boyutlarını ve değerlerini kapsar. Model baytlarının SHA-256 özetleriyle birlikte doğrulanırlar. BAG-0008 için 10 JSON çıktısı kayıtlı dosyalarla bayt düzeyinde karşılaştırılır. Önceki sürümlerden bu deneyde gereken adımlar da çalışır. Kurulu matematik kitaplıkları ve işlemci mimarisi son basamakları etkileyebilir.

`--is 1` aynı anda tek işlem yürütür. `--hizli` ölçümleri ve modelleri üretip örnek okumaları kontrol ettikten sonra durur. Hazır ses, ölçüm dizisi veya eğitilmiş ağırlık dosyası dağıtılmaz. Alt dizinlerdeki deneyleri gerekli girdileriyle birlikte başlatan giriş noktası `tekrarla.py` dosyasıdır. Doğrulamaların çalışması için Python’u `-O` seçeneği olmadan kullanın.

Örnek okumalarda dar alt bantlı model ayrılan grupta 440/480, ters arşivde 445/480 doğru karar verdi. Galeride ses başına 16 bayt, geçici sorguda 4.096 bayt kullanılır. Her frekans modelinde ağırlıklar, ölçekler ve eşik toplam 1.552 bayttır.

| İnceleme | İçerik |
|---|---|
| [Kaynak](onceki/README.md) | BAG-0007 ve BAG-0006 kaynakları kullanıldı. T01 ana 473 ve ters 469 doğrulandı. |
| [Seviye](seviye/RAPOR.md) | T02–03. Doğru adresin neden reddedildiği. Önceki 16 baytlık kodla düzey ve eğim kontrolü. |
| [Akış](akis/RAPOR.md) | T04–05. Sonraki olayları görmeden ek ölçüm istemek. |
| [Yapay bellek](bellek/RAPOR.md) | T06–07. Eskiye dönüş ve kalıcı yazma. Ses deneyinin dışında. |
| [Ortak ses ağı](ortak/RAPOR.md) | T08–10. Dalga üzerinde kayma, göreli seviye, 13 konum, eğitim ve eşik ayrımı. |
| [Belirgin frekanslar](tepe/RAPOR.md) | Eşit ve değişken genişlikli aralıklar, ek 160 kayıt, hız ve kesme kontrolleri. |
| [Sayımlar](tepe/sonuc.json) | hold ayrılan grup, first ilk grup. main ana galeri, reverse ters galeri. narrow → neural → noise 203 doğru kabulün bulunduğu satırdır. |
| [Hız araması](tepe/hiz.json) | Ek taramanın değişen ve değişmeyen seslerde bedeli. |

Hiçbir dalgalı ses kaydı veya erişim anahtarı arşive eklenmedi. Frekans ve enerji ölçüleri kamusal veriden türetildi. İnsan sesine ait türetilmiş değerler için anonimlik garantisi verilmez. Veri koşulları ve kaynak dizini [veri notunda](veri/VERI.md).
