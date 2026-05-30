"""
Smart Laundry Pickup & IoT Washing Management System
Flask application factory.
"""
import os
from flask import Flask
from flask_login import LoginManager
from config import Config

from app.singleton.database_manager import DatabaseManager
from app.singleton.system_logger import SystemLogger

login_manager = LoginManager()
login_manager.login_view = "auth.login"


def create_app(config_class=Config):
    app = Flask(
        __name__,
        static_folder="static",
        static_url_path="/static",
    )
    app.config.from_object(config_class)

    # Singletons
    db = DatabaseManager.instance().init_app(app)
    SystemLogger.instance().info("Application starting up")

    login_manager.init_app(app)

    # Models must be imported before create_all
    from app.models import user, order, payment, device  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id):
        from app.models.user import User
        return User.query.get(int(user_id))

    # Blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.orders import orders_bp
    from app.routes.payments import payments_bp
    from app.routes.api import api_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(orders_bp, url_prefix="/orders")
    app.register_blueprint(payments_bp, url_prefix="/payments")
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    with app.app_context():
        db.create_all()
        _seed_device(db)
        _seed_admin(db)

    return app

def _seed_device(db):
    from app.models.device import DeviceState
    if DeviceState.query.count() == 0:
        device = DeviceState(active=False, current_status="IDLE")
        db.session.add(device)
        db.session.commit()


def _seed_admin(db):
    """Create a default admin if none exists (admin@laundry.io / admin123)."""
    from app.models.user import User
    if not User.query.filter_by(is_admin=True).first():
        admin = User(
            name="Administrator",
            email=os.environ.get("ADMIN_EMAIL", "admin@laundry.io"),
            is_admin=True,
            subscription_status="premium",
        )
        admin.set_password(os.environ.get("ADMIN_PASSWORD", "admin123"))
        db.session.add(admin)
        db.session.commit()
        SystemLogger.instance().info(f"Seeded default admin: {admin.email}")
