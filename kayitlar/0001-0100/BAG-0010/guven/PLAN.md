# T02–04 · Aynı 16 baytlık arşivde eşleşme ve güven

Yerel ön plan. BAG-0009 sonuçları biliniyor. Yeni dosya kontrolleri bu betiğin dışında yapılacak. Grup 0 aday ağı eğitimi, grup 1 ilk adayın doğru olma olasılığını öğrenme, grup 2 eşikler ve olasılık kalibrasyonu. Grup 3, 4 ve 5 yalnız geçmiş kontrol. Önceki iki ağın ağırlıkları ve eşikleri olduğu gibi okunacak. Aynı seslerin türevleri ve ters roller bağımsız gözlem sayılmaz.

## T02 • Eşikle ne kadar kazanılabilir?

- Önceki korumalı karar, önceki ek eşik çifti ve kaba arama sabit değerlerinde yeniden sayılır. Daha önce kabul edilmiş adresi koruyan 0009'un kilit puanı iki olduğundan olasılık ölçüsünde bu yapay sabit yerine ilgili eski ağın kendi güvenini kullan. Kilit her zaman olduğu gibi ayrı uygulanır.
- Klasik gevşetme, ilk adresi ve bütün kilitleri aynen koruyarak yalnız yeni önerinin kabul eşiğini düşürür. Grup 2 ana yönünde olağan ve hız koşullarının ikisinde de en az 192 doğru eskiye ulaştıran en sıkı eşiği seç. Olanaksızsa tüm ek adayları aç. Bu denetim yanlış kabul sınırından ödün verebilir.
- Kaba aramanın puanına sonradan eşik ayarlayan kontrol de aynı yanlış kabul kısıtlarıyla ölçülecek.

## T03 • Aynı adrese başka hangi ipucu güven veriyor?

Her sorguda 80 adresin puanlarını kullan. Önceki 16 baytlık dar koda yeni alan ekleme. Tek okumadan gelen özgün bant puanları, 61 ölçekli eski arama sonrası görülen bant oyları ve 121 ölçekli aday desteği ile karşı bant doğrulamalarını bir araya getir. Bir adresin rakiplerine uzaklığı, yöntemlerin aynı adreste buluşması ve kanıtın bir veya birkaç bantta toplanması adayın işine yarayabilir. Adres ağı en güçlü yanlış adaylarla eğitilsin. Sorgu anında yalnızca o sorgu ve arşiv var. Gürültü koşulu, gerçek hız, dosya adı, örnek sırası ve başka sorguların ölçüleri modele girmeyecek. Hesap yükü sayısal olarak açıklanacak.

Grup 1'de iki ayrı güven ağı kurulacak. Birinde yalnız önceki korumalı sistemin seçtiği ilk adresin doğruluğunu tahmin et. Diğerinde yeni aday sırasındaki ilk adresin doğruluğunu tahmin et. İkincisi birincil yöntem. Her ikisinde de kabulü ve reddi yeniden seçebil. Brier kaybı, ilk adayın doğruluğu için ortalama kare hata olacak. Yeni kayıtta ilk aday her zaman yanlış. Olasılık düzeltmesi için grup 2'de pozitif eğimli lojistik dönüşüm kullan. Değişmeyen sıralamayla ham ve düzeltilmiş kaybı bildir.

## T04 • Eşik ve geriye dönük sınama

Tüm yeni güven yöntemlerinde grup 2'nin ana ve ters yönünde aynı eşik geçerli olsun. Olağan ve hızı değiştirilmiş sorguların her yönünde en çok 12/240 yanlış yeni ve temiz her yönde en çok 4/80 yanlış yeni kabulüne izin ver. Toplam doğruluğu en yüksek yapan eşiği seç. Eşitlikte önce daha az yanlış yeni, ardından daha sıkı eşik. Ortak hedef iki koşulun her birinde en az 192/240 doğru kabul ve aynı hata sınırlarıdır. Koşula göre ayrı ayar yapılmaz.

Her kolda ilk doğru, doğru kabul, yanlış eski adres, ret, yanlış yeni kabul, doğru adayın reddi ve toplam doğrular sayılacak. Önceki ana yöntem ile eşlenmiş düzelen ve bozulanlar ayrıca kaydedilecek. Sonuçlar görüldükten sonra eklenen kontroller ayrı gösterilecek.
