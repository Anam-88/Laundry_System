import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import ssl
from twilio.rest import Client

# EMAIL
EMAIL = "LabLink718@gmail.com"
PASSWORD="seul zmgw wbta eauw"

#TWILIO
ACC_SID="AC9bf642c982009e391bb9713090d1d017"
ACC_TKN="9ac5c197dfcd352817cb82f1a9027677"
phone_twil="+16509102835"

def Sms(number,address,name):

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

def Sms2(number,name,messa):

    client = Client(ACC_SID, ACC_TKN)
    body = (
            f"🚚 Delivery Update\n"
            f"Hi {name}, {messa}.\n"
            f"📍 Address: Cotswold")

    message = client.messages.create(
        body=body,
        from_=phone_twil,   # Twilio number
        to=number      # Your phone (South Africa format)
    )

    message.sid




def Registration(useremail):

    subject = "Welcome to Laundry Management System"

    # Plain text fallback (VERY important for inbox delivery)
    text = f"""
Hello {useremail},

Welcome to the Laundry Management System.
Your account has been successfully created.

You can now:
- Book washing machines
- Make secure payments
- Track your laundry activity
- Manage your dashboard

Your account is active and ready to use.

Laundry Management System
"""

    html = f"""
    <!DOCTYPE html>
    <html>

    <head>

        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>

            body {{
                margin: 0;
                padding: 0;
                background-color: #f1f5f9;
                font-family: Arial, Helvetica, sans-serif;
            }}

            .wrapper {{
                width: 100%;
                padding: 40px 0;
            }}

            .container {{
                max-width: 620px;
                margin: auto;
                background: #ffffff;
                border-radius: 20px;
                overflow: hidden;
                box-shadow: 0 10px 30px rgba(0,0,0,0.08);
            }}

            .header {{
                background: linear-gradient(135deg, #2563eb, #1d4ed8);
                padding: 50px 30px;
                text-align: center;
                color: white;
            }}

            .header h1 {{
                margin: 0;
                font-size: 34px;
                font-weight: bold;
            }}

            .header p {{
                margin-top: 12px;
                font-size: 15px;
                opacity: 0.95;
            }}

            .content {{
                padding: 40px 35px;
                color: #334155;
            }}

            .welcome-icon {{
                text-align: center;
                font-size: 72px;
                margin-bottom: 20px;
            }}

            .message {{
                font-size: 16px;
                line-height: 1.8;
                color: #475569;
            }}

            .highlight-card {{
                margin-top: 30px;
                background: #eff6ff;
                border: 1px solid #bfdbfe;
                border-radius: 14px;
                padding: 24px;
            }}

            .highlight-title {{
                font-size: 15px;
                color: #1e40af;
                margin-bottom: 10px;
                font-weight: bold;
            }}

            .highlight-text {{
                color: #334155;
                font-size: 15px;
                line-height: 1.7;
            }}

            .button-wrapper {{
                text-align: center;
                margin-top: 35px;
            }}

            .button {{
                display: inline-block;
                background: #2563eb;
                color: white !important;
                text-decoration: none;
                padding: 15px 28px;
                border-radius: 12px;
                font-weight: bold;
                font-size: 15px;
            }}

            .footer {{
                border-top: 1px solid #e2e8f0;
                text-align: center;
                padding: 24px;
                color: #94a3b8;
                font-size: 13px;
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

        <!-- Gmail preview text -->
        <div class="preheader">
            Welcome to Laundry Management System - your account is ready.
        </div>

        <div class="wrapper">

            <div class="container">

                <div class="header">

                    <h1>Welcome Aboard</h1>

                    <p>
                        Your account has been successfully created
                    </p>

                </div>

                <div class="content">

                    <div class="welcome-icon">
                        🎉
                    </div>

                    <div class="message">

                        <p>
                            Hello <strong>{useremail}</strong>,
                        </p>

                        <p>
                            Welcome to the Laundry Management System.
                            Your account has been successfully created and
                            you now have full access to the platform.
                        </p>

                        <p>
                            You can now manage your laundry operations easily
                            from your dashboard.
                        </p>

                    </div>

                    <div class="highlight-card">

                        <div class="highlight-title">
                            Account Status
                        </div>

                        <div class="highlight-text">
                            Your account is active and ready to use.
                        </div>

                    </div>

                    <div class="button-wrapper">

                        <a href="https://yourdomain.com/auth/login"
                           class="button">

                            Login to Dashboard

                        </a>

                    </div>

                </div>

                <div class="footer">

                    © 2026 Laundry Management System <br>
                    Thank you for joining our platform.

                </div>

            </div>

        </div>

    </body>

    </html>
    """

    msg = MIMEMultipart("alternative")

    msg["Subject"] = subject
    msg["From"] = f"Laundry Management System <{EMAIL}>"
    msg["To"] = useremail
    msg["Reply-To"] = EMAIL
    msg["List-Unsubscribe"] = f"<mailto:{EMAIL}>"

    msg.attach(MIMEText(text, "plain", "utf-8"))
    msg.attach(MIMEText(html, "html", "utf-8"))

    context = ssl.create_default_context()

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as email:

        email.ehlo()
        email.starttls(context=context)
        email.ehlo()

        email.login(
            user=EMAIL,
            password=PASSWORD
        )

        email.sendmail(
            from_addr=EMAIL,
            to_addrs=useremail,
            msg=msg.as_string()
        )


