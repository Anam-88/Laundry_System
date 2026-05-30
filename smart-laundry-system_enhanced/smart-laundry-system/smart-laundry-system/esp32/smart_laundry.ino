/*
 * Smart Laundry IoT Controller
 * Board: ESP32 Dev Module
 *
 * Hardware:
 *   OLED SSD1306 128x64 (I2C SDA=21, SCL=22)
 *   RGB LED            (R=25, G=26, B=27)  common-cathode
 *   Push Button        (GPIO 33, INPUT_PULLUP, also wake source)
 *   Buzzer             (GPIO 32)
 *
 * Flow:
 *   Boot -> connect WiFi -> poll /api/device-status
 *   When status == READY: OLED "WELCOME" then "READY", LED RED
 *   On button press: send WASHING -> LED YELLOW -> 10s simulated cycle
 *   Then send DONE -> LED GREEN, buzzer beeps -> deep sleep on button
 */

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// ---------- USER CONFIG ----------
const char* WIFI_SSID    = "YOUR_WIFI";
const char* WIFI_PASS    = "YOUR_PASSWORD";
const char* SERVER_BASE  = "http://YOUR_FLASK_HOST:5000"; // or https://your-app.onrender.com

// ---------- PINS ----------
#define PIN_R 25
#define PIN_G 26
#define PIN_B 27
#define PIN_BTN 33
#define PIN_BUZZ 32

// ---------- OLED ----------
#define SCREEN_W 128
#define SCREEN_H 64
Adafruit_SSD1306 oled(SCREEN_W, SCREEN_H, &Wire, -1);

// ---------- HELPERS ----------
void setLED(bool r, bool g, bool b) {
  digitalWrite(PIN_R, r ? HIGH : LOW);
  digitalWrite(PIN_G, g ? HIGH : LOW);
  digitalWrite(PIN_B, b ? HIGH : LOW);
}

void oledMsg(const String& title, const String& sub = "") {
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  oled.setTextSize(2);
  oled.setCursor(8, 12);
  oled.println(title);
  if (sub.length()) {
    oled.setTextSize(1);
    oled.setCursor(8, 44);
    oled.println(sub);
  }
  oled.display();
}

void buzz(int times) {
  for (int i = 0; i < times; i++) {
    tone(PIN_BUZZ, 1500, 150);
    delay(220);
  }
  noTone(PIN_BUZZ);
}

bool wifiConnect() {
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  oledMsg("WIFI", "connecting...");
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) {
    delay(300);
  }
  return WiFi.status() == WL_CONNECTED;
}

String fetchStatus() {
  if (WiFi.status() != WL_CONNECTED) return "";
  HTTPClient http;
  http.begin(String(SERVER_BASE) + "/api/device-status");
  int code = http.GET();
  String payload = (code == 200) ? http.getString() : "";
  http.end();
  return payload;
}

bool postStatus(const String& status, int orderId) {
  HTTPClient http;
  http.begin(String(SERVER_BASE) + "/api/update-status");
  http.addHeader("Content-Type", "application/json");
  String body = "{\"status\":\"" + status + "\",\"order_id\":" + String(orderId) + "}";
  int code = http.POST(body);
  http.end();
  return code >= 200 && code < 300;
}

// ---------- STATE MACHINE ----------
enum AppState { S_IDLE, S_READY, S_WASHING, S_DONE };
AppState state = S_IDLE;
int currentOrder = 0;

void enterReady(int orderId) {
  currentOrder = orderId;
  setLED(true, false, false); // RED
  oledMsg("WELCOME");
  delay(1500);
  oledMsg("READY", "Press button");
  state = S_READY;
}

void enterWashing() {
  setLED(true, true, false); // YELLOW (R+G)
  oledMsg("WASHING", "please wait");
  postStatus("WASHING", currentOrder);
  state = S_WASHING;

  // Simulated wash cycle
  for (int s = 10; s > 0; s--) {
    char buf[16]; sprintf(buf, "%ds left", s);
    oledMsg("WASHING", buf);
    delay(1000);
  }
}

void enterDone() {
  setLED(false, true, false); // GREEN
  oledMsg("DONE", "pickup ready");
  postStatus("DONE", currentOrder);
  buzz(3);
  state = S_DONE;
}

void goToSleep() {
  oledMsg("SLEEP", "tap btn to wake");
  delay(1000);
  setLED(false, false, false);
  oled.clearDisplay(); oled.display();
  esp_sleep_enable_ext0_wakeup((gpio_num_t)PIN_BTN, 0); // wake on LOW
  esp_deep_sleep_start();
}

// ---------- ARDUINO ----------
void setup() {
  Serial.begin(115200);

  pinMode(PIN_R, OUTPUT);
  pinMode(PIN_G, OUTPUT);
  pinMode(PIN_B, OUTPUT);
  pinMode(PIN_BTN, INPUT_PULLUP);
  pinMode(PIN_BUZZ, OUTPUT);
  setLED(false, false, false);

  Wire.begin(21, 22);
  if (!oled.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED init failed");
  }
  oledMsg("BOOT", "smart laundry");

  if (!wifiConnect()) {
    oledMsg("WIFI", "failed");
    delay(2000);
    goToSleep();
  }
  oledMsg("ONLINE", WiFi.localIP().toString());
  delay(1000);
}

void loop() {
  // Poll backend
  String payload = fetchStatus();
  if (payload.length()) {
    StaticJsonDocument<256> doc;
    if (deserializeJson(doc, payload) == DeserializationError::Ok) {
      bool active   = doc["active"]   | false;
      const char* s = doc["status"]   | "IDLE";
      int orderId   = doc["order_id"] | 0;

      if (state == S_IDLE && active && String(s) == "READY") {
        enterReady(orderId);
      }
    }
  }

  // Button handling
  if (state == S_READY && digitalRead(PIN_BTN) == LOW) {
    delay(50);
    if (digitalRead(PIN_BTN) == LOW) {
      enterWashing();
      enterDone();
      delay(3000);
      state = S_IDLE;
      goToSleep();
    }
  }

  delay(2000); // poll interval
}
