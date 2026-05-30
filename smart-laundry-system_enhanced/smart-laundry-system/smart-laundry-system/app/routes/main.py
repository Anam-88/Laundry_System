from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.singleton.database_manager import db
from app.models.order import Order
from app.models.device import DeviceState
from app.models.user import User
from app.observers.order_observer import OrderSubject
from app.routes.extension import Sms,Sms2
import requests

main_bp = Blueprint("main", __name__)

ESP32_IP = "http://192.168.137.51"

SUBSCRIPTION_TIERS = [
    {
        "code": "none",
        "label": "Pay-as-you-go",
        "price": 0,
        "perks": "Pay per order, no commitment"
    },
    {
        "code": "standard",
        "label": "Standard",
        "price": 9,
        "perks": "Free pickup, 5% off all orders"
    },
    {
        "code": "premium",
        "label": "Premium",
        "price": 19,
        "perks": "15% off, priority pickup, free perfume"
    },
    {
        "code": "corporate",
        "label": "Corporate",
        "price": 49,
        "perks": "15% off, dedicated SLA, multi-user"
    },
]


# =========================
# WAKE ESP32 AFTER PAYMENT
# =========================
def wake_esp32():

    try:

        response = requests.post(
            f"{ESP32_IP}/wake",
            timeout=5
        )

        print("ESP32 WAKE:", response.text)

    except Exception as e:

        print("ESP32 ERROR:", e)


# =========================
# LANDING
# =========================
@main_bp.route("/")
def landing():

    return render_template("landing.html")

@main_bp.route("/request-delivery", methods=["POST"])
@login_required
def request_delivery():

    delivery = request.form.get("delivery")

    if delivery == "yes":

        print(f"{current_user.name} requested delivery")
        Sms(current_user.cellno, current_user.address, current_user.name)

    else:
        message= f"{current_user.name} will collect clothes"
        Sms2(current_user.cellno, current_user.name, message)

    return redirect(url_for("main.dashboard"))


# =========================
# DASHBOARD
# =========================
@main_bp.route("/dashboard")
@login_required
def dashboard():
    print("weeeee: ",current_user.cellno)
    orders = (
        Order.query
        .filter_by(user_id=current_user.id)
        .order_by(Order.id.desc())
        .all()
    )
    user = User.query.get_or_404(current_user.id)
    device = DeviceState.query.first()
     
    return render_template(
        "dashboard.html",
        orders=orders,
        device=device,
        tiers=SUBSCRIPTION_TIERS,
        S="OFFLINE",user=user 
    )


# =========================
# DEVICE STATUS API
# =========================
@main_bp.route("/device-status")
@login_required
def device_status():

    try:

        response = requests.get(
            f"{ESP32_IP}/status",
            timeout=15
        )

        return jsonify(response.json())

    except Exception as e:

        print("STATUS ERROR:", e)

        return jsonify({
            "status": "OFFLINE"
        })


# =========================
# UPDATE SUBSCRIPTION
# =========================
@main_bp.route("/subscription", methods=["POST"])
@login_required
def update_subscription():

    code = request.form.get("tier", "none")

    if code not in {t["code"] for t in SUBSCRIPTION_TIERS}:

        flash("Invalid plan", "error")

        return redirect(url_for("main.dashboard"))

    current_user.subscription_status = code

    db.session.commit()

    flash(
        f"Subscription updated to {code.title()}",
        "success"
    )

    return redirect(url_for("main.dashboard"))