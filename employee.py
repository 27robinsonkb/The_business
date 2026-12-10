from dataclasses import dataclass
from decimal import Decimal

from .money import money


@dataclass
class Employee:
    name: str
    role: str
    daily_wage: Decimal
    productivity_bonus: float = 0.05

    def __post_init__(self) -> None:
        self.daily_wage = money(self.daily_wage)
        if not self.name.strip() or not self.role.strip():
            raise ValueError("Employee name and role are required.")
        if self.daily_wage < 0:
            raise ValueError("Daily wage cannot be negative.")
        if self.productivity_bonus < 0:
            raise ValueError("Productivity bonus cannot be negative.")

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "role": self.role,
            "daily_wage": str(self.daily_wage),
            "productivity_bonus": self.productivity_bonus,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Employee":
        return cls(
            name=data["name"],
            role=data["role"],
            daily_wage=Decimal(data["daily_wage"]),
            productivity_bonus=float(data.get("productivity_bonus", 0.05)),
        )
