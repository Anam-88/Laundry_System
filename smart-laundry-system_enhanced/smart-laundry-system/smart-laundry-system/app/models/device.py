from datetime import datetime
from app.singleton.database_manager import db


class DeviceState(db.Model):
    __tablename__ = "device_states"

    id = db.Column(db.Integer, primary_key=True)
    active = db.Column(db.Boolean, default=False)
    current_status = db.Column(db.String(40), default="IDLE")  # IDLE|READY|WASHING|DONE
    current_order_id = db.Column(db.Integer, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            "active": self.active,
            "status": self.current_status,
            "order_id": self.current_order_id,
            "updated_at": self.updated_at.isoformat(),
        }
