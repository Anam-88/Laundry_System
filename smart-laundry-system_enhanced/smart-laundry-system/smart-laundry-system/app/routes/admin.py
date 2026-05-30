from flask import Blueprint, render_template, abort, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.singleton.database_manager import db
from app.models.order import Order
from app.models.user import User
from app.models.payment import Payment
from app.models.device import DeviceState
from app.singleton.system_logger import SystemLogger
from app.services.order_service import mark_paid, mark_status, reset_device
from app.routes.extension import Registration, Approved,Cancel_Approved,Approved_
from app.routes.main import wake_esp32



admin_bp = Blueprint("admin", __name__)


def _require_admin():
    if not current_user.is_authenticated or not current_user.is_admin:
        abort(403)


@admin_bp.route("/")
@login_required
def dashboard():
    _require_admin()
    orders = Order.query.order_by(Order.id.desc()).all()
    users = User.query.all()
    payments = Payment.query.order_by(Payment.id.desc()).all()
    device = DeviceState.query.first()
    events = SystemLogger.instance().events(150)

    revenue = sum(p.amount for p in payments if p.payment_status == "paid")
    pending_eft = [o for o in orders if o.payment_strategy == "eft" and o.status == "PENDING_PAYMENT"]

    return render_template(
        "admin.html",
        orders=orders,
        users=users,
        payments=payments,
        device=device,
        events=events,
        revenue=revenue,
        pending_eft=pending_eft,
    )


@admin_bp.route("/eft/verify/<int:order_id>", methods=["POST"])
@login_required
def verify_eft(order_id):
    _require_admin()
    order = Order.query.get_or_404(order_id)
    user = User.query.get_or_404(order.user_id)
    if order.payment_strategy != "eft":
        flash("Order is not an EFT order", "error")
        return redirect(url_for("admin.dashboard"))
    mark_paid(order, session_id=f"eft_verified_by_{current_user.id}")
    # I WANT TO ALERT THE CUSTOMER ONCE THIER EFT IS VERIFIED ?
    Approved(user.email,order.id, order.total_price)
    wake_esp32()
    print(f"User : {user.email}")
    # SEND SMS TO USER FOR PAYMENT CONFIRMATION

    SystemLogger.instance().info(f"[ADMIN] EFT verified for order {order.id} by {current_user.email}")
    flash(f"EFT verified for order #{order.id} - device activated", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/device/reset", methods=["POST"])
@login_required
def device_reset():
    _require_admin()
    device = DeviceState.query.first()
    if device:
        device.active = False
        device.current_status = "IDLE"
        device.current_order_id = None
        db.session.commit()
        SystemLogger.instance().info(f"[ADMIN] Device reset by {current_user.email}")
    flash("Device reset to IDLE", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/device/force/<status>", methods=["POST"])
@login_required
def device_force(status):
    _require_admin()
    status = status.upper()
    if status not in ("READY", "WASHING", "DONE", "IDLE"):
        abort(400)
    device = DeviceState.query.first()
    if device:
        device.current_status = status
        device.active = status not in ("IDLE", "DONE")
        db.session.commit()
        SystemLogger.instance().info(f"[ADMIN] Device forced → {status} by {current_user.email}")
    flash(f"Device forced to {status}", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/users/<int:user_id>/toggle-admin", methods=["POST"])
@login_required
def toggle_admin(user_id):
    _require_admin()
    u = User.query.get_or_404(user_id)
    if u.id == current_user.id:
        flash("You cannot demote yourself", "error")
        return redirect(url_for("admin.dashboard"))
    u.is_admin = not u.is_admin
    db.session.commit()
    flash(f"{u.email} admin = {u.is_admin}", "success")
    return redirect(url_for("admin.dashboard"))
