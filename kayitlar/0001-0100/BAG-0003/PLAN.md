# Bağlarca BAG-0003 · Ortak kod ve içsel geri çağırma

28 Aralık 2026. Bağımsız CPU araştırması. Yerel çalışma kaydıdır. Önceden dışarıda zaman damgası alınmış bir ön kayıt değildir. Bazı alt ekiplerin ön sonuçları plan tamamlanmadan görüldü. Bu dosya ortak ağ eğitimi, yeni 180 kayıt üzerindeki denetim ve üst üste kodlama ölçümlerinden önce yazıldı.

| Tur | Ana soru | Deney dizini |
|---|---|---|
| 01 | Kavram ipucu için 4, 8 ve 16 bayt yeterli mi? | ortak |
| 02 | Tekil eşleştirme yerine karışık gruplardan hangi sözcüğün neye ait olduğu öğrenilebilir mi? | ortak |
| 03 | Önemli bölgeye otomatik olarak daha çok bit ayrılabilir mi? | duyu |
| 04 | Eğitim dışındaki konuşmacılar için %80'e ulaşılabilir mi? | duyu ve ses_kontrol.py |
| 05 | Türkçede yeni kişi, zaman, eylem ve hedef birleşimleri | anlam |
| 06 | Tek duyudan eksik ipucunu geri bulma ve yeni sorguyu reddetme | uyku |
| 07 | Bağ değişip geri döndüğünde arşivi uyandırma | uyku |
| 08 | Anlık kamera ve mikrofon girdisi olmadan eski ilişkilerden sonuç çıkarma | anlam |
| 09 | Birçok ilişkiyi üst üste bindirmek aynı bütçede avantajlı mı? | aykiri |
| 10 | Tekrar, önceden ayrılan sınama, eşlemeyi bozma, karşıt örnekler ve maliyet | tekrarla.py ve denetim.py |

## Ana ölçütler

- Bir duyu izi 4–16 bayt. Ön uçlar, sözlük, kaynak, güven, adres ve süre ayrı raporlanacak. Tüm sistemin boyutu sayılmayacak.
- T04 birincil aday speaker_cv. Dört kişinin 120 eğitim örneğiyle seçildi. Rakip simple_centroid. Aday kod özeti a36f6a7096cb9f676c8d6c72df18497d9a5a48e0a5ae3493eb2568245925fbb0. Yeni ses sınaması her altı konuşmacının her rakam için 8, 9, 10 numaralı kayıtları. İlk dört kişinin 120 kaydı ile eğitim dışında kalan iki kişinin 60 kaydı ayrı. %80 hedefi için 60'da 48 doğru gerekli. Bu iki kişinin önceki kayıtlarını önceki seride ölçtük. Karar kayıt düzeyinde yeni, tümüyle yeni kişilerde bağımsız alan testi değil.
- T01–02 görüntüden sözcük ve sesten sözcük seçimi için sırasıyla 547 görsel, 120 ve 60 yeni ses. Türkiye Türkçesinde yazılmış on ayrı rakam adı. Gerçek etiketler yalnız örnek gruplarını kurmada ve sonuç saymada kullanılacak. Öğreniciye üçlü bir sahnede sözcük kümesi verilecek, hangi örneğin hangi sözcükle eşleştiği verilmeyecek. Tekil etiket ve karıştırılmış küme kontrolleri aynı girişleri kullanacak. Ana başlangıç 3101, dört tekrar 3102–3105. Birincil iz 32 bileşen × 4 bit. T01 yardımcı karşılaştırmaları 1, 2 ve 32 bit. Onlu zorunlu seçimde tesadüfi isabet %10. Kilitli modeli çıktılardan sonra ayarlama yok.
- T06 tek ipucuyla tüm eski sorgularda en az %90 doğru, yeni sorguların en fazla %5'inde hatalı kabul. T07 üstünlük iddiasında aynı kapasite ve arşivi kapatma kontrolü aranacak. T05 ve T08 olumsuzluk ve karar için en az %99, hazır görevleri çözmek ile yeni birleşimleri çözmek ayrı. Bir hedefin tek bir koşulda geçilmesi genel onay olmayacak.
- T09 ana yükler 1, 2, 4, 8 ilişki. Aynı toplam bit sayısında ve gerçek sorgu şartlarında açık tablo ve üst üste bindirme kıyası. Kazanım yoksa doğrudan yazılacak.