from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
import ssl


def Approved(useremail, order_id=None, amount=None):

    subject = "Payment Confirmation"

    # Plain text fallback (IMPORTANT for spam filters)
    text = f"""
Hello {useremail},

Your payment was successfully processed.

Order ID: #{order_id}
Amount Paid: R{amount}

Your washing machine has now been activated and is ready to use.

Thank you for using Laundry Management System.
"""

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>

        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>

            body {{
                font-family: Arial, sans-serif;
                background-color: #f4f7fb;
                margin: 0;
                padding: 0;
            }}

            .container {{
                max-width: 600px;
                margin: 40px auto;
                background: #ffffff;
                border-radius: 16px;
                overflow: hidden;
                box-shadow: 0 8px 24px rgba(0,0,0,0.08);
            }}

            .header {{
                background: linear-gradient(135deg, #2563eb, #1e40af);
                color: white;
                text-align: center;
                padding: 40px 20px;
            }}

            .header h1 {{
                margin: 0;
                font-size: 28px;
            }}

            .content {{
                padding: 40px 30px;
                color: #334155;
                line-height: 1.7;
            }}

            .success-icon {{
                font-size: 64px;
                text-align: center;
                margin-bottom: 20px;
            }}

            .card {{
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 20px;
                margin: 25px 0;
            }}

            .label {{
                color: #64748b;
                font-size: 14px;
            }}

            .value {{
                font-size: 18px;
                font-weight: bold;
                color: #0f172a;
                margin-bottom: 10px;
            }}

            .button {{
                display: inline-block;
                background: #2563eb;
                color: white !important;
                text-decoration: none;
                padding: 14px 24px;
                border-radius: 10px;
                margin-top: 25px;
                font-weight: bold;
            }}

            .footer {{
                text-align: center;
                padding: 20px;
                color: #94a3b8;
                font-size: 13px;
                border-top: 1px solid #e2e8f0;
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

        <!-- Preheader -->
        <div class="preheader">
            Your payment was successful - Order #{order_id}
        </div>

        <div class="container">

            <div class="header">
                <h1>Payment Successful</h1>
            </div>

            <div class="content">

                <div class="success-icon">✅</div>

                <h2>Hello {useremail},</h2>

                <p>
                    We are pleased to inform you that your payment was processed successfully.
                </p>

                <div class="card">

                    <div class="label">Order ID</div>
                    <div class="value">#{order_id}</div>

                    <div class="label">Amount Paid</div>
                    <div class="value">R{amount}</div>

                </div>

                <p>
                    Your washing machine has now been activated and is ready to use.
                </p>

                <center>
                    <a href="http://127.0.0.1:5000/dashboard" class="button">
                        Go to Dashboard
                    </a>
                </center>

            </div>

            <div class="footer">
                © 2026 Laundry Management System <br>
                Thank you for using our service.
            </div>

        </div>

    </body>
    </html>
    """

    msg = MIMEMultipart("alternative")

    msg["Subject"] = subject
    msg["From"] = f"Laundry Management System <{EMAIL}>"
    msg["To"] = useremail
    msg["Reply-To"] = EMAIL
    msg["List-Unsubscribe"] = f"<mailto:{EMAIL}>"

    msg.attach(MIMEText(text, "plain", "utf-8"))
    msg.attach(MIMEText(html, "html", "utf-8"))

    context = ssl.create_default_context()

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as email:

        email.ehlo()
        email.starttls(context=context)
        email.ehlo()

        email.login(EMAIL, PASSWORD)

        email.sendmail(
            EMAIL,
            useremail,
            msg.as_string()
        )



def Approved_(useremail):

    subject = "Payment Confirmation"

    # Plain text fallback
    text = f"""
Hello {useremail},

Your payment was successfully processed.

Your washing machine has now been activated and is ready for use.

You may now access your dashboard.

Laundry Management System
"""

    # HTML Email
    html = f"""
    <!DOCTYPE html>
    <html>

    <head>

        <meta charset="UTF-8">

        <title>Payment Confirmation</title>

        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <style>

            body {{
                margin: 0;
                padding: 0;
                background-color: #f1f5f9;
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
                background-color: #f1f5f9;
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
                background-color: #059669;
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
                background-color: #ecfdf5;
                border: 1px solid #a7f3d0;
                border-radius: 12px;
                padding: 20px;
                margin-top: 30px;
            }}

            .status-title {{
                color: #047857;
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
                background-color: #059669;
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

        <!-- Preview Text -->
        <div class="preheader">
            Your payment was successfully processed.
        </div>

        <div class="wrapper">

            <table class="main" align="center">

                <tr>
                    <td class="header">

                        <h1>Payment Successful</h1>

                        <p>
                            Your transaction was completed successfully
                        </p>

                    </td>
                </tr>

                <tr>
                    <td class="content">

                        <div class="icon">
                            ✅
                        </div>

                        <div class="message">

                            <p>
                                Hello <strong>{useremail}</strong>,
                            </p>

                            <p>
                                Your payment has been successfully processed.
                            </p>

                            <p>
                                Your washing machine session has now been
                                activated and is ready for use.
                            </p>

                            <p>
                                You may now return to your dashboard and
                                continue using the platform.
                            </p>

                        </div>

                        <div class="status-box">

                            <div class="status-title">
                                Payment Status
                            </div>

                            <div class="status-text">
                                Confirmed - payment processed successfully.
                            </div>

                        </div>

                        <div class="button-wrapper">

                            <a href="https://yourdomain.com/dashboard"
                               class="button">

                                Open Dashboard

                            </a>

                        </div>

                    </td>
                </tr>

                <tr>
                    <td class="footer">

                        © 2026 Laundry Management System <br>
                        Support: support@yourdomain.com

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
    msg["From"] = f"Laundry Management System <{EMAIL}>"
    msg["To"] = useremail
    msg["Reply-To"] = EMAIL
    msg["List-Unsubscribe"] = f"<mailto:{EMAIL}>"

    # Attach plain text first
    msg.attach(MIMEText(text, "plain", "utf-8"))

    # Attach HTML second
    msg.attach(MIMEText(html, "html", "utf-8"))

    # Secure SSL Context
    context = ssl.create_default_context()

    # Send Email
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as email:

        email.ehlo()

        email.starttls(context=context)

        email.ehlo()

        email.login(
            user=EMAIL,
            password=PASSWORD
        )

        email.sendmail(
            from_addr=EMAIL,
            to_addrs=useremail,
            msg=msg.as_string()
        )

def Cancel_Approved(useremail):

    subject = "Payment Cancelled"

    # Plain text fallback
    text = f"""
Hello {useremail},

Your payment process was cancelled before completion.

No charges were processed and your washing machine session was not activated.

If this was accidental, you may log in and try again.

Laundry Management System
"""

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
                        Support: support@yourdomain.com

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

        email.login(
            user=EMAIL,
            password=PASSWORD
        )

        email.sendmail(
            from_addr=EMAIL,
            to_addrs=useremail,
            msg=msg.as_string()
        )
        
