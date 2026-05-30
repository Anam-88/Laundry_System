from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.factories.service_factory import LaundryServiceFactory
from app.factories.package_factory import PackageFactoryProvider
from app.decorators.order_decorators import DECORATOR_REGISTRY
from app.strategies.payment_strategies import PAYMENT_STRATEGIES, DISCOUNT_STRATEGIES
from app.services.order_service import build_order_preview, create_order
from app.models.order import Order

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_order():
    if request.method == "POST":
        service_code = request.form.get("service")
        package_code = request.form.get("package")
        extras = request.form.getlist("extras")
        discount_code = request.form.get("discount", "none")
        payment_code = request.form.get("payment", "stripe")

        order, result = create_order(
            current_user, service_code, package_code, extras, discount_code, payment_code
        )

        if result.get("checkout_url"):
            return redirect(result["checkout_url"])
        flash(f"Payment processed via {result.get('method')}", "success")
        return redirect(url_for("main.dashboard"))

    return render_template(
        "new_order.html",
        services=LaundryServiceFactory.all(),
        packages=PackageFactoryProvider.all(),
        decorators=[d for d in DECORATOR_REGISTRY.values()],
        payments=[p() for p in PAYMENT_STRATEGIES.values()],
        discounts=[d() for d in DISCOUNT_STRATEGIES.values()],
    )


@orders_bp.route("/<int:order_id>")
@login_required
def view(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template("order_detail.html", order=order)
