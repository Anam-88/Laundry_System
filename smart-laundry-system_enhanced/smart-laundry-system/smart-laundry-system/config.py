import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///smart_laundry.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Stripe TEST keys ONLY (test mode). Use cards like 4242 4242 4242 4242.
    STRIPE_PUBLISHABLE_KEY = os.environ.get(
        "STRIPE_PUBLISHABLE_KEY", "pk_test_replace_me"
    )
    STRIPE_SECRET_KEY = os.environ.get(
        "STRIPE_SECRET_KEY", "sk_test_replace_me"
    )
    STRIPE_WEBHOOK_SECRET = os.environ.get(
        "STRIPE_WEBHOOK_SECRET", ""  # whsec_... from `stripe listen`
    )
    STRIPE_CURRENCY = "usd"

    # Public URL of the Flask app (used in Stripe success/cancel URLs)
    APP_URL = os.environ.get("APP_URL", "http://127.0.0.1:5000")
