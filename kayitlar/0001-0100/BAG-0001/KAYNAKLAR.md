# BAG-0001 hangi çalışmalara dayanıyor?

Bu kaydı bağımsız çalıştırmak için iki önceki deneye ait küçük bir kaynak kümesi yeterli. Aşağıdaki dosyalar pakete dahildir.

| Kaynak | Bu kayıttaki görevi | Dosyalar |
|---|---|---|
| [AVUL](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-) T100 | Renk, şekil ve ses üreten iki benzetim modülü. DK-T02 bu kodun içerik özetlerini denetler. | [vision.py](kaynak/vision.py) ve [hearing.py](kaynak/hearing.py) |
| AVUL piksel ve ses pilotu | DK-T01 önceki beş ölçümü yineler. DK-T03 öğrenilmiş izi sabit ölçülerle karşılaştırır. | [Tekrar betiği](kaynak/pilot/dogrula.py), [piksel](kaynak/pilot/piksel/) ve [zaman](kaynak/pilot/zaman_piksel/) |

Kaynak programlar Mustafa Akbaş’ın önceki araştırma kolundan gelir. [AVUL lisansı](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/LICENSE.md) ve Bağlarca lisansının ticari kullanım koşulları aynıdır. Bağlarca'nın kendi kayıt ve sürüm sırası vardır. T100 adı burada yalnızca deneyin kökenini belirtir.

Sismoloji, koku devreleri ve gökbilimle ilgili yöntemlerin kaynakları ve uyarlama sınırları [alanlar arası deney raporunda](aykiri/README.md) yer alır. Sonuç dosyalarındaki ölçümler burada üretilen sentetik verilere aittir.
