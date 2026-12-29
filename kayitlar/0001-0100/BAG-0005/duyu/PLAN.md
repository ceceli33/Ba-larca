# BAG-0005 · DK5-T04 ve T05 · Deney öncesi plan

Bu metin deney kodu ve sonuçlarından önce yazıldı. Sekiz dünya (55001–55008), iki yön, NumPy CPU. İnsan verisi veya özel model yok.

## T04 · Diğer duyuda neyi tamamlayabiliyoruz?

Bir 4 × 8 ışık ızgarası ve dört zaman dilimindeki sekiz ses bandının etkinliği birer 32 bitlik yapay izdir. İlk dört bit her iki duyuda aynı, hatasız verilen 16 kavramın kodu. Bunlarla sınıf tanımayı ölçmeyeceğiz. Sonraki 12 bitte altı çift var. Bir çiftin ikinci biti korunuyor, ilki iki bitin XOR'u oluyor. Bu ilişki iki yönde de aynı işlemle çözülebiliyor. Son 16 bit her duyuda ve olayda bağımsız rastgele. Düzeni öğrenen modele bu ayırım bildirilmeyecek. Ölçümde kopyalanan altı bit, doğrusal olmayan altı bit ve bağımsız 16 bit ayrı sayılacak.

Her dünyada 4.096 olası 12 bit dizisini karıştırıp çakışmayan 2.048 eğitim, 512 tek seferlik kayıt, 512 yeni olay seçeceğiz. Kavramlar her grupta dengeli. Yeni çiftler ne eğitime ne kayıt belleğine girecek. Ek zor kontrolde eski olayla aynı kavram ve 12 ortak bit, görülen duyuda iki farklı yerel bit, hedef duyuda bağımsız yeni ayrıntı kullanılacak. Bu yeni olaylar bozulmuş eski olayla karışabilir.

Aynı girdilerde kavram ortalaması, düzenlileştirilmiş doğrusal regresyon, tek gizli katmanlı ağ, aynı kavramda eğitim eşleri karıştırılan aynı ağ, tek örnek belleği ve ağla bellek karşılaştırılacak. Ek olarak bellek bağlarını kavram içinde kaydıracağız. Bellek, aynı kavramdaki 32 kaydın 28 bitlik ipuçlarında tek en yakın komşuyu en fazla dört bit farkla kabul edecek. Eşikte ağın rolü reddedilende tahmin üretmek. Yalın bellek yanıt vermeyebilir. Sorgu bozulması kavram dışında bağımsız %0, %5 ve %20. Hedefler temiz. Adres isabeti, ret, yanlış kabul, bölümler bazında bit ve bütün 28 bitin doğruluğu raporlanacak. Karşı duyudan seçenek verilmeyecek.

## T05 · Bir tahmini tekrar görmek yeni kanıt olabilir mi?

Aynı 512 yeni olayın önce yalnız bir duyusu açık. Ağın temiz ipucundan tahmini aynı kayıt için dört kez tekrarlanacak. Bir kolda tahminler geçici sayılacak, diğerinde bir veya dört kez gözlem gibi işlenecek. İki kolda da daha sonra aynı sağlam hedefin 0, 1, 2 ve 5 kez gerçekten ulaştığı durumlar karşılaştırılacak. Her bit için oy çokluğu, herhangi bir eşitlikte tam kaydı onaylamama kuralı var. Yazma sırasında aynı olayın adreslenmesi veriliyor. Okurken 512 girdide yine aynı arama kuralı uygulanacak. Gerçek hedef gelmeden verilen doğrulanmış yanıtları, yanlış tam yanıtları, eksik yanıtları ve ilk gerçek düzeltmeden sonraki kaybı ölçeceğiz. Bu bir bellek güncelleme sınaması. Ağ ağırlıkları bu evrede değişmiyor.

Beklenti, yeni olayın bağımsız ayrıntısının %50 çevresinde kalması, öğrenilebilir çiftlerde ağın doğrusal modeli geçmesi, kayıt belleğinin eski ayrıntıyı iyileştirmesi ancak yakın yeni olayları eski sanmasıdır. Aynı tahmine birden fazla bağımsız oy muamelesi yapmanın düzeltmeyi geciktirmesini bekliyoruz. Eşikler sonuçlara göre değiştirilmeyecek.
