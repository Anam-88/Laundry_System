"""
Abstract Factory Pattern: package families.
Each concrete factory produces a (Detergent, Packaging, Delivery) bundle.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Detergent:
    name: str
    price: float


@dataclass
class Packaging:
    name: str
    price: float


@dataclass
class Delivery:
    name: str
    price: float


class PackageFactory(ABC):
    code = "base"
    name = "Base package"

    @abstractmethod
    def create_detergent(self) -> Detergent: ...
    @abstractmethod
    def create_packaging(self) -> Packaging: ...
    @abstractmethod
    def create_delivery(self) -> Delivery: ...

    def bundle(self):
        d, p, dl = self.create_detergent(), self.create_packaging(), self.create_delivery()
        total = d.price + p.price + dl.price
        return {
            "name": self.name,
            "detergent": d.name,
            "packaging": p.name,
            "delivery": dl.name,
            "extra_cost": total,
        }


class StandardPackageFactory(PackageFactory):
    code = "standard"
    name = "Standard"
    def create_detergent(self): return Detergent("Eco Liquid", 0.0)
    def create_packaging(self): return Packaging("Plastic Bag", 0.0)
    def create_delivery(self): return Delivery("Standard 48h Delivery", 0.0)


class PremiumPackageFactory(PackageFactory):
    code = "premium"
    name = "Premium"
    def create_detergent(self): return Detergent("Hypoallergenic Premium", 3.0)
    def create_packaging(self): return Packaging("Reusable Cloth Bag", 2.0)
    def create_delivery(self): return Delivery("Same-day Delivery", 5.0)


class CorporatePackageFactory(PackageFactory):
    code = "corporate"
    name = "Corporate"
    def create_detergent(self): return Detergent("Industrial Grade", 5.0)
    def create_packaging(self): return Packaging("Branded Box", 4.0)
    def create_delivery(self): return Delivery("Scheduled Fleet Delivery", 8.0)


class PackageFactoryProvider:
    _registry = {
        "standard": StandardPackageFactory,
        "premium": PremiumPackageFactory,
        "corporate": CorporatePackageFactory,
    }

    @classmethod
    def get(cls, code: str) -> PackageFactory:
        if code not in cls._registry:
            raise ValueError(f"Unknown package: {code}")
        return cls._registry[code]()

    @classmethod
    def all(cls):
        return [c() for c in cls._registry.values()]
