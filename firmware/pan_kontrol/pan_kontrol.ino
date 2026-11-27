/*
  Çelikkubbe pan ekseni: konum kontrolü + acil durdurma izleme
  Kart: STM32F407G-DISC1 (STM32duino çekirdeği)
  Arduino IDE ayarları:
    Kart: "Discovery" -> "STM32F407G-DISC1"
    USB support: "CDC (generic 'Serial' supersede U(S)ART)"   (Serial, CN5 micro-USB üzerinden)
    Upload method: "STM32CubeProgrammer (SWD)"                 (CN1 mini-USB, ST-LINK)

  Bağlantılar (docs/baglanti_listesi.md):
    PA2  <- potansiyometre orta bacak (açı)
    PA1  <- X hattı bölücü (10k / 3,3k)
    PE9  -> L298N ENA (PWM)
    PE10 -> L298N IN1
    PE11 -> L298N IN2

  Algoritma, dijital ikizdekiyle (index.html, sim/sim.py) aynıdır.

  Seri komutlar (115200, satır sonu \n):
    G <açı>      hedef açıya git (ör. G 45)
    S            yazılımsal dur (hedef = mevcut açı)
    K <açı>      kalibrasyon noktası ekle: ibre ölçekte <açı>'yı gösterirken gönder
    KS           kalibrasyon tablosunu yazdır
    KC           kalibrasyonu sil
    L 1 / L 0    kayıt (CSV) aç / kapat
    P            durum satırı
*/

// ---------- pinler ----------
const int PIN_POT = PA2, PIN_X = PA1, PIN_EN = PE9, PIN_IN1 = PE10, PIN_IN2 = PE11;

// ---------- ayarlar ----------
const float POT_SPAN = 270.0;       // potansiyometrenin elektriksel açısı (derece)
const int   ANGLE_SIGN = 1;         // açı ters sayıyorsa -1
const int   MOTOR_SIGN = 1;         // motor ters dönüyorsa -1
const float LIM = 90.0;             // yazılım sınırı
const float VMAX = 60.0;            // derece/s
const float ACC = 150.0;            // derece/s^2
const float UMAX = 0.5;             // en çok %50 PWM (TT motor 6 V)
const float KP = 0.06, KI = 0.4, KD = 0.0012, UFF = 0.12;
const float X_DIV = (10.0 + 3.3) / 3.3, X_OK = 6.0;   // bölücü oranı, eşik (V)
const uint32_t TS_US = 1000;        // 1 kHz

// ---------- durum ----------
float filt = 0, refAng = 0, target = 0, prevM = 0, integ = 0, u = 0, xV = 0;
bool hold = false, logOn = false;
uint32_t tNext = 0, tLog = 0;
const int NCAL = 12; float calM[NCAL], calT[NCAL]; int nCal = 0;

float rawAngle() {
  float a = (analogRead(PIN_POT) / 4095.0f) * POT_SPAN - POT_SPAN / 2;
  return ANGLE_SIGN * a;
}
float calibrated(float m) {                 // parçalı doğrusal kalibrasyon
  if (nCal < 2) return m;
  int i = 0; while (i < nCal - 2 && m > calM[i + 1]) i++;
  return calT[i] + (m - calM[i]) * (calT[i + 1] - calT[i]) / (calM[i + 1] - calM[i]);
}
void addCal(float trueDeg) {
  if (nCal >= NCAL) return;
  float m = filt; int i = nCal;
  while (i > 0 && calM[i - 1] > m) { calM[i] = calM[i - 1]; calT[i] = calT[i - 1]; i--; }
  calM[i] = m; calT[i] = trueDeg; nCal++;
}
void drive(float d) {                       // d: -UMAX..+UMAX
  d *= MOTOR_SIGN;
  digitalWrite(PIN_IN1, d > 0); digitalWrite(PIN_IN2, d < 0);
  analogWrite(PIN_EN, (int)(fabsf(d) * 1023));
}
float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
float sgn(float x) { return (x > 0) - (x < 0); }

