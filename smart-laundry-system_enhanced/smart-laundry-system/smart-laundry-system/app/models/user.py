from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.singleton.database_manager import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    address = db.Column(db.String(120), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    subscription_status = db.Column(db.String(40), default="none")  # none|standard|premium|corporate
    is_admin = db.Column(db.Boolean, default=False)
    cellno = db.Column(db.String(10), nullable=True)
    isdeliverd = db.Column(db.Boolean, default=False)
    
    orders = db.relationship("Order", backref="user", lazy=True)

    def set_password(self, raw):
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw):
        return check_password_hash(self.password_hash, raw)
