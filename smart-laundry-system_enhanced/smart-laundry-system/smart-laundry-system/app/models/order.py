from datetime import datetime
from app.singleton.database_manager import db


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    service_type = db.Column(db.String(60), nullable=False)   # wash_only, wash_fold, dry_cleaning...
    package_type = db.Column(db.String(60), nullable=False)   # standard|premium|corporate
    extras = db.Column(db.String(500), default="")            # comma-separated decorator names
    description = db.Column(db.String(500), default="")
    status = db.Column(db.String(40), default="PENDING_PAYMENT")
    total_price = db.Column(db.Float, default=0.0)
    payment_strategy = db.Column(db.String(40), default="stripe")
    discount_strategy = db.Column(db.String(40), default="none")

    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    payment = db.relationship("Payment", backref="order", uselist=False)

    def to_dict(self):
        return {
            "id": self.id,
            "service_type": self.service_type,
            "package_type": self.package_type,
            "extras": self.extras,
            "description": self.description,
            "status": self.status,
            "total_price": self.total_price,
            "created_at": self.created_at.isoformat(),
        }
