from dataclasses import dataclass
from decimal import Decimal

from .money import money


@dataclass
class FinancialRecord:
    day: int
    revenue: Decimal
    operating_expenses: Decimal
    cost_of_goods: Decimal
    profit: Decimal
    ending_cash: Decimal
    units_sold: int
    units_requested: int
    satisfaction: int
    notes: str = ""

    def __post_init__(self) -> None:
        for field_name in ("revenue", "operating_expenses", "cost_of_goods", "profit", "ending_cash"):
            setattr(self, field_name, money(getattr(self, field_name)))

    def to_dict(self) -> dict:
        return {
            "day": self.day,
            "revenue": str(self.revenue),
            "operating_expenses": str(self.operating_expenses),
            "cost_of_goods": str(self.cost_of_goods),
            "profit": str(self.profit),
            "ending_cash": str(self.ending_cash),
            "units_sold": self.units_sold,
            "units_requested": self.units_requested,
            "satisfaction": self.satisfaction,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "FinancialRecord":
        return cls(
            day=int(data["day"]),
            revenue=Decimal(data["revenue"]),
            operating_expenses=Decimal(data["operating_expenses"]),
            cost_of_goods=Decimal(data["cost_of_goods"]),
            profit=Decimal(data["profit"]),
            ending_cash=Decimal(data["ending_cash"]),
            units_sold=int(data["units_sold"]),
            units_requested=int(data["units_requested"]),
            satisfaction=int(data["satisfaction"]),
            notes=data.get("notes", ""),
        )
