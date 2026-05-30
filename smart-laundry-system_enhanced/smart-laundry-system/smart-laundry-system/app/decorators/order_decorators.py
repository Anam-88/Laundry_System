"""
Decorator Pattern: dynamic order add-ons.
Each decorator wraps an OrderComponent and modifies cost & description.
"""
from abc import ABC, abstractmethod


class OrderComponent(ABC):
    @abstractmethod
    def cost(self) -> float: ...
    @abstractmethod
    def description(self) -> str: ...


class BaseOrder(OrderComponent):
    def __init__(self, service, package_bundle):
        self.service = service
        self.package_bundle = package_bundle

    def cost(self):
        return self.service.base_price() + self.package_bundle["extra_cost"]

    def description(self):
        return (f"{self.service.name} • {self.package_bundle['name']} "
                f"({self.package_bundle['detergent']}, "
                f"{self.package_bundle['packaging']}, "
                f"{self.package_bundle['delivery']})")


class OrderDecorator(OrderComponent):
    def __init__(self, wrapped: OrderComponent):
        self._wrapped = wrapped


class StainRemovalDecorator(OrderDecorator):
    code = "stain"
    label = "Stain Removal"
    def cost(self): return self._wrapped.cost() + 4.0
    def description(self): return self._wrapped.description() + " + Stain Removal"


class PerfumeTreatmentDecorator(OrderDecorator):
    code = "perfume"
    label = "Perfume Treatment"
    def cost(self): return self._wrapped.cost() + 2.5
    def description(self): return self._wrapped.description() + " + Perfume"


class DelicateWashDecorator(OrderDecorator):
    code = "delicate"
    label = "Delicate Wash"
    def cost(self): return self._wrapped.cost() + 3.0
    def description(self): return self._wrapped.description() + " + Delicate Wash"


class ExtraFoldingDecorator(OrderDecorator):
    code = "folding"
    label = "Extra Folding"
    def cost(self): return self._wrapped.cost() + 1.5
    def description(self): return self._wrapped.description() + " + Extra Folding"


class HangerPackagingDecorator(OrderDecorator):
    code = "hanger"
    label = "Hanger Packaging"
    def cost(self): return self._wrapped.cost() + 2.0
    def description(self): return self._wrapped.description() + " + Hanger Packaging"


DECORATOR_REGISTRY = {
    d.code: d for d in [
        StainRemovalDecorator,
        PerfumeTreatmentDecorator,
        DelicateWashDecorator,
        ExtraFoldingDecorator,
        HangerPackagingDecorator,
    ]
}


def apply_decorators(base: OrderComponent, codes):
    obj = base
    for code in codes:
        if code in DECORATOR_REGISTRY:
            obj = DECORATOR_REGISTRY[code](obj)
    return obj
