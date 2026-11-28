# Bağlantı listesi

Breadboard'da kullanılan hatlar: kırmızı **(+) hat** = 12 V (acil stop'tan önce), mavi **(−) hat** = GND. Ortadaki sıralardan ikisi adlandırıldı: **X** (röle çıkışı, korumalı 12 V) ve **VM** (diyottan sonra, sürücü beslemesi).

## Güç ve acil durdurma

| Nereden | Nereye | Not |
|---|---|---|
| DC jak + | (+) hat | 12 V adaptör |
| DC jak − | (−) hat | |
| (+) hat | Acil stop butonu, orta sütun | 6 bacaklı buton, tek sıra kullanılır |
| Acil stop, NC kenar sütunu | Röle COM (orta klemens) | Buton basılı değilken orta ile bağlı olan kenar |
| Reset butonu, 1. bacak | Röle COM (orta klemens) | Kırmızı, 2 bacaklı, basınca kapanan |
| Reset butonu, 2. bacak | Röle NO (sol klemens) | |
| Röle NO (sol klemens) | X sırası | |
| Röle modülü VCC | X sırası | |
| Röle modülü IN | X sırası | Bu modül IN'e gerilim gelince çekiyor |
| Röle modülü GND | (−) hat | |
| Röle NC (sağ klemens) | boş | |

## İkinci röle (motor hattını kesen kontak)

Acil stop'ta yazılımdan bağımsız durma süresini 20 ms'nin altına indirmek için motor hattına ikinci bir röle kontağı seri girer. Elde tek kontaklı (JQC-3F, 1 değiştirmeli) röle modülü olduğu için ikinci kontak, ikinci bir röle modülüyle sağlanır.

| Nereden | Nereye | Not |
|---|---|---|
| 2. röle modülü VCC | X sırası | 1. röleyle aynı bobin hattı |
| 2. röle modülü IN | X sırası | |
| 2. röle modülü GND | (−) hat | |
| L298N OUT1 | 2. röle COM | |
| 2. röle NO | Motorun 1. ucu | Röle çekikken motor bağlı, bırakınca açık |
| L298N OUT2 | Motorun 2. ucu | Doğrudan |
| 2. röle NC | boş | |

## Motor beslemesi

| Nereden | Nereye | Not |
|---|---|---|
| X sırası | 1N5819, çizgisiz uç | |
| 1N5819, çizgili uç | VM sırası | |
| VM sırası | L298N +12V | |
| L298N GND | (−) hat | |
| L298N +5V | boş | |
| L298N OUT1 / OUT2 | Motorun iki ucu (OUT1 2. röle kontağı üzerinden) | Ters dönerse yazılımda düzeltilir; motor uçlarına 100 nF |
| L298N OUT3 / OUT4 | boş | |

## İzleme ve STM32

| Nereden | Nereye | Not |
|---|---|---|
| X sırası | 10 kΩ → M sırası | |
| M sırası | 3,3 kΩ → (−) hat | 12 V → ≈ 2,98 V |
| M sırası | STM32 PA1 | Acil stop izleme |
| L298N ENA (jumper çıkarılmış, IN1 sırasındaki pin) | STM32 PE9 | PWM. Alttaki 5V pinine bir şey takılmaz |
| L298N IN1 | STM32 PE10 | |
| L298N IN2 | STM32 PE11 | |
| STM32 GND | (−) hat | Ortak toprak |
| Potansiyometre, kenar bacak | STM32 3V | 5V'a bağlanmaz |
| Potansiyometre, orta bacak | STM32 PA2 | Açı sinyali |
| Potansiyometre, diğer kenar | STM32 GND | |
| STM32 mini-USB | Bilgisayar | Programlama ve güç |

## İlk test (STM32'siz)

1. Acil stop yukarıdayken reset'e bas, bırak: röle çeker ve kendini tutar, LED yanık kalır.
2. Acil stop'a bas: röle bırakır.
3. Acil stop'u bırak: reset'e basılana kadar güç gelmez.
