"""
OrderService – glues factories, decorators, strategies, and observers.
"""
from app.singleton.database_manager import db
from app.factories.service_factory import LaundryServiceFactory
from app.factories.package_factory import PackageFactoryProvider
from app.decorators.order_decorators import BaseOrder, apply_decorators
from app.strategies.payment_strategies import (
    get_payment_strategy, get_discount_strategy
)
from app.observers.order_observer import OrderSubject
from app.models.order import Order
from app.models.payment import Payment


def build_order_preview(service_code, package_code, extras, discount_code, user=None):
    service = LaundryServiceFactory.create(service_code)
    pkg = PackageFactoryProvider.get(package_code).bundle()
    base = BaseOrder(service, pkg)
    decorated = apply_decorators(base, extras)
    raw = decorated.cost()
    discount = get_discount_strategy(discount_code)
    final = discount.apply(raw, user)
    return {
        "description": decorated.description(),
        "raw_total": round(raw, 2),
        "final_total": round(final, 2),
        "discount_label": discount.label,
    }


def create_order(user, service_code, package_code, extras, discount_code, payment_code):
    preview = build_order_preview(service_code, package_code, extras, discount_code, user)

    order = Order(
        user_id=user.id,
        service_type=service_code,
        package_type=package_code,
        extras=",".join(extras),
        description=preview["description"],
        status="PENDING_PAYMENT",
        total_price=preview["final_total"],
        payment_strategy=payment_code,
        discount_strategy=discount_code,
    )
    db.session.add(order)
    db.session.commit()

    payment = Payment(
        order_id=order.id,
        amount=preview["final_total"],
        payment_status="pending",
    )
    db.session.add(payment)
    db.session.commit()

    OrderSubject.instance().notify(order, "CREATED")

    strategy = get_payment_strategy(payment_code)
    result = strategy.pay(order, preview["final_total"])

    if result.get("session_id"):
        payment.stripe_session_id = result["session_id"]
        db.session.commit()

    return order, result


def mark_paid(order, session_id=None):
    order.status = "PAID"
    if order.payment:
        order.payment.payment_status = "paid"
        if session_id:
            order.payment.stripe_session_id = session_id
    db.session.commit()
    OrderSubject.instance().notify(order, "PAID")


def mark_status(order, new_status):
    order.status = new_status
    db.session.commit()
    OrderSubject.instance().notify(order, new_status)


def reset_device(order):
    OrderSubject.instance().notify(order, "RESET")
