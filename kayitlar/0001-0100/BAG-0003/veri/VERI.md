# Kaynak ve dönüşüm kaydı

[Jakobovski ve Free Spoken Digit Dataset katkıcıları](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) tarafından yayımlanan İngilizce rakam kayıtlarından 560 farklı kayıt kullanıldı. Kaynak ve bu kayıtlardan değiştirilerek oluşturulan fsdd.csv, ek.csv ve son.csv tabloları [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) koşullarındadır. Proje yazılımının farklı koşulları bu tablolara uygulanmaz.

Satırlar sırasıyla özgün dosya adını, PCM baytlarının SHA-256 özetini ve 130 ölçümü taşır. Ham sesler pakette bulunmaz. Tek kanallı 8 kHz sinyali 25 ms pencere, 10 ms kaydırma ve 24 mel bandıyla işledik. İlk enerji terimini dışarıda tutarak 13 katsayıyı sekiz zaman bölgesinde özetledik. Genel ortalama ve standart sapmaları ekledik. Ölçüler beş ondalığa yuvarlandı. Tekrar akışı CSV'den başlar.

| Tablo | Kayıtlar | Rol |
|---|---|---|
| fsdd.csv | 300 | jackson, nicolas, theo, george için her rakamın 5–7 numaraları eğitimde (120), 0–1 eski sınamada (80). lucas ve yweweler için 0–4 eski sınamada (100). |
| ek.csv | 180 | Altı kişinin 8–10 numaraları, 120 tanıdık ve 60 eğitim dışı konuşmacı kaydı. |
| son.csv | 80 | Eğitim dışındaki aynı iki kişinin 11–14 numaraları, ek denetim. |

Bu alt örneklem tüm FSDD kıyaslaması değildir. Öğrenicilere dosya adı ve doğru sınıf giriş özelliği olarak verilmez. T04 yöntem seçerken eğitimdeki konuşmacı kimliğini gruplamada kullanır. Önceki seride değerlendirdiğimiz kişiler tamamen yeni bir katılımcı grubunu temsil etmez.

Kaynak sesler yerel olarak mevcutsa bu dizinde kayıt klasörünün yolunu vererek tabloları yeniden üretin.

```sh
python3 -B olcum.py recordings fsdd_yeni.csv
python3 -B ek.py recordings ek_yeni.csv
python3 -B ek.py recordings son_yeni.csv --son
cmp fsdd_yeni.csv fsdd.csv
cmp ek_yeni.csv ek.csv
cmp son_yeni.csv son.csv
```

Görüntüler [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) çalışmasının [scikit-learn load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) içindeki 1.797 adet 8 × 8 örneğidir. İlk 1.250 içinden rakam başına 120 ayrı yazı seçilir. Son 547 ayrıdır. Örnek dosyaları dağıtılmıyor. Yazarı hiç görülmemiş el yazısı iddiası yok. Türkçe kontrollü cümleler ve yapay görüntü, ses ve bağ dizileri deney kodunda oluşturulur.

## El yazısı verisi

E. Alpaydin ve C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. Veri kümesi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) kapsamındadır. Bu çalışma scikit-learn ile gelen örnekleri kendi eğitim ve sınama gruplarına ayırır. Görüntü dosyaları bu dağıtıma eklenmedi.
