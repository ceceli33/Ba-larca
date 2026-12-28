# DK3-T09 · Birçok bağı aynı bitlerde tutmak

**Dört bağın tamamını korumak için** temiz 16 baytlık kayıtta doğrudan tablo 512/512, eşikli oy yöntemi 222/512 eksiksiz sonuç verdi. **Yalnız tek bir rolü hatırlamak için** çok sayıda bit bozulduğunda oy yönteminin avantajı görüldü. Bu avantajın yanında bilinmeyen role yanlış yanıt verme riski var.

## İki yöntem, aynı bütçe

Her kayıtta 16 olası rolden 1, 2, 4 veya 8 tanesi rastgele seçildi. Her rol 16 değerden birine bağımsız bağlandı. Sekiz tohumda 64’er kayıt üretildi. Bir sorgu yalnız bir rol içerir. Aynı kaydın 16 rolü ayrı ayrı soruldu. Kayıtta olmayan roller de sınandı.

- **Doğrudan tablo** ilk 16 bitte rol varlığını, devamında rol sırasına göre dörder bitlik değerleri taşır. 4 baytta ilk dört bağ sığar. 8 ve 16 baytta bütün deney yükleri sığar.
- **İkili süperpozisyon** her rol ve değer için ayrı rastgele bit dizileri kullanır. İkili bağ, karşılıklı bitlerin farklı olup olmadığını gösterir. Bağlar bit başına çoğunluk oyuyla üst üste konur. Eşitlikte rastgele bit seçilir. Sorgulanan rolün dizisiyle aynı fark işlemi yapılır. En az bit farkı olan tek değer seçilir. Beraberlikte yanıt verilmez.
- **Eşikli oy** ayrıca en çok 7/32, 20/64 veya 48/128 farklı bite izin verir. Bu sınırlar bağımsız rastgele bir sorgu için 16 adayı birlikte hesaba katan binom üst sınırı %5’i aşmayacak şekilde seçildi. Gözlenen hata ayrıca ölçüldü.

## Bozulma olmadan doğru değeri bulma

Her hücre o yükte var olan rollerin yüzde kaçının doğru hatırlandığını gösterir. Yanıt verilmeyenler de paydaya dahildir.

| Yöntem | 1 bağ | 2 bağ | 4 bağ | 8 bağ |
|---|---:|---:|---:|---:|
| Tablo, 4 bayt | 100 | 100 | 100 | 50 |
| Eşikli oy, 4 bayt | 100 | 45,1 | 17,7 | 5,8 |
| Tablo, 8 veya 16 bayt | 100 | 100 | 100 | 100 |
| Eşikli oy, 8 bayt | 100 | 89,2 | 54,5 | 22,9 |
| Eşikli oy, 16 bayt | 100 | 99,9 | 93,5 | 64,2 |

16 baytta dört bağa eşiksiz oyla %98,4 doğru yanıt alındı. Ancak olmayan rollerin %85,1’ine de bir değer verildi. Eşik eklenince olmayan rollere yanıt %4,6’ya düştü. Eksiksiz kayıt ölçütünde 16 rolün tamamı doğru olmalıdır.

**Kapasite.** Sekiz bağlı rol için hangi rollerin kullanıldığı da bilinmiyorsa 12.870 ayrı rol kümesi ve her birinde 16⁸ olası değer dizisi vardır. Bu kombinasyonları sabit uzunlukta kayıpsız ayırmak için en az 46 bit gerekir. Dört baytlık kayıtta yalnız 32 bit var. Oy sözlüğü ayrıca 32 ortak dizi, yani 4, 8 ve 16 bayt sürümleri için sırasıyla 128, 256 ve 512 bayt tutar. Bu bedel kayıtlar arasında paylaşılır. Tablo rol ve değer numaralarını doğrudan kullanır. İki yöntemde de sayılara gerçek dünya anlamı veren sözlük, program ve çalışma belleği hesaba katılmadı.

## 16 baytta dört bağ ve 13 hatalı bit

Aynı konumlar değiştirilerek ek bir kontrol sınandı. Üç kopyalı tablo, üç kez beş bayt ve bir boş bayt kullanır. Altı bağ sığar. Okuyucu her bit için çoğunluğu seçer.

| Yöntem | Doğru | Yanlış değer | Ret | Olmayan role yanıt | Eksiksiz kayıt |
|---|---:|---:|---:|---:|---:|
| Tek tablo | 683 | 1169 | 196 | 627 | 11 |
| Üç kopya | 1.491 | 506 | 51 | 175 | 194 |
| Eşikli oy | 1.526 | 36 | 486 | 299 | 78 |

İlk üç sütunun toplamı 2.048, olmayan rol sayısı 6.144 ve toplam kayıt 512’dir. Tek bit bozulmasında üç kopyalı tablo 512 kaydın tamamını kurtardı. Eşikli oy 217 kaydı eksiksiz kurtardı. Hangi kaybın önemli olduğu seçimi değiştiriyor. Tek ipucunda yanlış değeri kullanmak ağır sonuç doğuruyorsa eşik yararlı olabilir. Yük arttığında daha çok rol yanıtsız kalıyor.

## Kaynaklar ve tekrar

[Plate, 1995](https://pubmed.ncbi.nlm.nih.gov/18263348/) dairesel evrişimle yapılandırılmış bilgileri aynı gösterimde bağlamayı ele alır. [Kanerva, 1996](https://doi.org/10.1007/3-540-61510-5_146) bu fikrin ikili biçimini araştırır. Buradaki küçük bit dizileri ikinci yaklaşımdan esinlendi. Optik hologram, biyolojik bellek veya dil öğrenimi sınanmadı.

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

Python 3.12 ve NumPy 2.3.5 ile iki çalıştırma aynı çıktıyı verdi. Dosyada 36 yük, boy ve bozulma birleşiminin sayımları yer alıyor.
