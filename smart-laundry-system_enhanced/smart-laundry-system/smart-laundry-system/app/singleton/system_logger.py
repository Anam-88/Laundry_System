"""
Singleton: SystemLogger
Centralised logging used by observers and services.
"""
import logging
from datetime import datetime


class SystemLogger:
    _instance = None

    def __init__(self):
        self._logger = logging.getLogger("smart_laundry")
        if not self._logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s")
            )
            self._logger.addHandler(handler)
            self._logger.setLevel(logging.INFO)
        self._events = []  # in-memory event tape

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def info(self, msg):
        self._logger.info(msg)
        self._events.append((datetime.now().isoformat(), "INFO", msg))

    def warn(self, msg):
        self._logger.warning(msg)
        self._events.append((datetime.now().isoformat(), "WARN", msg))

    def error(self, msg):
        self._logger.error(msg)
        self._events.append((datetime.now().isoformat(), "ERROR", msg))

    def events(self, limit=50):
        return list(self._events[-limit:])
