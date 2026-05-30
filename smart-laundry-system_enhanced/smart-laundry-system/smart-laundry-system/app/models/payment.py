from datetime import datetime
from app.singleton.database_manager import db


class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    stripe_session_id = db.Column(db.String(255))
    payment_status = db.Column(db.String(40), default="pending")  # pending|paid|failed
    amount = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.now)
