from dataclasses import dataclass, field
from decimal import Decimal

from .money import money


@dataclass
class Supplier:
    name: str
    catalog: dict[str, Decimal] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Supplier name cannot be empty.")
        self.catalog = {name: money(cost) for name, cost in self.catalog.items()}
        if any(cost < 0 for cost in self.catalog.values()):
            raise ValueError("Supplier costs cannot be negative.")

    def quote(self, product_name: str, fallback: Decimal) -> Decimal:
        return self.catalog.get(product_name, money(fallback))

    def to_dict(self) -> dict:
        return {"name": self.name, "catalog": {name: str(cost) for name, cost in self.catalog.items()}}

    @classmethod
    def from_dict(cls, data: dict) -> "Supplier":
        return cls(
            name=data["name"],
            catalog={name: Decimal(cost) for name, cost in data.get("catalog", {}).items()},
        )
