# Kayıtlar ve sürümler

Her araştırma kalıcı bir kimlik taşır. Örneğin **BAG-0001**, ilk çalışmanın tamamını belirtir. DK-T01–DK-T10 bu çalışmanın içindeki oturumlardır. Yeni bir araştırma yeni bir numara alır. Aynı araştırmada düzeltme yapılırsa kayıt numarası korunur ve revizyon artırılır.

## Bir kaydı bulma

[Arama tablosu](kayitlar/katalog.csv) her kayıt için bir satır içerir. Kimlik, konu, tarih, durum, önceki kayıt veya başlıkla arama yapılabilir. [Gruplar](kayitlar/) yüzer kayıttan oluşur. Yalnızca kullanılan grupların dizinleri açılır.

| Örnek numara | Dizin | İlk sürüm etiketi |
|---|---|---|
| BAG-0001 | `kayitlar/0001-0100/BAG-0001/` | `bag-0001-r01` |
| BAG-0101 | `kayitlar/0101-0200/BAG-0101/` | `bag-0101-r01` |
| BAG-3000 | `kayitlar/2901-3000/BAG-3000/` | `bag-3000-r01` |

İkinci ve üçüncü satırlar yerleşim örneğidir. Bu düzen dört basamakla 9.999 ayrı araştırmayı adresler. Belirli bir kaydın yolunu klasör oluşturmadan öğrenmek için `python3 -B araclar/arsiv.py yol BAG-3000` çalıştırılabilir.

## Bir paket neleri içerir?

- `kayit.json` kimliği, tamsayı revizyonu, tarihi, konuyu, karar durumunu, oturumları ve kanıt yollarını taşır. `onceki` yalnızca bağlı olduğu daha eski Bağlarca kayıtlarını gösterir.
- `README.md` araştırma sorusunu, yöntemi, ölçümleri, sınırları ve tekrar komutlarını açıklar. `SURUM.md` bu revizyonu özetler.
- Kod, sentetik örnekler ve sayımlar kaydın kendi dizinindedir. Önceki bir deneye ait yalnızca tekrar için gerekli kaynaklar ve atıflar alınır.
- `SHA256SUMS` kayıt içindeki dosyaları denetler. Dağıtım ZIP’ine ayrıca kök lisans eklenir. ZIP’in yanında bütün arşivin sağlama toplamı bulunur.

## Kayıt ekleme veya düzeltme

Kayıt dosyalarını ayrı bir dizinde hazırlayın. Özel bağlantıları, erişim bilgilerini, ham kişisel verileri, model ağırlıklarını ve çalışma günlüklerini eklemeyin. İzinli uzantı denetimi ve metin taraması elle incelemeyi tamamlar. Yeni sentetik ikili biçimleri eklemeden önce denetim kuralını gözden geçirin.

Aşağıdaki örnekte kimliği kendi kaydınızla değiştirin. Komutlar depo kökünde çalışır.

```sh
python3 -B araclar/arsiv.py ozet BAG-0001
python3 -B araclar/arsiv.py dizin
python3 -B araclar/arsiv.py kontrol
```

İlk komut yalnız seçilen kaydın dosya özetlerini yeniler. İkinci komut grup dizinlerini ve CSV’yi oluşturur. Üçüncüsü dosya içeriklerini, grupları, kimlikleri ve önceki kayıt bağlantılarını denetler. Deneylerin sayısal tekrarını ayrıca ilgili kaydın komutuyla çalıştırın.

## Yayın

Yayıma hazır olduğunda kökteki `YAYIN` dosyasına tek satır olarak hedef etiketi yazın. Örneğin BAG-0001’in ikinci revizyonu `bag-0001-r02` etiketini kullanır. `python3 -B araclar/arsiv.py paket` komutu yalnız seçilen kaydı ve lisansı yerel `dist/` dizininde paketler.

Ana dalda `YAYIN` değişince [yayın iş akışı](.github/workflows/yayin.yml) bu etiketi, kayıt numarasını ve dosya özetlerini denetler. GitHub sürümüne tek kaydın ZIP’i ve sağlama toplamı eklenir. Yayımlanmış etiketler taşınmaz. Önceki sürümler eski etiketlerinden okunabilir. Bir kayıt için küçük paketi indirmek isteyenler sürüme eklenen `Baglarca-…zip` dosyasını seçebilir. GitHub’ın oluşturduğu kaynak arşivi o andaki depoyu içerir.

## Veri ve yerel model dosyaları

BAG-0002 ile başlayan bazı kayıtlar, açık veri kümelerinden hesaplanan ölçüm tablolarını içerir. Her kayıttaki `VERI.md` kaynakları, dönüşümleri ve veri lisanslarını belirtir. Bağlarca lisansının üçüncü taraf verileriyle ilgili maddesi geçerlidir. Özel depolama bağlantıları, ham sesler ve eğitimli model dosyaları yayımlanmaz. Tekrar komutları gereken ağırlıkları yerel olarak üretir.

## Açık ses verilerinin yerel hazırlanması

BAG-0005 ile başlayan ses deneylerinde ilk çalıştırma için açık [FSDD v1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282) kayıtları kullanılır. Yeni sayısal ölçümler yerelde oluşturulur. Her ses deneyinin `fsdd_kaynak.csv` listesi, kullanacağı kaynak dosyalarının adlarını ve Git nesne özetlerini içerir. `fsdd.py` proje dışındaki yerel önbelleği kullanır. Kendi kopyanızı kullanmak için `FSDD_RECORDINGS` değerini `recordings` dizinine ayarlayın. Kapalı erişim veya kimlik bilgisi gerekmez. Sadece sentetik verilerle yürüyen deneyler için bu adım yoktur.
