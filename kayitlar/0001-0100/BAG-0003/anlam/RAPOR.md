# Bağlarca · Bir yere gitmekle o yeri düşünmek ayrılabilir mi?

**DK3-T05 ve DK3-T08** · Türkçe, altı yapay sahne ve iki adımlık ilişki sınaması

“İskeleye yürüyorum” sözünün arkasından “Oraya gideceğim” gelince model iskeleyi buldu. “Oraya gitmeyeceğim” dediğimizde hedef ve onunla ilişkilendirilen renk ve ses ipuçları aynı kaldı. Hareket izni kapandı. Önceki cümleler farklı yerleri gösterince sistem hedefi belirsiz bıraktı. **Tek bir yanıltıcı söz, altı durumda da yanlış yere yönlendirdi.**

## DK3-T05 · Sözcükleri yeni birleşimlerde kullanmak

Dünya altı yer ve “oraya” sözü, gitmek ve yürümek fiilleri, üç tekil kişi, üç zaman ve iki kutuptan oluşur. Toplam 252 rol bileşimi vardır. Eğitim verisi üreticisi Türkçedeki biçimleri elle listeler. Öğrenici her sözcüğün baş ve son sınırlarını işaretleyip 2–5 karakter uzunluğunda parçaları sayar. Bu parçaları kullanarak hedef, eylem, kişi, zaman ve olumsuzluk puanlarını etiketli örneklerden birlikte öğrenir. Çözümde düzenlileştirilmiş doğrusal en küçük kareler kullanıldı. Ceza katsayısı 0,03'tür.

Her sınamada ayrı model kuruldu. 168 bileşimin öznesiz ve açık özneli 336 cümlesi eğitimde kullanıldı. Diğer 84 bileşimin iki kutbu da eğitim dışında kaldı. İlk sınamada sözcükler tanıdık, birleşimleri yeniydi. İkinci sınamada 36 fiil çekiminden 12’si tümüyle saklandı. Bu ikinci sınama, yeni bir fiil kökünün öğrenilebildiğini göstermez.

| Sınama | Tam önerme | Kişi | Olumsuzluk | İki kutbu da doğru çift |
|---|---:|---:|---:|---:|
| Yeni birleşim | 84/84 | 84/84 | 84/84 | 42/42 |
| Görülmemiş çekim | 77/84 | 77/84 | 84/84 | 35/42 |

Her iki sınamada da yeni kelime sırası ve açık özne ile tekrarlandığında aynı sayımlar elde edildi. Öğrenici sözcük sırasını kullanmıyor. “Yürüdün” çekiminin yedi örneğinde ikinci tekil kişi üçüncü tekil kişi sanıldı. Eğitimdeki tam cümleyi arayan ezber denetimi iki sınamada da 0/84 verdi. Bu sonuç bölmenin doğal sonucudur. Genel bir Türkçe çözümleyiciyle karşılaştırma yapılmadı.

İlk model 420 karakter parçası ve 17 çıkış kullanır. 7.140 adet float64 katsayı **57.120 bayt** tutar. İkinci modelin ağırlıkları 55.352 bayttır. Sözlük, yürütme kodu ve geçici çalışma belleği bu sayılara dahil değildir. Eğitim etiketleri ve hazır çekim tabloları tahmin işlevine aktarılmaz.

## DK3-T08 · Duyular kapalıyken ne döndü?

Her başlangıçta 96 eğitim çifti kurduk. Bir yandan geçmiş zamanda söylenmiş olumlu cümleler, diğer yandan 16 × 16 renkli desenler ve 8 kHz’de 0,2 saniyelik yapay ortam sesleri geldi. İskele için mavi ağırlıklı renkler ve düşük frekanslarda yoğunlaşan, denizi andırması amaçlanan gürültü tanımladık. Gerçek deniz sesi kaydedilmedi. Diğer yerler park, istasyon, okul, çarşı ve ormandı. Her yerin farklı bir renk ve gürültü dağılımı var.

1. DK3-T05’in ilk modeli cümleden yerin adını çözdü. O yere bağlanan üç renk ve sekiz ses bandının ortalaması eşzamanlı örneklerden hesaplandı. Altı duyusal ortalama 66 float64 değer, yani **528 bayt** tuttu.
2. Sınama anında yalnız önceki metin ve güncel söz verildi. Yer etiketi, kayıt adresi, görüntü ve ses verilmedi. Güncel iki “oraya” cümlesi ve önceki altı cümle eğitim dışında tutulmuştu.
3. Yazdığımız bağlam kuralı son iki sözde aynı kişiye ait olumlu ifadelerin bir yere işaret edip etmediğini kontrol etti. Sonuç açıksa o yerin ortalama özellikleri okundu. Gelecek zamanda birinci kişi olumlu ifade kullanmışsa ve yer belliyse hareket izni verildi. Gerçek hareket uygulanmadı.
4. Tahmin çıktıktan sonra altı yeni görüntü ve altı yeni ses üretildi. Her duyuda karesel uzaklıkla en yakın adayın doğru yere ait olup olmadığı sayıldı. “İkisi” sütunu her iki seçimin de doğru olmasını gerektirir.

