"""
Singleton: DatabaseManager
Wraps Flask-SQLAlchemy so the rest of the app always gets one db instance.
"""
from flask_sqlalchemy import SQLAlchemy


class DatabaseManager:
    _instance = None

    def __init__(self):
        if DatabaseManager._instance is not None:
            raise RuntimeError("Use DatabaseManager.instance()")
        self._db = SQLAlchemy()

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls.__new__(cls)
            cls._instance._db = SQLAlchemy()
        return cls._instance

    def init_app(self, app):
        self._db.init_app(app)
        return self._db

    @property
    def db(self):
        return self._db


# Convenience accessor – import `db` everywhere
db = DatabaseManager.instance().db