void control() {
  filt += 0.15f * (rawAngle() - filt);
  float m = calibrated(filt);
  xV = analogRead(PIN_X) / 4095.0f * 3.3f * X_DIV;

  if (xV < X_OK) {                          // acil stop: güç yok -> PWM kapalı
    u = 0; integ = 0; hold = true; drive(0); return;
  }
  if (hold) {                               // güç geri geldi: kendiliğinden hareket yok
    hold = false; refAng = m; target = m;
    Serial.println("# guc geri geldi, yeni komut bekleniyor");
  }
  float tgt = clampf(target, -(LIM - 1), LIM - 1);
  float rem = tgt - refAng, v = fminf(VMAX, sqrtf(2 * ACC * fabsf(rem))), st = v * TS_US * 1e-6f;
  refAng += clampf(rem, -st, st);
  float e = refAng - m, d = (m - prevM) / (TS_US * 1e-6f); prevM = m;
  if (fabsf(tgt - m) < 0.25f && fabsf(refAng - tgt) < 1e-6f) { u = 0; integ = 0; drive(0); return; }
  integ = fabsf(e) < 2 ? clampf(integ + e * TS_US * 1e-6f, -5, 5) : 0;
  float c = KP * e + KI * integ - KD * d;
  if (fabsf(e) > 0.2f) c += sgn(e) * UFF;
  if (fabsf(m) > LIM + 0.5f) c = -sgn(m) * 0.15f;   // sınır dışı: geri çek
  u = clampf(c, -UMAX, UMAX);
  drive(u);
}

void command(String s) {
  s.trim(); if (!s.length()) return;
  if (s.startsWith("G ")) { target = s.substring(2).toFloat(); Serial.print("# hedef "); Serial.println(clampf(target, -(LIM - 1), LIM - 1)); }
  else if (s == "S") { target = calibrated(filt); refAng = target; }
  else if (s == "KS") { for (int i = 0; i < nCal; i++) { Serial.print("# kal "); Serial.print(calM[i], 2); Serial.print(" -> "); Serial.println(calT[i], 2); } }
  else if (s == "KC") { nCal = 0; Serial.println("# kalibrasyon silindi"); }
  else if (s.startsWith("K ")) { addCal(s.substring(2).toFloat()); Serial.print("# kal noktasi "); Serial.println(nCal); }
  else if (s.startsWith("L ")) { logOn = s.endsWith("1"); if (logOn) Serial.println("t_ms,hedef,refAng,aci,x_v,pwm"); }
  else if (s == "P") { Serial.print("# aci "); Serial.print(calibrated(filt), 2); Serial.print("  X "); Serial.print(xV, 2); Serial.print(" V  pwm "); Serial.println(u, 3); }
  else Serial.println("# komut: G <aci> | S | K <aci> | KS | KC | L 1/0 | P");
}

void setup() {
  pinMode(PIN_IN1, OUTPUT); pinMode(PIN_IN2, OUTPUT);
  analogReadResolution(12); analogWriteResolution(10); analogWriteFrequency(20000);
  drive(0);
  Serial.begin(115200);
  filt = rawAngle(); refAng = target = prevM = calibrated(filt);
  tNext = micros();
}

void loop() {
  if ((int32_t)(micros() - tNext) >= 0) { tNext += TS_US; control(); }
  if (logOn && millis() - tLog >= 20) {
    tLog = millis();
    Serial.print(tLog); Serial.print(','); Serial.print(target, 2); Serial.print(','); Serial.print(refAng, 2); Serial.print(',');
    Serial.print(calibrated(filt), 2); Serial.print(','); Serial.print(xV, 2); Serial.print(','); Serial.println(u, 3);
  }
  static String line;
  while (Serial.available()) { char c = Serial.read(); if (c == '\n') { command(line); line = ""; } else if (c != '\r') line += c; }
}
