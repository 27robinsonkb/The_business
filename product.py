from dataclasses import dataclass
from decimal import Decimal

from .money import money


@dataclass
class Product:
    name: str
    price: Decimal
    unit_cost: Decimal
    base_demand: int = 8
    base_price: Decimal | None = None

    def __post_init__(self) -> None:
        self.price = money(self.price)
        self.unit_cost = money(self.unit_cost)
        self.base_price = money(self.base_price if self.base_price is not None else self.price)
        if not self.name.strip():
            raise ValueError("Product name cannot be empty.")
        if self.price <= 0 or self.unit_cost < 0:
            raise ValueError("Price must be positive and unit cost cannot be negative.")
        if self.base_demand < 0:
            raise ValueError("Base demand cannot be negative.")

    def set_price(self, price: Decimal | int | float | str) -> None:
        updated_price = money(price)
        if updated_price <= 0:
            raise ValueError("Price must be greater than zero.")
        self.price = updated_price

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "price": str(self.price),
            "unit_cost": str(self.unit_cost),
            "base_demand": self.base_demand,
            "base_price": str(self.base_price),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        return cls(
            name=data["name"],
            price=Decimal(data["price"]),
            unit_cost=Decimal(data["unit_cost"]),
            base_demand=int(data.get("base_demand", 8)),
            base_price=Decimal(data["base_price"]) if data.get("base_price") else None,
        )
