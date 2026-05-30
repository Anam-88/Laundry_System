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

