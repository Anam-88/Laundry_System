# Smart Laundry & IoT Washing Management — Production-Style SaaS Demo

A Flask-based full-stack SaaS that orchestrates customer payments (Stripe **test mode**),
admin operations, and a real **ESP32**-controlled washing machine through a clean,
pattern-driven backend.

> **All payments use Stripe Test Mode only.** Use card `4242 4242 4242 4242`,
> any future expiry, any CVC. No real money moves.

---

## ✨ What's inside

- **Modern SaaS UI** — Tailwind, glassmorphism, animations, full-screen hero video.
- **Customer dashboard** — orders, payments, live device LED, subscription tier picker.
- **Admin console** — KPIs, all orders/users/payments, EFT verification queue, device control, observer event tape.
- **Auth + roles** — Flask-Login, customer + admin (auto-seeded `admin@laundry.io` / `admin123`).
- **SQLite persistence** — auto-created on first run.
- **Stripe Checkout (test mode)** — hosted checkout, success/cancel, webhook signature verification.
- **REST API for ESP32** — `/api/device-status`, `/api/update-status`, `/api/orders`, `/api/health`.
- **ESP32 firmware** — RED/YELLOW/GREEN LED + OLED + buzzer + deep sleep.
- **Six classic design patterns**, all in use:
  - **Factory Method** — `LaundryServiceFactory`
  - **Abstract Factory** — `PackageFactory` (detergent / packaging / delivery)
  - **Decorator** — `OrderDecorator` add-ons (stain, perfume, delicate, ...)
  - **Strategy** — `PaymentStrategy` and `DiscountStrategy`
  - **Observer** — `OrderSubject` notifies dashboards + ESP32 device
  - **Singleton** — `DatabaseManager`, `SystemLogger`

---

## 🚀 Run locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export STRIPE_SECRET_KEY=sk_test_...           # optional; falls back to dev mode
export STRIPE_PUBLISHABLE_KEY=pk_test_...
export STRIPE_WEBHOOK_SECRET=whsec_...         # from `stripe listen`
export APP_URL=http://127.0.0.1:5000
python run.py
```

Open <http://127.0.0.1:5000>.

Default admin: **admin@laundry.io / admin123**

### Stripe webhook (test mode)

In a second terminal:

```bash
stripe listen --forward-to 127.0.0.1:5000/payments/webhook
```

Copy the printed `whsec_...` into `STRIPE_WEBHOOK_SECRET`. When a checkout completes,
Stripe will hit `/payments/webhook` → backend marks the order **PAID** → `OrderSubject`
notifies the `ESP32DeviceObserver` → device flips to **READY**.

If no Stripe key is configured the app still works — the Stripe service falls back
to a dev "fake checkout" that redirects straight to the success page.

---

## 🔄 End-to-end flow

1. User registers / logs in.
2. Picks a service, package, extras, discount, and payment method (Stripe / EFT / Card).
3. **Stripe** → hosted checkout (test mode) → on success Stripe webhook fires.
4. Backend marks order **PAID**, `OrderSubject.notify(order, "PAID")`.
5. `ESP32DeviceObserver` flips `DeviceState` → **READY**, active = true.
6. ESP32 polling `/api/device-status` sees `READY` → OLED **WELCOME → READY**, RED LED.
7. User taps the button → ESP32 posts **WASHING** → YELLOW LED, OLED countdown.
8. Cycle done → ESP32 posts **DONE** → GREEN LED + buzzer → deep sleep.

EFT path: customer picks **EFT / Bank Transfer** → order stays `PENDING_PAYMENT`
→ admin verifies in the **EFT Verification Queue** → device unlocks.

---

## 🔌 REST API (for ESP32)

| Method | Path                  | Purpose |
|--------|-----------------------|---------|
| GET    | `/api/device-status`  | Poll current device state |
| POST   | `/api/update-status`  | Push `WASHING`/`DONE`/`READY`/`IDLE` |
| POST   | `/api/start-order`    | Mark order WASHING |
| POST   | `/api/complete-order` | Mark order DONE + reset device |
| POST   | `/api/payment-success`| Manual confirmation hook |
| GET    | `/api/orders`         | Logged-in user's recent orders |
| GET    | `/api/health`         | Liveness probe |

---

## 📡 ESP32

Edit `esp32/smart_laundry.ino` with your Wi-Fi creds and the public URL of your Flask
server, then flash to an ESP32 Dev Module.

Hardware:

- OLED SSD1306 128×64 (I²C SDA=21, SCL=22)
- Common-cathode RGB LED (R=25, G=26, B=27)
- Push button (GPIO 33, INPUT_PULLUP, also wakes from deep sleep)
- Buzzer (GPIO 32)

---

## 📁 Project layout

```
app/
  __init__.py             Flask app factory + admin/device seeding
  routes/                 main / auth / orders / payments / api / admin
  services/               order_service, stripe_service
  models/                 user, order, payment, device  (SQLAlchemy)
  factories/              service_factory, package_factory      (Factory + Abstract Factory)
  decorators/             order_decorators                       (Decorator)
  strategies/             payment_strategies                     (Strategy)
  observers/              order_observer                         (Observer)
  singleton/              database_manager, system_logger        (Singleton)
  templates/              base, landing, dashboard, admin, ...   (Tailwind + glassmorphism)
  static/hero.mp4         Full-screen landing video (no people, IoT laundry visuals)
esp32/smart_laundry.ino   Firmware
config.py                 Stripe test keys + APP_URL
run.py                    Entrypoint
```
