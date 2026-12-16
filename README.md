# Çelikkubbe Pan Ekseni: Konum Kontrolü ve Güvenlik Alt Sistemi

KKÜ Elektrik-Elektronik Mühendisliği, Bitirme Projesi 2026-27 Güz
Nurullah Samed Mutlu · Danışman: Prof. Dr. Tolga Eren

**Dijital ikiz (simülasyon sayfası):** https://samedmtl.github.io/celikkubbe-pan-guvenlik/

## Proje

TEKNOFEST Çelikkubbe Hava Savunma Sistemleri yarışmasındaki nişan platformundan esinlenen, tek eksenli (pan) bir platformda geri beslemeli konum kontrolü ve yazılımdan bağımsız çalışan güvenlik alt sistemi.

## Kapsam (tek eksen)

Proje, STM32F407 tabanlı bir platformun yalnızca pan (yatay) ekseninde potansiyometre geri beslemeli konum kontrolünü ve bu eksene ait güvenlik alt sistemini kapsar. Güvenlik alt sistemi iki katmanlıdır:

1. **Donanımsal acil durdurma:** NC acil stop butonu ve kendini tutan röle, motor sürücüsünün beslemesini fiziksel olarak keser; ikinci bir röle kontağı motor hattını da doğrudan ayırır. Güç, reset butonuna basılmadan geri gelmez. Yazılım çökse de çalışır.
2. **Yazılım açı sınırı:** hedef açı ±89°'ye kırpılır, ±90,5° aşılırsa platform geri çekilir. Ayrıca yazılım, X hattını (röle çıkışı) PA1 üzerinden izler ve güç kesildiğinde PWM'i hemen kapatır. Güç geri geldiğinde sistem kendiliğinden hareket etmez, yeni komut bekler.

Tilt ekseni, atış mekanizması ve görüntü işleme kapsam dışıdır. Sivil kullanım örneği: bir güvenlik kamerasının ya da çevre sensörünün yasak bir yöne dönmesini engelleyerek yönlendirilmesi.

Proje bir **dijital ikiz** üzerinde yürütülüyor: düzeneğin (puzzle kutusu, TT motor + potansiyometre, L298N, röle modülü, STM32F4 Discovery), devrenin ve kontrol yazılımının simülasyon modeli. Başarı ölçütleri bu modelde test edildi (aşağıda).

## Başarı ölçütleri ve sonuçlar

Ölçümler, kontroldeki potansiyometreden bağımsız referans araçların modelleriyle yapılır: kapaktaki A3 açı ölçeği (R = 150 mm, 1° ≈ 2,6 mm, okuma hatası ±0,25°) ve iki kanallı osiloskop (CH1: acil stop çıkışı, CH2: motor uçları).

| Ölçüt | Hedef | Sonuç (dijital ikiz) |
|---|---|---|
| Açı hatası, ortalama mutlak (20 hedef × 3 tekrar) | ≤ 1,0° | 0,17° (9 noktalı kalibrasyonla), 3,3° (kalibrasyonsuz) |
| Tekrarlanabilirlik (3 tekrarın aralığı, ortalama) | ≤ 0,5° | 0,29° |
| Acil stop → motor akımı sıfır, yazılım çalışırken (30 deneme) | ≤ 20 ms, 30/30 | 0,2–1,2 ms, 30/30 |
| Acil stop → motor akımı sıfır, yazılım çökmüşken, ikinci röle kontağı ile (30 deneme) | ≤ 20 ms, 30/30 | 5,2–12,2 ms, 30/30 |
| Aynı test, ikinci kontak olmadan (ilk tasarım, karşılaştırma) | ≤ 20 ms, 30/30 | 17–38 ms, 6/30 (hedef sağlanmadı) |
| Güç kesildikten sonra kayma (60°/s) | ≤ 2° | ort. 0,26°, maks 0,32° (yazılım çökmüşken, ikinci kontakla maks 0,39°) |
| Yazılım sınırı aşımı (100 komut, ±95…150°) | ≤ 1°, 0/100 ihlal | aşım yok, 0/100 |