| Özelliklerin kaynağı | Görüntü | Ses | İkisi |
|---|---:|---:|---:|
| Doğru ilişki, olağan değişim | 288 | 288 | 288 |
| Bağlar bir sıra kaydırıldı | 0 | 0 | 0 |
| Tüm yerlerin ortalaması | 47 | 46 | 0 |
| Doğru ilişki, zor değişim | 145 | 191 | 96 |
| Kaydırılmış bağlar, zor değişim | 31 | 20 | 2 |
| Genel ortalama, zor değişim | 43 | 51 | 6 |

Her satırda sekiz tohum × altı yer × altı yeni aday grubu, toplam 288 ölçüm var. Dil tarafında yalnızca altı farklı bağlam sınandı. Zor koşulda renk sapması ve ses bantları arasındaki düzey oynaması büyütüldü. Duyusal ayrımı kolaylaştıran dağılımları biz seçtik. Bu nedenle olağan koşuldaki tam puan gerçek ortam başarısına çevrilemez.

### Hedefi, niyeti ve belirsizliği ayırmak

- Altı yerde olumsuzluk hareket iznini kapattı. “Gideceğim” yerine “yürüyeceğim” kullanmak da altı yerde eylem etiketini değiştirdi. Her iki kontrolde hedef ve 11 duyusal özellik korundu.
- Başka kişinin sözünü veya olumsuz bir önceki sözü ekleyince 6/6 doğru yer korundu. İki ayrı olumlu hedef 6/6, süresi geçen ipucu 6/6 ve hiç bağlam olmaması tek örnekte belirsiz kaldı. “Müzeye gittim” altı kez aynı sözle denendi ve sözlük dışı koruması nedeniyle reddedildi.
- Tek ama yanlış önceki sözde 6/6 yanlış hedef geldi. Bu denemede doğru yer yalnız değerlendiriciye açıktı. Gerçekle çelişkiyi saptamak için ek kanıt gerekiyor.

**Öğrenilen kısımlar** karakter parçaları ile rol etiketleri arasındaki katsayılar ve sahne başına duyusal ortalamalardır. Rol kümesi, geçmişe bakma mesafesi, kişiler arası uyum, çelişkide durma ve hareket kararı elle tanımlandı. Yeni bir görüntü, dalga veya iç konuşma üretilmedi. Cümlelerden çıkarılan yer, öğrenilmiş ortalamayı okumak için içeride adres oldu. Sistem belirli bir anın ayrıntılarını geri getirmiyor.

## Ek sınama · Doğrudan gösterilmeyen iki durak sonrası

Her biri altı duraklı 20 ayrı döngü oluşturduk. Öğreniciye yalnızca art arda gelen iki durağın cümlesi gösterildi. Cümlelerden çözülen yerlerin geçiş sayıları bir matriste toplandı. Her başlangıç noktasından ikinci durağa doğrudan bir bağlantı olmadığı denetlendi.

- Yalnız tek geçişle iki durak sonrasını bulma 0/120.
- Geçişi iki kere uygulayınca doğru sonuç 120/120.
- İkinci bağlantı kaldırıldığında belirsiz sonuç 120/120.

Her durağın tek bir devamı var. İki kez ilerleme yöntemini biz verdik. Sonuç, örneklerden elde edilen bağlantıların yeni bir hedef için birleştirilebildiğini gösterir. Modelin çıkarım kuralını keşfettiğini veya alternatif yollar arasında plan yapabildiğini kanıtlamaz.

## Tekrar ve yöntem kaynakları

Bu dizinde Python 3.12 ve NumPy 2.3.5 ile iki tekrar aynı JSON çıktısını verdi. Ağ ve harici veri gerekli değildir.

```sh
python3 -B deney.py --output tekrar.json
cmp sonuc.json tekrar.json
```

- [Lake ve Baroni, 2018](https://proceedings.mlr.press/v80/lake18a.html) öğrenilen parçaların yeni bileşimlerde kullanımını araştırır. Buradaki iki ayrı sınama bölmesi bu sorudan esinlendi.
- [Srivastava ve Salakhutdinov, 2012](https://proceedings.neurips.cc/paper/2012/hash/af21d0c97db2e27e13572cbf59eb343d-Abstract.html) farklı duyulardan bilgi getirmeyi ortak temsil üzerinden inceler. Burada kullanılan doğrusal okuyucu ve yer ortalamaları ayrı bir uygulamadır.
