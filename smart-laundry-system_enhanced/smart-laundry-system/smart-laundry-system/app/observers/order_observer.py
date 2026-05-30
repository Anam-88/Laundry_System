from twilio.rest import Client
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import ssl

from abc import ABC, abstractmethod
from app.singleton.system_logger import SystemLogger


class OrderObserver(ABC):
    @abstractmethod
    def update(self, order, event: str): ...


class CustomerDashboardObserver(OrderObserver):
    def update(self, order, event):
        SystemLogger.instance().info(
            f"[CUSTOMER#{order.user_id}] Order {order.id} → {event}"
        )


class AdminDashboardObserver(OrderObserver):
    def update(self, order, event):
        SystemLogger.instance().info(
            f"[ADMIN] Order {order.id} status changed → {event}"
        )


class DriverDashboardObserver(OrderObserver):
    def update(self, order, event):
        if event in ("READY_FOR_PICKUP", "DONE"):
            SystemLogger.instance().info(
                f"[DRIVER] Pickup notice for order {order.id}"
            )


class ESP32DeviceObserver(OrderObserver):
    """Updates the DeviceState row that the ESP32 polls."""
    def update(self, order, event):
        from app.singleton.database_manager import db
        from app.models.device import DeviceState
        device = DeviceState.query.first()
        if not device:
            return
        mapping = {
            "PAID": ("READY", True),
            "WASHING": ("WASHING", True),
            "DONE": ("DONE", True),
            "RESET": ("IDLE", False),
        }
        if event in mapping:
            status, active = mapping[event]
            device.current_status = status
            device.active = active
            device.current_order_id = order.id if active else None
            db.session.commit()
            SystemLogger.instance().info(
                f"[ESP32] Device → {status} (active={active})"
            )


class NotificationLoggerObserver(OrderObserver):
    def update(self, order, event):
        SystemLogger.instance().info(
            f"[NOTIFY-LOG] order={order.id} event={event}"
        )


class OrderSubject:
    """Subject keeping a list of observers (Singleton-like access)."""
    _instance = None

    def __init__(self):
        self._observers = []

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
            cls._instance.register_defaults()
        return cls._instance

    def register_defaults(self):
        self.attach(CustomerDashboardObserver())
        self.attach(AdminDashboardObserver())
        self.attach(DriverDashboardObserver())
        self.attach(ESP32DeviceObserver())
        self.attach(NotificationLoggerObserver())

    def attach(self, obs: OrderObserver):
        self._observers.append(obs)

    def notify(self, order, event: str):
        for o in self._observers:
            try:
                o.update(order, event)
            except Exception as e:
                SystemLogger.instance().error(f"Observer failed: {e}")
    # SMS NOTIFICATION
    def notify2(number,address,name):
        #TWILIO
        ACC_SID="AC9bf642c982009e391bb9713090d1d017"
        ACC_TKN="9ac5c197dfcd352817cb82f1a9027677"
        phone_twil="+16509102835"


        client = Client(ACC_SID, ACC_TKN)
        body = (
                f"🚚 Delivery Update\n"
                f"Hi {name}, your order is now out for delivery.\n"
                f"📍 Address: {address}")

        message = client.messages.create(
            body=body,
            from_=phone_twil,   # Twilio number
            to=number      # Your phone (South Africa format)
        )

        message.sid

