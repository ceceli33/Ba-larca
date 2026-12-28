# Veriler ve atıflar

[Jakobovski ve Free Spoken Digit Dataset katkıcıları, v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) tarafından yayımlanan İngilizce rakam kayıtları kullanıldı. Özgün kayıtlar ve onlardan değişiklik yapılarak türetilen fsdd4.csv ve ek.csv, [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) lisansına tabidir. Kodun lisansı bu veri koşullarını değiştirmez.

| Kayıt grubu | Konuşmacılar | Rakam başına kayıt numaraları | Farklı ses |
|---|---|---|---:|
| Eğitim | jackson, nicolas, theo, george | 5, 6, 7, 10 | 160 |
| Ayarlama | Aynı dört kişi | 0, 1 eski ve 8, 9 yeni | 160 |
| T04–06 | lucas, yweweler | 15–18 eski ve 19–22 yeni | 160 |
| T10 | Aynı iki kişi | 23–26 eski ve 27–30 yeni | 160 |

Eski, belleğe yazılan temel örnektir. Yeni, aynı rakamın aynı kişilerce başka bir defa söylenmiş halidir. Birlikte 640 farklı ses dosyası var. T04 ve T10 için eklenen toplam 320 kayıt, BAG-0003'ün 560 PCM özetinin dışındadır. İki test kümesinde kayıtlar ayrıdır. Aynı konuşmacılar kullanıldığı için iki bağımsız nüfus örneği yoktur.

Tek kanallı 8 kHz, 16 bit PCM'in temiz ve gerektiğinde gürültülü sürümlerini 25 ms pencere ve 10 ms adımla 24 mel bandında özetledik. Enerji dışındaki 13 kepstrum katsayısı sekiz zaman aralığı ve iki toplu istatistikle 130 sayıya dönüştü. Temiz ve bozulmuş sorgular aynı özgün PCM özetini taşır. 30 ve 15 dB için aynı rastgele beyaz gürültü farklı ölçekle eklenir ve PCM aralığına kırpılır. Sinyal/gürültü hedefleri kırpmadan önce ayarlanır. Satırlarda küme, durum, kaynak dosya adı, temiz PCM özeti, koşul, tekrar, beş ondalıklı ölçüler var. Ham konuşmalar yok. Anonimlik garantisi verilmez.

[olcum.py](olcum.py) ses özelliklerini çıkarır. [hazirla.py](hazirla.py) bunları iki tabloya yazar. Aynı kaynak WAV dosyaları varsa veri klasöründe aşağıdaki adımlarla tablolar yeniden üretilebilir. Deneyleri tekrarlamak için mevcut tablolar yeterlidir.

```sh
python3 -B hazirla.py yeniden.csv recordings
python3 -B hazirla.py ek_yeniden.csv recordings --ek
cmp fsdd4.csv yeniden.csv
cmp ek.csv ek_yeniden.csv
```

8 × 8 piksellik yazılar [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) veri kümesinin [scikit-learn load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) sürümünden geldi. İlk 1.100 eğitim, 1.100–1.449 ayarlama havuzu, kalan 347 iki denetim için kullanıldı. Son iki gruba ayrı ayrı ve çakışmasız olarak 160'ar yazı seçildi. Bu yazılar BAG-0002'deki toplu sınamada kullanılmıştı. Yeni yazar iddiası yok. Birbirine karşılık gelen gerçek el yazısı ve sesler eşzamanlı olaylar değildir. Aynı rakam içinde rastgele çift kuruldu, ardından sıra karıştırıldı.

## El yazısı verisi

E. Alpaydin ve C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. Veri kümesi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) kapsamındadır. Bu çalışma scikit-learn ile gelen örnekleri kendi eğitim ve sınama gruplarına ayırır. Görüntü dosyaları bu dağıtıma eklenmedi.