Ölçekteki sapma (s) açıya şöyle çevrilir:

$$\theta_{hata} = \frac{s}{R}\cdot\frac{180}{\pi}$$

![Simülasyon sonuçları](docs/simulasyon_sonuclari.png)

### Ölçüm planı ve istatistikler

Plan: 20 hedef (−80…+80°) × 3 tekrar = 60 konumlama; 30 + 30 + 30 acil durdurma (60°/s, rastgele an; yazılım çalışırken, yazılım çökmüşken ikinci kontaksız ve kontaklı); 100 sınır komutu (±95…150°). Ham veri: `sim/veri/konumlama.csv`, `acil_durdurma.csv`, `sinir.csv`. Aşağıdaki değerler bu dosyalardan hesaplanmıştır (n = deneme sayısı).

| Ölçüt | n | Ortalama | Standart sapma | En az | En çok | Hedef |
|---|---|---|---|---|---|---|
| Mutlak açı hatası, kalibrasyonlu (°) | 60 | 0,17 | 0,11 | 0,00 | 0,41 | ≤ 1,0 |
| Mutlak açı hatası, kalibrasyonsuz (°) | 60 | 3,32 | 0,27 | 2,65 | 3,94 | (karşılaştırma) |
| Tekrarlanabilirlik: hedef başına 3 tekrarın aralığı (°) | 20 | 0,29 | 0,13 | 0,13 | 0,71 | ortalama ≤ 0,5 |
| Kesilme süresi, yazılım çalışırken (ms) | 30 | 0,70 | 0,28 | 0,21 | 1,19 | ≤ 20 (30/30) |
| Kesilme süresi, yazılım çökmüş, 2. kontaksız (ms) | 30 | 24,71 | 4,72 | 17,32 | 37,91 | ≤ 20 (6/30) |
| Kesilme süresi, yazılım çökmüş, 2. kontaklı (ms) | 30 | 8,81 | 2,06 | 5,23 | 12,17 | ≤ 20 (30/30) |
| Durma sonrası kayma, 60°/s (°) | 30 | 0,26 | 0,04 | 0,19 | 0,32 | ≤ 2 |
| 90° üstü aşım (°, negatif = sınırın altında) | 100 | −1,12 | 0,05 | −1,20 | −0,99 | ≤ 1, 0/100 ihlal |

Yorum: Kalibrasyon hatayı 3,3°'den 0,17°'ye indirir; ortalama tekrarlanabilirlik hedefin altındadır, ancak tek bir hedefte 3 tekrarın aralığı 0,71°'ye çıkmıştır. Yazılım çalışırken durdurma hedefin çok altındadır. Yazılım çökmüşken yalnız besleme kesmek yetmez (ortalama 24,7 ms, hedef yalnız 6/30'da sağlandı); ikinci röle kontağıyla ortalama 8,8 ms ve 30/30 sağlanır. Bu son sonuç, modeldeki röle bırakma süresi varsayımına (5–12 ms) dayanır. Sonuçlar simülasyondandır.

### Dijital ikizden çıkan tasarım bulguları

