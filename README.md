# Çelikkubbe Pan Ekseni: Konum Kontrolü ve Güvenlik Alt Sistemi

KKÜ Elektrik-Elektronik Mühendisliği, Bitirme Projesi 2026-27 Güz
Nurullah Samed Mutlu

## Proje

TEKNOFEST Çelikkubbe Hava Savunma Sistemleri yarışmasındaki nişan platformundan esinlenen, tek eksenli (pan) bir platformda enkoder geri beslemeli konum kontrolü ve yazılımdan bağımsız çalışan güvenlik alt sistemi.

## Kapsam (tek eksen)

Bu proje, ESP32 tabanlı bir platformun yalnızca pan (yatay) ekseninde enkoder geri beslemeli konum kontrolünü ve bu eksene ait güvenlik alt sistemini tasarlayıp ölçmeyi kapsar. Güvenlik alt sistemi, motor gücünü fiziksel olarak kesen donanımsal acil durdurmadan (mandallı buton ve kendini tutan röle) ve yazılım + uç anahtarıyla açı sınırlamadan oluşur. Tilt ekseni, atış mekanizması ve görüntü işleme bu aşamanın kapsamında değildir; tilt ekseni Bitirme 2'de isteğe bağlıdır. Sivil kullanım örneği: bir güvenlik kamerasının ya da çevre sensörünün yasak bir yöne dönmesini engelleyerek yönlendirilmesi.

## Başarı ölçütleri

Ölçümler, kontrolde kullanılan enkoderden bağımsız referans araçlarla yapılır.

| Ölçüt | Hedef değer | Referans araç | Nasıl ölçülür |
|---|---|---|---|
| Hedef açıya göre açı hatası | Ortalama mutlak hata ≤ 1,0°, tekrarlanabilirlik ≤ 0,5° (20 hedef × 3 tekrar) | Mile bağlı işaretçi + basılı açı ölçeği (R = 300 mm) | Platform hedef açıya gönderilir, işaretçinin ölçekte gösterdiği açı okunur |
| Acil durdurma sonrası durma süresi | Butona basıştan motor geriliminin sıfırlanmasına ≤ 20 ms (30/30 deneme); durma sonrası kayma ≤ 2° | Osiloskop (kanal 1: buton hattı, kanal 2: motor uçları) + açı ölçeği | Motor ___ hızında dönerken butona basılır, iki kanal arasındaki süre okunur |
| Sınır açısını aşma | Yazılım sınırı: ≤ 1° (0/100 ihlal); yalnız uç anahtarı (yazılım limiti kapalı): ≤ 3° (20/20 deneme) | Basılı açı ölçeği | Platform sınır açısına (±___°) sürülür, sınırın ne kadar aşıldığı okunur |

Ölçekteki sapma (s) açıya şöyle çevrilir:

$$\theta_{hata} = \frac{s}{R}\cdot\frac{180}{\pi}$$

Hedef değerler öğrenci projesi için önerilen değerlerdir; aşağıdaki benzer çalışmalar ve ilk ölçümlerle doğrulanacaktır.

## Benzer çalışmalar

| Çalışma | Eksen sayısı | Güvenlik yöntemi | Ölçüt | Değer | Bu projeden farkı |
|---|---|---|---|---|---|
| Selverajoor, *Control of Movable Platform for Surgical Illumination System*, UTeM lisans bitirme, 2017 ([PDF](https://core.ac.uk/download/276550577.pdf)) | 2 (pan-tilt) | Belirtilmemiş (acil durdurma / uç anahtarı yok) | 45° hedefte açı hatası | %1,5 (≈ 0,7°) | Servo motor; güvenlik alt sistemi yok |
| Maung, Latt, Nwe, *DC Motor Angular Position Control using PID Controller with Friction Compensation*, IJSRP 8(11), 2018 ([DOI](https://doi.org/10.29322/IJSRP.8.11.2018.p8321)) | 1 | Belirtilmemiş | Basamak yanıtı oturma süresi; enkoder çözünürlüğü | 0,5 s; çıkış milinde tur başına 640 sayım | Enkoderli DC motor ve PID benzer; acil durdurma ve açı sınırı yok |
| Mann, Clymer, Huang, *Remote Touchscreen Controlled Defense Turret*, UCF Senior Design, 2011-12 ([PDF](https://ece.ucf.edu/seniordesign/fa2011sp2012/g11/4915.pdf)) | 2 (pan-tilt) | Yalnız lazer güvenliği; acil durdurma / uç anahtarı / atışa yasak bölge yok | Hareket aralığı; yeniden konumlanma gecikmesi | Yatay 45°, düşey 85°; ≥ 15 ms | Servo ile açık çevrim; enkoder geri beslemesi ve güvenlik zinciri yok |

**Literatür özeti:** İncelenen üç çalışma da pan-tilt ya da tek eksenli konum kontrolü üzerinde duruyor ve başarıyı açı hatası, oturma süresi ya da hareket aralığı gibi ölçütlerle veriyor. Selverajoor (2017) 45°'lik hedefte %1,5 açı hatası, Maung ve arkadaşları (2018) enkoderli DC motorda 0,5 s oturma süresi bildiriyor; bu değerler bu projedeki ≤ 1,0° açı hatası ve basamak yanıtı hedefleri için makul bir çerçeve sunuyor. Üç çalışmanın hiçbirinde donanımsal acil durdurma, uç anahtarıyla açı sınırlama ya da durma süresi ölçümü yer almıyor; UCF taret projesinde güvenlik yalnızca lazer gücüyle sınırlı. Bu proje, konum kontrolünü yazılımdan bağımsız bir güvenlik zinciriyle birleştirip bu zincirin performansını sayısal olarak ölçerek bu boşluğa katkı sunmayı amaçlıyor.

## Malzeme durumu

| Malzeme | Durum |
|---|---|
| ESP geliştirme kartı (model: ___) | Elimde |
| Enkoderli redüktörlü DC motor (12 V, 25GA-370) | Yolda |
| TB6612FNG motor sürücü | Yolda |
| Mandallı acil durdurma butonu (NC) + reset butonu | Yolda |
| SRD-12VDC-SL-C röle (1 yedek) | Yolda |
| Mikro switch / uç anahtarı (2 yedek) | Yolda |
| Diyot, sigorta, direnç, klemens, pertinaks | ___ |
| Mekanik parçalar (MDF, rulman, vida) | ___ |
| 12 V güç kaynağı | Laboratuvar güç kaynağı kullanılacak |
| Osiloskop | Bölüm laboratuvarı |

## Sıradaki adım

1. Malzemeler gelince enkoder okumasını çalıştırmak; tur başına sayımı ve dişli boşluğunu ölçmek.
2. Acil durdurma zincirini (mandallı buton, kendini tutan röle, reset) breadboard üzerinde kurup ilk durma süresi ölçümlerini yapmak.
3. Basılı açı ölçeğini hazırlayıp pan ekseni için PID konum kontrolünü denemek.
