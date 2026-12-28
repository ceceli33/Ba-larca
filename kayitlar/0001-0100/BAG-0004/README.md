# Bağlarca · BAG-0004 · Ortak dil ve olay belleği

28 Aralık 2026 · Derin Kod Araştırma Hattı · DK4-T01–DK4-T10 · R01 · `bag-0004-r01`

**Bir rakamın adını bilmek, o rakamı daha önce hangi el yazısı ve sesle gördüğümüzü tek başına söylemiyor.** 16 baytlık kayıtta başlığa 2, el yazısına 7, sese 7 bayt ayırdık. Arama sırasında iki duyunun ayrı ayrı aynı satırı bulmasını istedik. Gerçek el yazılarını ve İngilizce rakam seslerini aynı rakam içinde rastgele eşledik. Her rakamın sekiz ayrı kaydı var.

İkinci grupta 320 olağan sorguda 306 doğru adres bulundu. Bunların 291'inde saklanan kavram da doğruydu. Zor koşulda ortak doğru sayısı 76'ya düştü. Olağan koşulda iki ipucu da yeni olduğunda 12, yalnız ses yeniyken 36, yalnız görüntü yeniyken 32 hatalı kabul oldu. İlk grupta yeni adayın tamamen yeni çiftleri yanlış kabul sayısı 53'e çıktı. Her koşul 80 olayın dört tekrarını içeriyor.

**Karar.** Aday araştırmada tutuldu. Gürültü, kısmen yeni olaylar ve yanlış kabul sorunları nedeniyle kalıcı anı güncellemesi ve AVUL'a aktarım önerilmiyor. Sınama on Türkçe rakam adıyla sınırlı. Ham ses ve görüntü bu kayıtlardan geri üretilemiyor. Telefon performansı ölçülmedi.