1. **Potansiyometre kalibrasyonu şart.** Ucuz karbon potansiyometrenin doğrusalsızlığı (modelde ±4°) kalibrasyonsuz hatayı 3,3°'ye çıkarıyor. Açı ölçeği üzerinde 9 noktada (22,5° arayla) alınan kalibrasyon tablosu hatayı 0,17°'ye indiriyor.
2. **Acil stop beslemeyi doğrudan kesiyor.** NC buton X hattına seri bağlı olduğu için motor akımı basıştan ~1 ms içinde sıfırlanıyor. Röle bırakma süresi (5–12 ms) yalnızca kilitlemeyi etkiliyor.
3. **Yazılım çökmüşse ilk tasarımda durma 20 ms'yi aşıyor; ikinci röle kontağı bunu çözüyor.** Diyottan sonraki kondansatör (L298N kartındaki 220 µF) motoru bir süre daha besliyor: ilk tasarımda süre 17–38 ms (6/30 deneme ≤ 20 ms), harici 470 µF ile 34–61 ms. Harici kondansatör bu yüzden devreden çıkarıldı. İkinci bir röle kontağı motor hattını bobin bırakınca doğrudan açınca süre 5,2–12,2 ms'ye indi (30/30). Bu süre büyük ölçüde rölenin bırakma süresine (5–12 ms) eşit, yani modelin bu değere dayandığı not edilmeli. Elde tek kontaklı röle modülü olduğu için ikinci kontak ikinci bir röle modülüyle sağlanır (bkz. [bağlantı listesi](docs/baglanti_listesi.md)).
4. **Kayma hıza bağlı.** 120°/s'de kayma ~0,8°'ye çıkıyor. Platform hızı 60°/s ile sınırlandı.

Model parametreleri (motor, sürtünme, potansiyometre doğrusalsızlığı, röle süreleri) veri sayfalarından ve tipik değerlerden alındı. Parametre tablosu simülasyon sayfasında.

## Blok şema

![Blok şema](docs/blok_sema.svg)

| Blok | Girdi | İşlem | Çıktı |
|---|---|---|---|
| 1. Hedef açı | Kullanıcı komutu | ±89° kırpma, 60°/s hız ve 150°/s² ivme profili | Referans açı |
| 2. STM32F407 | Referans, süzülmüş açı, X hattı | 1 kHz PID + sürtünme ileri beslemesi | PWM ve yön |
| 3. L298N sürücü | PWM, yön, 12 V (X hattı) | Motoru sürme (PWM ≤ %50) | Motor gerilimi |
| 4. TT motor + ibre | Motor gerilimi | Pan ekseni döndürme (1:48) | İbre açısı |
| 5. Potansiyometre | Alt mil dönüşü | Gerilim bölme | ADC gerilimi (PA2) |
| 6. Kalibrasyon | ADC değeri | Dokuz noktalı tablo, filtre | Açı (°) |
| 7. Acil durdurma | Buton (NC), reset | Kendini tutan röle, 2. röle kontağı | X hattı ve motor hattı kesilir |

## Tasarlanan düzenek (dijital ikizde modellendi)

| Parça | Görevi |
|---|---|
| STM32F407G-DISC1 | PID konum kontrolü (1 kHz), PA2 potansiyometre, PA1 X hattı izleme, PE9 PWM (ENA), PE10/PE11 yön (IN1/IN2) |
| Çift milli TT redüktörlü motor (1:48) | Pan ekseni. Üst mil çubuğu (ibreyi), alt mil potansiyometreyi döndürür |
| 10 kΩ lineer potansiyometre | Açı algılayıcı (3V–GND, orta bacak PA2) |
| L298N motor sürücü | Motor sürme. PWM %50 ile sınırlı (TT motor 6 V) |
| 12 V röle modülü (JQC-3F) | Kendini tutan acil durdurma rölesi |
| 2. röle modülü (JQC-3F, aynı bobin hattı) | Motor hattını acil stop'ta doğrudan ayıran ikinci kontak |
| 6 bacaklı buton (NC) + kırmızı buton (NO) | Acil stop + reset |
| 1N5819 Schottky diyot | Motorun geri EMF'sinin röleyi tutmasını engeller |
| 10 kΩ / 3,3 kΩ bölücü | X hattını (12 V) PA1 için ~3 V'a düşürür |
| 12 V adaptör, breadboard, jumper kablolar | Güç ve bağlantı |
| A3 açı ölçeği ([PDF](docs/aci_olcegi_A3.pdf)), puzzle kutusu | Mekanik düzenek ve ölçüm referansı |

