# Veri kaynağı ve çevrimdışı tekrar

[Jakobovski ve Free Spoken Digit Dataset katkıcıları, v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) tarafından yayımlanmış tek kanallı, 8 kHz, 16 bit İngilizce rakam kayıtları kullanıldı. Özgün kayıtlar ve onlardan değiştirilerek elde edilen frekans/olcum.npz, karar/enerji.npz, karar/kaynak.csv ve aktarim/ek.npz [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) koşullarına tabidir. Proje kod lisansı veri koşullarını değiştirmez. Sesler karıştırıldı, filtrelendi ve zaman ile frekans aralıklarında ölçülere dönüştürüldü. Ayrıntılı dönüşümler ilgili betiklerde. Ham WAV dosyaları dağıtılmıyor. Kaynak dosya adları ve PCM özetleri izlenebilirlik içindir. Anonimlik garantisi yoktur.

| Kişiler ve örnek numaraları | Farklı ses | Kullanım |
|---|---:|---|
| lucas, yweweler 15–22 | 160 | T02 arka planı ve T09 aday ağının eğitimi |
| Aynı kişiler 23–30 | 160 | T02 ayarı ve T10 ek yarar öğrenimi |
| Aynı kişiler 31–38 | 160 | T02 son kontrol ve T09 eşik ayarı |
| Aynı kişiler 39–46 | 160 | T09–10 son değerlendirme |
| george, nicolas 39–46 | 160 | T10 ek aktarım denetimi |

Toplam 800 farklı ses kaydı var. Son 320 dosyanın özgün PCM özetleri önceki BAG-0003, BAG-0004, BAG-0005 tablolarının dışında. Önceki 480 kayıt bu projede yeni bozma koşullarında tekrar kullanıldı. Her sekizli grupta ilk dört sesin temiz hali arşivde, diğer dört ses arşiv dışında. Her iki tarafta aynı rakamla aynı konuşmacı var. Eski bir sesin gürültülü sorgusu aynı dijital dalganın bozulmuş kopyası. Yeni bir ses başka bir söyleyiş. Bu ayrım anlamı tanıma göreviyle aynı değildir. Gruplar ve gürültüler arasındaki tekrarlar yeni bağımsız insan sayısını artırmaz.

## Ölçü dosyalarını yeniden oluşturma

[Tekrar betiği](../tekrarla.py) ilk çalıştırmada açık FSDD kayıtlarını edinir. İndirmenin yerine mevcut WAV klasörünü kullanmak için `FSDD_RECORDINGS` ortam değişkenini tanımlayın. [Ölçüm betiği](../olcum.py) geçici çalışma dizininde üç NPZ üretir. Sıkıştırma biçiminden bağımsız denetim için her arşivin içindeki NPY dosyalarının adlarını ve içeriklerini alfabetik sırada SHA-256 ile özetler. 640 satırlık dosya adı ve PCM özeti listesi de karşılaştırılır. Başlangıçtaki 480 kaydın bir bölümü birden fazla deneyde yer alır. Toplam 800 ayrı kayıt sayılır.

Komutları bu belgenin bir üst dizininde çalıştırın.

```sh
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

Bu çalışmada T05–08 sentetik veri kullanır. Ham WAV dosyaları ve NPZ tabloları pakete dahil edilmemiştir. Sayısal kitaplıklar ve kullanılan işlemci farklıysa ölçüm özetleri değişebilir.