[İlk plan](PLAN.md) · [T10 planı](T10_PLAN.md) · [Yöntem ve karşılaştırmalar](ortak/RAPOR.md) · [Veri kaynakları ve lisans](veri/VERI.md) · [Önceki kayıt](https://github.com/ceceli33/Ba-larca/releases/tag/bag-0003-r01)

## On oturum

| Tur | İş ve bulgu | İnceleme |
|---|---|---|
| 01 | QHM'nin gerçek nöronu, yedek yolu, onay koşulları ve AVUL köprüsü incelendi. | [QHM](qhm/RAPOR.md) |
| 02 | AVUL T90 ve T100 kaynakları, etkin seçiciler ve zaman kanıtı ayrıştırıldı. | [AVUL](avul/RAPOR.md) |
| 03 | İnsan tek hücre, fMRI, ECoG, lezyon ve uyarım bulguları karşılaştırıldı. | [Sinirbilim](sinir/RAPOR.md) |
| 04 | Bir kayda kavram ve iki duyu izi 4–32 baytla gerçekten yazıldı. | [Kod](ortak/deney.py) |
| 05 | İlk 16 baytlık katı sürüm 320 eski sorgudan 309’unu reddetti. | [İlk ölçüm](ortak/sonuc.json) |
| 06 | Aynı rakamın eşlerini döndürmekle doğru duyu eşine erişim bozuldu. | [Yöntem](ortak/RAPOR.md) |
| 07 | Geçici okuma ile kalıcı güncellemeyi ayırmanın faydası ve kaçırdığı değişimler ölçüldü. | [Kayıtlar](qhm/sonuc.json) |
| 08 | Eski ilişki dönünce sekiz çift sonrası 8.032/8.192 doğru olay. | [Kayıtlar](avul/sonuc.json) |
| 09 | Zamana güvenmek ve iki yerel kimliğin uzlaşmasını istemek karşılaştırıldı. | [Kayıtlar](sinir/sonuc.json) |
| 10 | Ayrılmış ikinci grupta 291/320 ortak doğru. Zorda 76/320. | [Ek deney](ortak/kontrol.json) · [Geri sınama](ortak/son.json) |

T01–03 kaynak incelemeleridir. T07–09 bağımsız yapay deneylerdir. Ana modelle bütünleştirilmediler. FSDD’den türetilmiş iki CSV tablosu [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) kapsamındadır. Kodun lisansı veri koşullarını değiştirmez. Ham ses kaydı, model ağırlığı veya hazır olay galerisi dağıtılmıyor.

## Temiz kopyada tekrar

Komutları bu belgenin bulunduğu BAG-0004 dizininde çalıştırın. Linux x86-64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 ve scikit-learn 1.8.0 ile sınandı. Bağımlılıklar kurulduktan sonra ağ erişimi veya GPU gerekmez.

```sh
sha256sum -c SHA256SUMS
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

Çalıştırıcı dosya listesini denetler, kod ve açık deney verilerini geçici bir klasöre kopyalar. Önce ilk modeli ve galeriyi, ardından T10 için küçük modeli ve ikinci galeriyi üretir. Yedi JSON sonucu ve dört ikili dosyanın SHA-256 özeti karşılaştırılır. İş bittiğinde geçici kopya silinir. T01–03 kapsamında incelenen önceki projelerin eğitimi tekrarlanmaz. Doğrusal cebir kitaplıkları veya işlemci değişince yuvarlama, SVD ve QR işlemleri bayt düzeyinde fark yaratabilir.

## Yerel okuyucu

Model ve galeriyi kullanmak için Git deposu dışında henüz bulunmayan bir klasör seçin. Aşağıdaki komutlar doğrulanan çalışma kopyasını saklar ve o kopyadaki okuyucuyu açar. Aynı yola tekrar yazılmaz.

```sh
CALISMA="$HOME/bag-0004-r01-yerel"
python3 -B tekrarla.py --yerel "$CALISMA"
python3 -B "$CALISMA/oku.py" --kelime üç
```

Okuyucunun çalışması için NumPy ile `ortak/ortak16.b4` ve `ortak/olay16.b4` yeterlidir. 80 olay 1.280 bayt, ortak model 100.443 bayt tutar. İşaretleri açan geçici arama tamponu ayrıca 71.680 bayttır. “Üç” için altı tahmini aday döner. Yalnız sözcük verildiğinde okuyucu tek bir anı seçmez.

Kendi örneğinizi sorgulamak için 0–16 aralığında 64 parlaklık değerinden oluşan bir JSON dizisi ve tek kanallı 8 kHz PCM16 WAV dosyası verin. Okuyucu yerel dosyaları işler. Eşleşme iki ipucuyla da hatalı olabilir.

```sh
python3 -B "$CALISMA/oku.py" --resim yazi.json --ses rakam.wav
```

## Deneyleri tek tek çalıştırma

Yukarıdaki yerel üretim adımından sonra aşağıdaki komutları çalışma kopyasında kullanabilirsiniz. Alt deneyler kendi JSON çıktılarını oluşturur. İlk iki komut, sonraki iki komutun kullandığı yerel model ve galerileri yeniden üretir.

```sh
cd "$CALISMA"
python3 -B ortak/deney.py --output ilk.json --model ortak/ag.b4 --gallery ortak/arsiv.b4
python3 -B ortak/kontrol.py --output ikinci.json --model ortak/ortak16.b4 --gallery ortak/olay16.b4
python3 -B ortak/son_kontrol.py --output duyarlilik.json
python3 -B ortak/sinama.py --output okuyucu.json
python3 -B qhm/deney.py --output t07.json
python3 -B avul/deney.py --output t08.json
python3 -B sinir/deney.py --output t09.json
```

Yalnız T07, T08 veya T09 çalıştırılacaksa model üretimi gerekmez. Son üç komutun çıktı yolları depo dışına yönlendirilerek yayın kopyasında da çalıştırılabilir.