Bağlantıların tamamı: [docs/baglanti_listesi.md](docs/baglanti_listesi.md)

## İlk çalışan sürüm

Uçtan uca akış dijital ikizde çalışıyor: hedef açı komutu → ±89° kırpma ve hız/ivme profili → 1 kHz PID → L298N ve motor modeli → potansiyometre modeli (±4° doğrusalsızlık, 0,25° gürültü) → filtre ve dokuz noktalı kalibrasyon → açı. Acil durdurma zinciri (NC buton, kendini tutan röle, X hattı) aynı modelin içinde çalışıyor. Kod: `sim/sim.py` (Python) ve `index.html` (3B ikiz); ham çıktılar `sim/veri/`, grafik `docs/simulasyon_sonuclari.png`, ekran görüntüsü `docs/ikiz_3b.png`.

![3B dijital ikiz](docs/ikiz_3b.png)

İlk sonuçlar: ortalama mutlak açı hatası 0,17° (hedef ≤ 1,0°), tekrarlanabilirlik 0,29° (≤ 0,5°), yazılım çalışırken acil stop 0,2–1,2 ms (≤ 20 ms), yazılım sınırı ihlali 0/100.

Bilinen sorunlar: ilk tasarımda yazılım çökmüşken acil stop 17–38 ms çıktı ve 20 ms hedefini sağlamadı (30 denemede 6'sı); ikinci röle kontağı eklenince 5,2–12,2 ms oldu. Bu süre rölenin veri sayfasındaki bırakma süresine dayanır. Dişli boşluğu ve kontak sıçraması modellenmedi.

## Kurulum

Gereken: Python 3.10 veya üstü, `numpy` ve `matplotlib` (temiz bir kopyada Python 3.13, numpy 2.5.3, matplotlib 3.11.2 ile denendi). Donanım gerekmez.

```bash
git clone https://github.com/samedmtl/celikkubbe-pan-guvenlik
cd celikkubbe-pan-guvenlik/sim
pip install numpy matplotlib
python3 sim.py      # testleri koşturur (yaklaşık 30 sn), sonuc.json ve veri/*.csv üretir
python3 plot.py     # grafikleri üretir (simulasyon_sonuclari.png)
```

3B dijital ikiz için kurulum gerekmez: [samedmtl.github.io/celikkubbe-pan-guvenlik](https://samedmtl.github.io/celikkubbe-pan-guvenlik) sayfasını tarayıcıda açın.

## İlk çıktı

`python3 sim.py` bittiğinde `sonuc.json` içinde şu değerler görülmelidir (rastgele tohum sabit olduğu için aynı çıkar):

- Stop sonrası kayma, 60°/s: ortalama 0,26°, en çok 0,32°
- Yazılım sınırı ihlali: 0 / 100
- Kalibrasyonlu açı hatası 0,17°, acil durdurma süreleri `veri/acil_durdurma.csv` içinde

## Depo içeriği

| Yol | İçerik |
|---|---|
| `index.html` | Dijital ikiz: 3B düzenek, canlı devre şeması, sanal osiloskop, doğrulama testleri (GitHub Pages ile yayında) |
| `sim/sim.py` | Aynı modelin Python sürümü: testleri çalıştırır, `sonuc.json` ve ham verileri üretir |
| `sim/plot.py` | Sonuç grafiği |
| `sim/veri/*.csv` | Ham deneme verileri: konumlama (60), acil durdurma (30), sınır (100) |
| `firmware/pan_kontrol/pan_kontrol.ino` | STM32F407 yazılımı: 1 kHz PID, 9 noktaya kadar kalibrasyon, ±89° yazılım sınırı, X hattı izleme, seri komutlar ve CSV kaydı |
| `docs/devre_semasi.svg` | Acil durdurma ve sürücü devre şeması |
| `docs/` | Açı ölçeği, sonuç grafiği, devre şeması, bağlantı listesi |

Ayrıntılar için aşağıdaki Kurulum bölümüne bakın.

## STM32 yazılımı

Kontrol algoritması dijital ikizdekiyle aynıdır. Arduino IDE + STM32duino ile yüklenir:

- Kart: Discovery → STM32F407G-DISC1
- USB support: CDC (generic 'Serial' supersede U(S)ART). Seri bağlantı CN5 micro-USB üzerinden.
- Upload method: STM32CubeProgrammer (SWD). Yükleme CN1 mini-USB (ST-LINK) üzerinden.

Seri komutlar (115200): `G <açı>` hedefe git, `S` dur, `K <açı>` kalibrasyon noktası ekle (ibre ölçekte o açıyı gösterirken), `KS` / `KC` kalibrasyonu göster / sil, `L 1` / `L 0` CSV kaydı, `P` durum. Motor ya da açı ters yöne çalışırsa koddaki `MOTOR_SIGN` / `ANGLE_SIGN` değerini −1 yap.

![Devre şeması](docs/devre_semasi.svg)

## Benzer çalışmalar

| Çalışma | Eksen sayısı | Güvenlik yöntemi | Ölçüt | Değer | Bu projeden farkı |
|---|---|---|---|---|---|
| Selverajoor, *Control of Movable Platform for Surgical Illumination System*, UTeM lisans bitirme, 2017 ([PDF](https://core.ac.uk/download/276550577.pdf)) | 2 (pan-tilt) | Belirtilmemiş (acil durdurma / uç anahtarı yok) | 45° hedefte açı hatası | %1,5 (≈ 0,7°) | Servo motor; güvenlik alt sistemi yok |
| Maung, Latt, Nwe, *DC Motor Angular Position Control using PID Controller with Friction Compensation*, IJSRP 8(11), 2018 ([DOI](https://doi.org/10.29322/IJSRP.8.11.2018.p8321)) | 1 | Belirtilmemiş | Basamak yanıtı oturma süresi; enkoder çözünürlüğü | 0,5 s; çıkış milinde tur başına 640 sayım | Enkoderli DC motor ve PID benzer; acil durdurma ve açı sınırı yok |
| Mann, Clymer, Huang, *Remote Touchscreen Controlled Defense Turret*, UCF Senior Design, 2011-12 ([PDF](https://ece.ucf.edu/seniordesign/fa2011sp2012/g11/4915.pdf)) | 2 (pan-tilt) | Yalnız lazer güvenliği; acil durdurma / uç anahtarı / atışa yasak bölge yok | Hareket aralığı; yeniden konumlanma gecikmesi | Yatay 45°, düşey 85°; ≥ 15 ms | Servo ile açık çevrim; enkoder geri beslemesi ve güvenlik zinciri yok |

**Literatür özeti:** İncelenen üç çalışma da pan-tilt ya da tek eksenli konum kontrolü üzerinde duruyor ve başarıyı açı hatası, oturma süresi ya da hareket aralığı gibi ölçütlerle veriyor. Selverajoor (2017) 45°'lik hedefte %1,5 açı hatası, Maung ve arkadaşları (2018) enkoderli DC motorda 0,5 s oturma süresi bildiriyor; bu değerler bu projedeki ≤ 1,0° açı hatası hedefi için makul bir çerçeve sunuyor. Üç çalışmanın hiçbirinde donanımsal acil durdurma ya da durma süresi ölçümü yer almıyor. Bu proje, konum kontrolünü yazılımdan bağımsız bir güvenlik zinciriyle birleştirip bu zincirin performansını sayısal olarak ölçerek bu boşluğa katkı sunmayı amaçlıyor.

### Science AI taraması (Aşama 5)

Arama: *position control emergency stop safety embedded* (Science AI Research Gap Finder, 27.11.2026). Konu açıldı: 8 makalelik karşılaştırma tablosu ve 5 açık boşluk.

| Çalışma | Yıl | Yayın | Konu | Bildirilen ölçüt / değer | Bu projeye yakınlığı |
|---|---|---|---|---|---|
| HALO: Fault-Tolerant Safety Architecture for High-Speed Autonomous Racing | 2026 | ACM Trans. on Cyber-Physical Systems | Otonom yarış aracında hataya dayanıklı güvenlik mimarisi | EKF konum kestirimi 100 Hz, GNSS 20 Hz | En yakın: güvenlik mimarisini kontrol sisteminden ayırıyor |
| An Intelligent In-Cabin Health Monitoring and Automated Emergency Response System Using Real-Time Data Analysis | 2026 | IJRASET | Sürücü sağlığına göre otomatik acil müdahale (ESP32) | Hız düşürme motor sürücüsüyle | Acil durdurma eylemi var, durma süresi ölçülmemiş |
| Edge-based danger detection system using phrase recognition on STM32 microcontroller with FreeRTOS and GSM communication | 2026 | Discover Electronics | STM32 üzerinde yerel tehlike algılama | Doğruluk %73,3, ret oranı %96,7, güç 0,708 W | Aynı mikrodenetleyici ailesi; algılamadan eyleme gecikme ölçülmemiş |
| A Multi-Controller Embedded Intelligent Crane System with Integrated Fire Safety for Light-Load Material Handling | 2026 | Sensors | Gömülü vinç sistemi + yangın güvenliği | Verim artışı %29,6, alarm ve söndürme (30 ± 5) s | Konum/hareket kontrolü + güvenlik modülü birlikte |
| Smart Emergency Helmet for Accident Detection and Alert System Using GPS and GSM | 2026 | IJRASET | Kaza algılama ve uyarı | Eşik tabanlı tetikleme | Güvenlik tetiklemesi, kontrol döngüsü yok |

Tablodaki diğer üç çalışma (sürücü performansı değerlendirme, kadın güvenliği uyarı sistemi, tünel boşluk tespiti) yalnızca algılama/uyarı odaklı olduğu için karşılaştırmaya alınmadı.

**Science AI'ın açık boşlukları ve bu projenin karşılığı:**

1. *Güvenli durdurma eylemleri (motor sürücüsüyle hız düşürme vb.) doğrulanmış bir kontrol döngüsü ya da hata toleransı analizi olmadan uygulanıyor; sensör hatası veya iletişim kopması altında davranış değerlendirilmemiş.* → Bu proje acil durdurmayı yazılımdan bağımsız donanımla yapıyor ve "yazılım çökmüş" senaryosunu ayrıca test ediyor.
2. *Güvenilirlik çok küçük örneklemlerle (18 senaryo, n = 4 tekrar, 11 senaryo) değerlendirilmiş; durdurma eylemlerinin hata oranı istatistiksel olarak karakterize edilmemiş.* → Bu projede 30 + 30 acil durdurma, 60 konumlama ve 100 sınır denemesi tanımlı.
3. *Kısıtlı bir mikrodenetleyicide algılamadan eyleme geçen gecikmenin otomatik acil durdurmaya etkisi değerlendirilmemiş.* → Bu projenin ana ölçütlerinden biri basıştan motor akımının kesilmesine kadar geçen süre (osiloskopla).
4. *Hataya dayanıklı mimariler yalnız yüksek hızlı yarışta gösterilmiş; diğerleri küçük tezgâh testleriyle sınırlı.*
5. *Acil tetikleme sabit eşiklerle yapılıyor; uyarlanır eşik değerlendirilmemiş.* (Bu proje kapsamı dışında.)

**Literatür özeti:** Science AI taramasında bulunan sekiz çalışma, gömülü güvenlik sistemlerini çoğunlukla algılama ve uyarı tarafından ele alıyor; güvenli durdurma eylemi, çalışmaların çoğunda doğrulanmamış basit bir aktüatör komutu olarak kalıyor. Bu projeye en yakın çalışma, güvenlik mimarisini kontrol sisteminden ayıran HALO (2026), ancak otonom yarış aracı gibi büyük ölçekli bir platformda. STM32 üzerinde tehlike algılayan çalışma (2026) doğruluk ve güç tüketimini ölçerken algılamadan eyleme geçen gecikmeyi ölçmüyor; vinç çalışması (2026) ise yangın güvenliği için (30 ± 5) s'lik bir müdahale süresi bildiriyor. Çalışmaların hiçbiri, yazılım çöktüğünde bile çalışan donanımsal bir durdurmanın gecikmesini ve sonrasındaki kaymayı tekrarlı denemelerle ölçmüyor. Bu proje, tek eksenli konum kontrolünü yazılımdan bağımsız bir acil durdurma zinciriyle birleştirip durma süresini, kaymayı ve sınır aşımını tanımlı deneme sayılarıyla ölçerek bu boşluğa katkı sunuyor.

Kaynaklar:

- Harder, A., Kulkarni, A., Behl, M., *HALO: Fault-Tolerant Safety Architecture For High-Speed Autonomous Racing*, ACM Transactions on Cyber-Physical Systems, 2026.
- Borule, S., Borse, P., Godbole, V., Lokhande, G., Waje, K., Kuchekar, N., *An Intelligent In-Cabin Health Monitoring and Automated Emergency Response System Using Real-Time Data Analysis*, International Journal for Research in Applied Science and Engineering Technology, 2026.
- Rou, H. Y., Nugroho, H., *Edge-based danger detection system using phrase recognition on STM32 microcontroller with FreeRTOS and GSM communication*, Discover Electronics, 2026.
- Huang, Z., Song, J., Shi, Y., Zhang, H., Wang, C., Chen, P., Shuai, C., *A Multi-Controller Embedded Intelligent Crane System with Integrated Fire Safety for Light-Load Material Handling*, Sensors, 2026.
- Wanjale, S., Awad, A., Vikhankar, S., Chippalkatti, P., *Smart Emergency Helmet for Accident Detection and Alert System Using GPS and GSM*, International Journal for Research in Applied Science and Engineering Technology, 2026.

## Tasarım değişiklikleri (Aşama 4'ten bu yana)

| Önce | Şimdi | Neden |
|---|---|---|
| ESP32 | STM32F407G-DISC1 | donanımsal zamanlayıcılar ve kesin zamanlı kontrol döngüsü |
| 25GA-370 enkoderli motor | Çift milli TT motor + 10 kΩ potansiyometre | Enkoderli motor yerelde bulunamadı; potansiyometre mutlak açı veriyor |
| TB6612FNG | L298N | Yerelde bulunabilirlik |
| Yazılım + uç anahtarı (iki katmanlı sınır) | Yazılım sınırı + X hattı izleme | Kurulumun sadeleştirilmesi; uç anahtarları yedekte, ileride eklenebilir |
| R = 300 mm açı ölçeği | R = 150 mm, A3 | Kapak boyutu (34 × 26 cm) |
| Harici 470 µF kondansatör | Kaldırıldı | Dijital ikizde yazılımsız durma süresini uzattığı görüldü |
| Tek röle kontağı | + İkinci röle kontağı (motor hattı) | Yazılım çökmüşken durma süresi 17–38 ms'den 5,2–12,2 ms'ye indi |

## Durum ve sıradaki adımlar

- [x] Konu, kapsam ve ölçütler
- [x] Benzer çalışmalar
- [x] Tasarım: devre, mekanik düzenek, bağlantı listesi
- [x] Dijital ikiz ve simülasyonla doğrulama
- [x] STM32 yazılımı (PID, kalibrasyon, sınır, X hattı izleme)
- [x] Rapor ([PDF](docs/Celikkubbe_Pan_Ekseni_Bitirme_Raporu.pdf)) ve poster ([PDF](docs/Celikkubbe_Pan_Ekseni_Poster.pdf))
