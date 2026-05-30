from flask import Blueprint, request, redirect, url_for, render_template, flash, current_app, jsonify
from flask_login import login_required, current_user
import stripe
import requests

from app.singleton.database_manager import db
from app.singleton.system_logger import SystemLogger
from app.models.order import Order
from app.services.order_service import mark_paid
from app.routes.extension import Registration, Approved,Cancel_Approved,Approved_
from app.routes.main import wake_esp32


payments_bp = Blueprint("payments", __name__)


# ---------------------------
# SUCCESS (Stripe / payment complete)
# ---------------------------
@payments_bp.route("/success/<int:order_id>")
@login_required
def success(order_id):
    order = Order.query.get_or_404(order_id)

    session_id = request.args.get("session_id")

    if order.status == "PENDING_PAYMENT":
        mark_paid(order, session_id)
        Approved(current_user.email,order.id, order.total_price)
        wake_esp32()
        SystemLogger.instance().info(f"[PAYMENT] Order {order.id} marked PAID")

    return render_template("payment_success.html", order=order)


# ---------------------------
# CANCEL PAYMENT (USER ACTION)
# ---------------------------
@payments_bp.route("/cancel/<int:order_id>")
@login_required
def cancel(order_id):
    order = Order.query.get_or_404(order_id)

    # SECURITY: ensure user owns the order
    if order.user_id != current_user.id:
        flash("Unauthorized action", "error")
        return redirect(url_for("main.dashboard"))

    # Only allow cancel if still pending payment
    if order.status != "PENDING_PAYMENT":
        flash("Only pending payments can be cancelled", "error")
        return redirect(url_for("main.dashboard"))

    order.status = "CANCELLED"
    db.session.commit()
    Cancel_Approved(current_user.email)
    SystemLogger.instance().info(f"[PAYMENT] Order {order.id} cancelled by user {current_user.id}")

    flash("Payment cancelled successfully", "error")
    return redirect(url_for("main.dashboard"))


# ---------------------------
# STRIPE WEBHOOK
# ---------------------------
@payments_bp.route("/webhook", methods=["POST"])
def stripe_webhook():
    payload = request.get_data(as_text=True)
    sig = request.headers.get("Stripe-Signature", "")
    secret = current_app.config.get("STRIPE_WEBHOOK_SECRET", "")

    try:
        if secret:
            event = stripe.Webhook.construct_event(payload, sig, secret)
        else:
            import json
            event = json.loads(payload)

    except Exception as e:
        SystemLogger.instance().error(f"[WEBHOOK] invalid: {e}")
        return jsonify({"ok": False, "error": str(e)}), 400

    etype = event.get("type") if isinstance(event, dict) else event["type"]
    data_obj = (event.get("data") or {}).get("object") if isinstance(event, dict) else event["data"]["object"]

    if etype == "checkout.session.completed":
        session_id = data_obj.get("id")
        order_id = (data_obj.get("metadata") or {}).get("order_id")

        order = Order.query.get(int(order_id)) if order_id else None

        if order and order.status == "PENDING_PAYMENT":
            mark_paid(order, session_id)
            Approved_(current_user.email)
            wake_esp32()
            SystemLogger.instance().info(f"[WEBHOOK] order {order.id} marked PAID")

    else:
        SystemLogger.instance().info(f"[WEBHOOK] received {etype}")

    return jsonify({"ok": True})