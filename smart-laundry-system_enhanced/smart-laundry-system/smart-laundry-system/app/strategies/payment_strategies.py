"""
Strategy Pattern: payment processors and pricing modifiers.
"""
from abc import ABC, abstractmethod


# ---------- Payment Strategies ----------
class PaymentStrategy(ABC):
    code = "base"
    label = "Base"

    @abstractmethod
    def pay(self, order, amount: float) -> dict: ...


class CreditCardPaymentStrategy(PaymentStrategy):
    code = "credit_card"
    label = "Credit Card"
    def pay(self, order, amount):
        return {"status": "paid", "method": "credit_card", "amount": amount}


class EFTPaymentStrategy(PaymentStrategy):
    code = "eft"
    label = "EFT / Bank Transfer"
    def pay(self, order, amount):
        return {"status": "pending", "method": "eft", "amount": amount}


class StripePaymentStrategy(PaymentStrategy):
    """Real Stripe checkout - delegates to payments service."""
    code = "stripe"
    label = "Stripe Checkout"
    def pay(self, order, amount):
        from app.services.stripe_service import create_checkout_session
        return create_checkout_session(order, amount)


PAYMENT_STRATEGIES = {
    s.code: s for s in [
        CreditCardPaymentStrategy,
        EFTPaymentStrategy,
        StripePaymentStrategy,
    ]
}


# ---------- Pricing / Discount Strategies ----------
class DiscountStrategy(ABC):
    code = "none"
    label = "No Discount"

    @abstractmethod
    def apply(self, amount: float, user=None) -> float: ...


class NoDiscountStrategy(DiscountStrategy):
    code = "none"
    label = "No Discount"
    def apply(self, amount, user=None): return amount


class PromoDiscountStrategy(DiscountStrategy):
    code = "promo"
    label = "Promo Code (10% off)"
    def apply(self, amount, user=None): return round(amount * 0.9, 2)


class SubscriptionDiscountStrategy(DiscountStrategy):
    code = "subscription"
    label = "Subscriber Discount (15% off)"
    def apply(self, amount, user=None):
        if user and user.subscription_status in ("premium", "corporate"):
            return round(amount * 0.85, 2)
        return amount


DISCOUNT_STRATEGIES = {
    s.code: s for s in [
        NoDiscountStrategy,
        PromoDiscountStrategy,
        SubscriptionDiscountStrategy,
    ]
}


def get_payment_strategy(code) -> PaymentStrategy:
    return PAYMENT_STRATEGIES.get(code, StripePaymentStrategy)()


def get_discount_strategy(code) -> DiscountStrategy:
    return DISCOUNT_STRATEGIES.get(code, NoDiscountStrategy)()