def Cancel_Approved(useremail):
    subject = "Payment Cancelled"
    # Plain text fallback
    text = f"""
    Hello {useremail},
    Your payment process was cancelled before completion.
    No charges were processed and your washing machine session was not activated.
    If this was accidental, you may log in and try again.
    Laundry Management System"""
    # HTML Email
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Payment Cancelled</title>
        <!-- Hidden Preview Text -->
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{
                margin: 0;
                padding: 0;
                background-color: #f4f7fb;
                font-family: Arial, Helvetica, sans-serif;
            }}
            table {{
                border-spacing: 0;
            }}
            td {{
                padding: 0;
            }}
            img {{
                border: 0;
            }}
            .wrapper {{
                width: 100%;
                table-layout: fixed;
                background-color: #f4f7fb;
                padding: 30px 0;
            }}
            .main {{
                background-color: #ffffff;
                margin: 0 auto;
                width: 100%;
                max-width: 620px;
                border-radius: 18px;
                overflow: hidden;
                border: 1px solid #e2e8f0;
            }}
            .header {{
                background-color: #dc2626;
                padding: 40px 30px;
                text-align: center;
                color: white;
            }}
            .header h1 {{
                margin: 0;
                font-size: 30px;
                font-weight: bold;
            }}
            .header p {{
                margin-top: 10px;
                font-size: 15px;
                opacity: 0.95;
            }}
            .content {{
                padding: 40px 35px;
                color: #334155;
            }}
            .icon {{
                text-align: center;
                font-size: 60px;
                margin-bottom: 20px;
            }}
            .message {{
                font-size: 16px;
                line-height: 1.8;
                color: #475569;
            }}
            .status-box {{
                background-color: #fef2f2;
                border: 1px solid #fecaca;
                border-radius: 12px;
                padding: 20px;
                margin-top: 30px;
            }}
            .status-title {{
                color: #b91c1c;
                font-size: 14px;
                font-weight: bold;
                margin-bottom: 8px;
            }}
            .status-text {{
                color: #334155;
                font-size: 15px;
            }}
            .button-wrapper {{
                text-align: center;
                margin-top: 35px;
            }}
            .button {{
                background-color: #2563eb;
                color: #ffffff !important;
                text-decoration: none;
                padding: 14px 26px;
                border-radius: 10px;
                display: inline-block;
                font-weight: bold;
                font-size: 15px;
            }}
            .footer {{
                border-top: 1px solid #e2e8f0;
                text-align: center;
                padding: 22px;
                color: #94a3b8;
                font-size: 13px;
                line-height: 1.6;
            }}
            .preheader {{
                display: none;
                max-height: 0;
                overflow: hidden;
                opacity: 0;
            }}
        </style>
    </head>
    <body>
        <!-- Email Preview Text -->
        <div class="preheader">
            Your payment was cancelled before completion.
        </div>
        <div class="wrapper">
            <table class="main" align="center">
                <tr>
                    <td class="header">
                        <h1>Payment Cancelled</h1>
                        <p>
                            Your payment was not completed
                        </p>
                    </td>
                </tr>
                <tr>
                    <td class="content">
                        <div class="icon">
                            ❌
                        </div>
                        <div class="message">
                            <p>
                                Hello <strong>{useremail}</strong>,
                            </p>
                            <p>
                                Your payment process was cancelled before
                                completion.
                            </p>
                            <p>
                                No charges were processed and your washing
                                machine session was not activated.
                            </p>
                            <p>
                                If this was accidental, you may return to your
                                dashboard and try again at any time.
                            </p>
                        </div>
                        <div class="status-box">
                            <div class="status-title">
                                Payment Status
                            </div>
                            <div class="status-text">
                                Cancelled - no payment was processed.
                            </div>
                        </div>
                        <div class="button-wrapper">
                            <a href="http://127.0.0.1:5000/dashboard"
                               class="button">
                                Return to Dashboard
                            </a>
                        </div>
                    </td>
                </tr>
                <tr>
                    <td class="footer">
                        © 2026 Laundry Management System <br>
                    </td>
                </tr>
            </table>
        </div>
    </body>

    </html>
    """
    # Build Email
    msg = MIMEMultipart("alternative")

    msg["Subject"] = subject
    msg["From"] = f"Laundry Management<{EMAIL}>"
    msg["To"] = useremail
    msg["Reply-To"] = EMAIL
    msg["List-Unsubscribe"] = f"<mailto:{EMAIL}>"

    # Attach plain text first
    msg.attach(MIMEText(text, "plain"))
    # Attach HTML second
    msg.attach(MIMEText(html, "html"))
    # Send Email
    with smtplib.SMTP("smtp.gmail.com", 587) as email:
        email.ehlo()
        email.starttls()
        email.ehlo()
        email.login(user=EMAIL,password=PASSWORD)
        email.sendmail(from_addr=EMAIL,to_addrs=useremail, msg=msg.as_string())
