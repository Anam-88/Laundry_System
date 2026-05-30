"""
REST API for the ESP32 device + AJAX dashboard polling.
"""
from flask import Blueprint, jsonify, request
from flask_login import current_user
from app.singleton.database_manager import db
from app.singleton.system_logger import SystemLogger
from app.models.device import DeviceState
from app.models.order import Order
from app.services.order_service import mark_status, mark_paid, reset_device

api_bp = Blueprint("api", __name__)







@api_bp.route("/update-status", methods=["POST"])
def update_status():
    """Called by ESP32 to push current step (e.g. WASHING, DONE)."""
    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "").upper()
    order_id = data.get("order_id")

    device = DeviceState.query.first()
    if not device:
        return jsonify({"ok": False, "error": "no device"}), 404

    if order_id is None:
        order_id = device.current_order_id
    order = Order.query.get(order_id) if order_id else None

    if new_status not in ("READY", "WASHING", "DONE", "IDLE"):
        return jsonify({"ok": False, "error": "bad status"}), 400

    device.current_status = new_status
    device.active = new_status not in ("IDLE", "DONE")
    db.session.commit()
    SystemLogger.instance().info(f"[API] ESP32 reported {new_status}")

    if order:
        if new_status == "WASHING":
            mark_status(order, "WASHING")
        elif new_status == "DONE":
            mark_status(order, "DONE")
    return jsonify({"ok": True, "device": device.to_dict()})


@api_bp.route("/start-order", methods=["POST"])
def start_order():
    data = request.get_json(silent=True) or {}
    order = Order.query.get(data.get("order_id"))
    if not order:
        return jsonify({"ok": False}), 404
    mark_status(order, "WASHING")
    return jsonify({"ok": True, "order": order.to_dict()})


@api_bp.route("/complete-order", methods=["POST"])
def complete_order():
    data = request.get_json(silent=True) or {}
    order = Order.query.get(data.get("order_id"))
    if not order:
        return jsonify({"ok": False}), 404
    mark_status(order, "DONE")
    reset_device(order)
    return jsonify({"ok": True, "order": order.to_dict()})


@api_bp.route("/payment-success", methods=["POST"])
def payment_success():
    data = request.get_json(silent=True) or {}
    order = Order.query.get(data.get("order_id"))
    if not order:
        return jsonify({"ok": False}), 404
    mark_paid(order, data.get("session_id"))
    return jsonify({"ok": True, "order": order.to_dict()})


@api_bp.route("/orders", methods=["GET"])
def list_orders():
    """Logged-in user's recent orders (used by dashboard for live refresh)."""
    if not current_user.is_authenticated:
        return jsonify({"ok": False, "error": "auth required"}), 401
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.id.desc()).limit(20).all()
    return jsonify({"ok": True, "orders": [o.to_dict() for o in orders]})


@api_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"ok": True, "service": "smart-laundry"})
