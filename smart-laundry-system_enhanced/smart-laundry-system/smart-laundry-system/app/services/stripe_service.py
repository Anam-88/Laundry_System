"""
Stripe checkout helper.
Uses test keys from config. Falls back to a fake session in dev so the
flow works even without real Stripe keys.
"""
import stripe
from flask import current_app, url_for


def _configure():
    stripe.api_key = current_app.config["STRIPE_SECRET_KEY"]


def create_checkout_session(order, amount: float):
    _configure()
    success_url = current_app.config["APP_URL"] + url_for(
        "payments.success", order_id=order.id
    ) + "?session_id={CHECKOUT_SESSION_ID}"
    cancel_url = current_app.config["APP_URL"] + url_for(
        "payments.cancel", order_id=order.id
    )

    # Dev fallback: no real Stripe key configured
    if not stripe.api_key or stripe.api_key.endswith("replace_me"):
        fake_id = f"cs_test_dev_{order.id}"
        return {
            "status": "redirect",
            "method": "stripe",
            "session_id": fake_id,
            "checkout_url": url_for(
                "payments.success", order_id=order.id
            ) + f"?session_id={fake_id}&dev=1",
        }

    session = stripe.checkout.Session.create(
        mode="payment",
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": current_app.config["STRIPE_CURRENCY"],
                "product_data": {"name": f"Laundry Order #{order.id}"},
                "unit_amount": int(round(amount * 100)),
            },
            "quantity": 1,
        }],
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"order_id": order.id},
    )
    return {
        "status": "redirect",
        "method": "stripe",
        "session_id": session.id,
        "checkout_url": session.url,
    }
