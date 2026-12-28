# FSDD ölçüm tablosu

[Jakobovski ve Free Spoken Digit Dataset katkıcıları](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) tarafından yayımlanan İngilizce rakam kayıtlarından 300 tanesi kullanıldı. Kaynak ve bu kayıtlardan türetilen fsdd.csv tablosu [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) koşullarındadır. Proje yazılımı için farklı koşullar bu tabloya uygulanmaz.

Satırlar özgün dosya adı, PCM baytlarının SHA-256 özeti ve 130 özellikten oluşur. Ham sesler yoktur. Değişiklikler, tek kanal 8 kHz sesin 25 ms pencerelerde 10 ms kaydırmayla incelenmesi, 24 mel bandı, ilk enerji terimi hariç 13 katsayı, sekiz zaman bölgesi, katsayı ortalamaları ve standart sapmalarıdır. Her ölçü beş ondalığa yuvarlandı. Tekrar akışı CSV’den başlar. Orijinal kaynak varsa tabloyu yeniden üretmek için aşağıdaki komut bu klasörde çalışır.

```sh
python3 -B olcum.py recordings yeniden.csv
cmp yeniden.csv fsdd.csv
```

jackson, nicolas, theo, george için her rakamın 5, 6 ve 7 numaralı kayıtları eğitimde, 0 ve 1 numaralı kayıtları tanıdık ses sınamasında kullanıldı. lucas ve yweweler için 0–4 numaralı kayıtlar yeni ses sınamasındadır. Hiçbir ses kaydı iki kümeye birden konulmadı. Bilinen ve yeni kişi tanımı bu deneydeki eğitime göredir. Bu alt örneklem FSDD’nin tüm kıyaslaması değildir.

## El yazısı verisi

E. Alpaydin ve C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. Veri kümesi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) kapsamındadır. Bu çalışma scikit-learn ile gelen örnekleri kendi eğitim ve sınama gruplarına ayırır. Görüntü dosyaları bu dağıtıma eklenmedi.
