# T04 ve T07 • Yanlış hatırlanan bitleri düzeltmek

Ana grupta 921 kabulün 58’i yanlıştı. Üç kayıtta 64 bitten biri hatalıydı. Diğer 55 kaydın içeriği tamdı ancak eylemden beklenen yarar yanlıştı. Burada yalnız içerik değişir. Eski A yuvasını saklar, silinmiş bir kaydı onarım saymayız.

## T04 • Aynı B ile yeni karşılaşma

Karar yalnız yazılı B ile yeni, gürültülü okumaları alır. Her yarıda en az iki farklı 64 bitlik okuma gerekir. Birebir kopyaları ilk göründükleri andan sonra saymayız. Bir bit ancak **iki yarının her birindeki** farklı okumaların en az dörtte üçü o bitin tersini gösterirse değişir. Bu elle belirlenmiş kuralın kendisi öğrenilmiş bir ağ değildir. Basit çoğunluk kontrolü eşitlikte eski biti korur.

| %5 bit hatası | Çoğunluk | İki yarıda doğrulama |
|---|---:|---:|
| 4 ölçüm | 3 / 29 | 3 / 0 |
| 8 ölçüm | 3 / 1 | 3 / 0 |
| 16 ölçüm | 3 / 0 | 3 / 0 |

İlk sayı tam onarılan B, ikincisi bozulan sağlam B sayısıdır. İkinci gruptaki 940 kaydın tek içerik hatası 16 ölçümde iki yöntemle de düzeldi, başka içerik bozulmadı. Bu örnekler çok az. Ek duyarlılık kontrolünde aynı üç hatayı farklı okuma gürültüsüyle 32 kez sınadık. 16 ölçümde 96 fırsatın 92’sinde tam onarım gerçekleşti ve yeni hata oluşmadı. Bunlar 96 bağımsız anı değildir.

## T07 • Tekrarın değeri

İlk sekiz okumada değişebilecek bir bit varsa ikinci sekiz istendi. Ana grupta üç ek paketle 7.392 okuma yapıldı. Sabit 14.736 okumayla aynı içerikler elde edildi. Bunlar eylem sayısına ek, 64 bitlik duyusal okumalardır. Aynı okuma akışını iki kola paylaştırdık.

- İlk sekiz ölçüm aynen tekrarlanınca iki yarılı kural hiçbir şeyi değiştirmedi.
- Bit hatası %12 olunca 2/3, %20 olunca 1/3 içerik onarıldı. Bu iki durumda da sağlam B bozulmadı.
- 86 kayıtta bir bit sistematik olarak ters ölçüldü. Sapma yalnız ilk yarıdaysa doğru anı kaybı olmadı. İki yarıyı da etkileyince 85 sağlam B bozuldu. Bunların 79’u başlangıçta hem etkisi hem içeriği doğru kayıtlardı.
- B yerine hep A ölçüldüğünde önceki 863 tam doğru kaydın hepsi bozuldu. A yuvasının kendisi bütün deneylerde korundu. Doğru olaya yeniden ulaşmak bu onarımın ön koşuludur.

`python -B icerik.py` komutu `out/icerik.json` dosyasını üretir. Eşlenmiş dünyalar aynı kaynağa dayanabilir. Bu alt deneyde yeni algı gürültüleri kayıt satırlarına ayrı çekilir. Bir bitin düzelmesi tek başına onarım sayılmaz, 64 bitin tamamı doğru olmalıdır.
