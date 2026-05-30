"""
Factory Method Pattern: laundry service creation.
"""
from abc import ABC, abstractmethod


class LaundryService(ABC):
    code = "base"
    name = "Base service"

    @abstractmethod
    def base_price(self) -> float: ...

    def describe(self) -> str:
        return f"{self.name} (${self.base_price():.2f})"


class WashOnlyService(LaundryService):
    code = "wash_only"
    name = "Wash Only"
    def base_price(self): return 8.00


class WashAndFoldService(LaundryService):
    code = "wash_fold"
    name = "Wash & Fold"
    def base_price(self): return 12.00


class DryCleaningService(LaundryService):
    code = "dry_cleaning"
    name = "Dry Cleaning"
    def base_price(self): return 18.00


class IroningService(LaundryService):
    code = "ironing"
    name = "Ironing"
    def base_price(self): return 6.00


class ExpressService(LaundryService):
    code = "express"
    name = "Express (4h)"
    def base_price(self): return 25.00


class LaundryServiceFactory:
    """Factory Method: returns concrete LaundryService for a code."""
    _registry = {
        "wash_only": WashOnlyService,
        "wash_fold": WashAndFoldService,
        "dry_cleaning": DryCleaningService,
        "ironing": IroningService,
        "express": ExpressService,
    }

    @classmethod
    def create(cls, code: str) -> LaundryService:
        if code not in cls._registry:
            raise ValueError(f"Unknown service: {code}")
        return cls._registry[code]()

    @classmethod
    def all(cls):
        return [c() for c in cls._registry.values()]
