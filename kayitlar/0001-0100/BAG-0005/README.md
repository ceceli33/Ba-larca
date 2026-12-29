# Bağlarca · BAG-0005 · Hata, eksik duyular ve seçici bellek

Başlangıç 28 Aralık 2026 · Derin Kod Araştırma Hattı · 10 CPU turu · 3 uzman ajan ve ortak deney yürütücüsü

**Önerim, kayıtlı iz, içeriden tahmin ve sonradan gelen gözlemi birbirinden ayırmak.** Bir duyudan üretilen diğer duyuyu yeni kanıt saydığımızda, sistem kendi ilk tahminini tekrar tekrar doğrulayabiliyor. Belleğin bir başka yararlı işlevi de iki kayıtta ortak olan ipucunu kullanarak yeni bir ilişki kurmak. Bu işlemin hipokampüs benzeri tek bir merkezde bulunması gerektiğine dair sonuç yok.

[Ortak deney raporu](merkez/RAPOR.md) · [Plan](PLAN.md) · [Veriler ve lisanslar](veri/VERI.md) · [Yeniden çalıştırma](tekrarla.py)

| Tur | Ne öğrendik? | Kanıt |
|---|---|---|
| T01 | BAG-0004'ün yeniden üretilen modeli ve 16 baytlık anıları birebir eşleşti. | [Merkez](merkez/RAPOR.md) |
| T02 | Yüksek güven, yanlış cevabı dışlamıyor. İlk ağ 801 sorguda 232 kez yanıldı. | [Hata](hata/RAPOR.md) |
| T03 | Aynı 160 uyarıyla, ham güven 103, öğrenilen başlık 149 hata yakaladı. Basit sınıf ortalaması karşılaştırması 145 hatayı yakaladı. | [Hata sayımları](hata/sonuc.json) |
| T04 | Yapay çiftlerde ortak 12 bit öğrenildi. Yeni olayın bağımsız 16 biti şans düzeyinde kaldı. | [Duyu](duyu/RAPOR.md) |
| T05 | Tahmini gözlem olarak tekrar yazmak gerçek düzeltmeyi geciktirdi. Kaynağı deneyci işaretledi. | [Duyu sayımları](duyu/sonuc.json) |
| T06 | Dört bayta konacak bölgeyi ödülle öğrenen ağ hedefi 3.066/4.096 buldu. | [Dikkat](dikkat/RAPOR.md) |
| T07 | Komut değişince okuyucu 23.592 mevcut biti kullanamadı. Ek deneyde seçimler iyileşti, benzer çeldirici sorunlu kaldı. | [Dikkat sayımları](dikkat/sonuc.json) |
| T08 | Dört gruptaki yanlış kabuller 90'dan 33'e indi. Doğru anı kabulü 312'den 275'e düştü. İki başarı ölçütü de kaçtı. | [Merkez sayımları](merkez/sonuc.json) |
| T09 | Yazı → ses → yapay yer bağlantısıyla 300/320 doğru. Puan eşitliklerini reddedince 296 doğru. | [Sıra denetimi](merkez/denetim.json) |
| T10 | Sesle 505, 160 ek görüntüyü kazanç tahminiyle seçince 554, sonradan denenmiş belirsizlik seçimiyle 568 doğru karar. Toplam 640. | [Ayrı sayım](merkez/secim.json) |

Dört ayrı düzenek kullanıldı. Hata, seçici kayıt ve duyusal tamamlama aynı anda çalışan tek bir öğrenciye henüz bağlanmadı. Merkez deneyinde el yazıları ve sesler gerçek, eşleşmeleri yapay. Duyu ve dikkat deneyleri kontrollü benzetimler. Proje, sinirsel bilinç veya insanlarda zekânın yeri hakkında iddiada bulunmaz. Ana sonuçlar ve ilk çalıştırmadan sonra eklenen denetimler her raporda ayrılır.

## Yeniden çalıştırma

Komutları bu belgenin bulunduğu BAG-0005 dizininde çalıştırın. Deneyler Linux üzerinde Python 3.12.16 ile CPU’da sınandı. İlk çalıştırmada betik FSDD v1.0.10 arşivini GitHub’dan indirir. Gereken 160 ses kaydının Git özetlerini doğrular ve bu açık kayıtları kullanıcı önbelleğinde tutar. Çevrimdışı kullanımda `FSDD_RECORDINGS` ortam değişkenine özgün WAV dosyalarının bulunduğu `recordings` dizininin tam yolunu verin. Bu değişken tanımlandığında eksik veya farklı dosya varsa işlem durur.

```sh
python3 -m pip install -r requirements.txt
python3 -B tekrarla.py
```

Betik varsa SHA256SUMS listesini doğrular. BAG-0004’te yayımlanmış iki özellik tablosunu kullanır. Son 160 kaydın özelliklerini geçici dizinde üretir ve tablonun SHA-256 özetini denetler. Sonra dört ana deney, ek denetimler ve bağımsız sayım geçici dizinde çalışır. Altı JSON dosyası bayt düzeyinde karşılaştırılır. Model özeti, kayan nokta işlemlerinin sırasına ve doğrusal cebir kitaplığına duyarlıdır. Farklı bir platformda özet farkı çıkarsa dosya bütünlüğü ile yeniden hesaplanan sonucu ayrı inceleyin. Ek sayımlar T08 ve T10'un eğitim kodunu paylaşır, sınama okuması ayrıdır.

## Mühendislik kararı

BAG-0004'ün okuyucusunu koruyalım. Ek gerçek bilgiye ne zaman başvurulacağını seçmek için öğrenilen risk değerini kullanalım. Bir sonraki sınamada yeni ve benzer iki olayla, aynı olayın iki bozuk ölçümünü ayırmayı deneyelim. Sorunun hangi ayrıntıyla çözüleceği bilinmediğinde ikinci bir bölgeye az miktarda yer ayırmayı karşılaştıralım. Başarıyı doğru anıyı koruma, yanlış kabul, ek istek ve toplam baytla birlikte ölçelim.

Bu paket kodu, yöntemleri, sonuçları ve açık veri ölçülerini içerir. Kaynak konuşma dalgaları, eğitilmiş ağırlık dosyaları, kişisel klasör adresleri veya erişim bilgileri yoktur. Telefon, enerji, sürekli çalışma süresi ve tam bir fotoğrafın yeniden kurulması ölçülmedi.
