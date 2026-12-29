# Bağlarca · BAG-0007 · Ağ ne zaman yeniden dinledi?

29 Aralık 2026 · CPU · 10 tur ve ek kontroller · 3 uzman ajan ve ortak öğrenci

**Ağ bu deneyde bir sesi eski sayma, reddetme ya da tekrar dinleme seçeneklerine birlikte puan verdi.** Eylem ağının ilk başlangıcında 240 eski sorgunun 236'sını doğru hatırladı. 240 yeni sorgunun 3'ünü tanıdık sandı. Eski sorgularda ayrıca 1 yanlış adres ve 3 ret var. Toplam 473/480. Ek ölçümsüz aynı ağ 471 doğru verdi. Bu sonradan eklenen öğrenci, ana deneyin ilk sonucu olan 238 doğru kabul ve 14 yanlış yeni kabulünden ayrı tutuldu. Sorgunun gücü 2 dB artırıldığında 236 doğru kabul 51'e indi.

[Ortak deney raporu](ortak/RAPOR.md) · [On tur](PLAN.md) · [Veri ve lisans](kaynak/veri/VERI.md)

## Deneyleri çalıştırma

Komutları bu belgenin bulunduğu BAG-0007 dizininde çalıştırın. Deneyler Linux üzerinde Python 3.12.16 ile CPU’da sınandı. İlk çalıştırmada betik FSDD v1.0.10 arşivini GitHub’dan indirir. Gereken 800 ses kaydının Git özetlerini doğrular ve bu açık kayıtları kullanıcı önbelleğinde tutar. Çevrimdışı kullanımda `FSDD_RECORDINGS` ortam değişkenine özgün WAV dosyalarının bulunduğu `recordings` dizininin tam yolunu verin. Bu değişken tanımlandığında eksik veya farklı dosya varsa işlem durur. Önceden eğitilmiş ağırlık dosyaları dağıtılmaz.

```sh
python3 -m pip install -r requirements.txt
python3 -B dinle.py
python3 -B dinle.py --butce 15
python3 -B tekrarla.py
python3 -B tekrarla.py --onceki
```

`dinle.py` üç ölçüm tablosunu geçici dizinde oluşturur ve öğrenci ile eylem ağlarını bellekte kurar. İlk örnek 120 ek ölçüme izin verir ve değişen kararları tek tek gösterir. `--butce` 0 ile 480 arasında bir üst sınırdır. Yalnızca olumlu katkı beklenen sorgulara ikinci ölçüm ayrılır. Kayıtlı sayısal ölçüler kullanılır, canlı mikrofon gerekmez. Öğrenci 3.216, eylem ağı 920, galeri 1.280 bayt tutar. Geçici hesap alanı ve sorgu verileri bu sayılara dahil değildir.

`tekrarla.py` tüm kaynakları geçici bir dizine kopyalar. Önce ölçümleri yeniden oluşturur. Ardından iki ağırlık dosyasını üretir ve bunların SHA-256 özetlerini kayıtlı değerlerle karşılaştırır. On JSON çıktısının baytlarını denetler ve geçici öğrenciyle dinleme kararlarını tekrar sınar. İşlem bitince geçici kopya silinir. `--onceki` seçeneği önce BAG-0006’nın yedi sayımını da tekrarlar. Düşük bellekte `--is 1` seçeneğini kullanabilirsiniz. Farklı işlemci veya matematik kitaplıkları son basamakları değiştirebilir. Doğrulamaların açık kalması için Python'u `-O` olmadan çalıştırın.

| Bölüm | Ne öğrendik? | İnceleme |
|---|---|---|
| T01 | BAG-0006'nın yedi sonuç dosyası yeniden üretildi. | [Korunan kaynak](kaynak/README.md) |
| T02–03 | Alt ve üst sınırı birlikte kaydırmak, 64 baytlık ayrı deneyde 284 doğru kabulü korurken yanlış yeniyi 22'den 15'e indirdi. İki parçaya bölme tutarlı bir katkı vermedi. | [Frekans](frekans/RAPOR.md) · [Aktarım](frekans/EK.md) |
| T04–05 | Eski izde yalnız eşik değişince 43, kod uyumunu öğrenince 158 doğru kabul elde edildi. | [Güven](karar/RAPOR.md) |
| T06–07 | Bağımsız duyarga ve gecikmeli yazma farklı hataları azalttı. İki duyargada görülen 28 adımlık olaya karşı başarısız. | [Yapay bellek](degisim/RAPOR.md) |
| T08–10 | Yeni iki bitlik kod ve hücre tahmini ilk adayı iyileştirdi. İlk güven eşiği yanlış kabul hedefini kaçırdı. | [Ortak deney](ortak/RAPOR.md) · [İkinci hesap](karar/denetim.json) |
| Ek | Eşik, eylem ve zaman hassasiyeti ayrıldı. | [Ek plan](ortak/EK_PLAN.md) · [Eylem](ortak/eylem.json) · [Dayanıklılık](ortak/saglamlik.json) |

Aynı kişinin aynı rakamı farklı söylemesi yeni kayıttır. Doğru cevap sesin tam olarak hangi kayda ait olduğu veya arşivde bulunmadığıdır. Anlam, konuşma üretimi ve yeni kelime öğrenme ölçülmedi. Kalıcı yazma ile ilgili tüm sonuçlar ayrı bir yapay deneyden gelir. Gerçek ses belleğinde otomatik yazma etkinleştirilmedi.

## Kaynak ve kullanım

BAG-0006’nın kodu, ölçüm betikleri ve sonuçları [kaynak](kaynak/README.md) dizinindedir. Özgün kayıtlar Jakobovski ve Free Spoken Digit Dataset katkıcılarından, [FSDD v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282). Ölçü tabloları, kaynak kayıtlar ve uyarlanmış ses verileri [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamında. Ham WAV yok. Bu sürümde mevcut ölçülerden yeniden kodlanan galeri, yapay bozulmalar ve eğitim yoluyla küçük parametre dosyaları üretildi. Kamusal özgün ses verileri dışındaki özel kayıtlar, bulut erişim bilgileri veya önceki özel model ağırlıkları bulunmuyor. Ayrıntılar [veri notunda](kaynak/veri/VERI.md). Bu paketteki çalışmayla proje kodu için yeni bir lisans belirlenmedi.
