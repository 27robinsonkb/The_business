import json
from decimal import Decimal
from pathlib import Path

from .employee import Employee
from .financial_record import FinancialRecord
from .inventory import Inventory
from .money import money
from .product import Product
from .supplier import Supplier


class Business:
    DAILY_OVERHEAD = Decimal("45.00")
    EXPANSION_COST = Decimal("500.00")

    def __init__(self, name: str, starting_budget: Decimal | int | float | str) -> None:
        budget = money(starting_budget)
        if not name.strip():
            raise ValueError("Business name cannot be empty.")
        if budget <= 0:
            raise ValueError("Starting budget must be greater than zero.")
        self.name = name.strip()
        self.cash = budget
        self.products: dict[str, Product] = {}
        self.inventory = Inventory()
        self.employees: list[Employee] = []
        self.suppliers: list[Supplier] = []
        self.financial_history: list[FinancialRecord] = []
        self.day = 0
        self.satisfaction = 70
        self.economy = 1.0
        self.expansion_level = 1
        self.advertising_days = 0
        self.competitors: list[str] = []
        self.random_state: object | None = None
        self.bankrupt = False

    @property
    def payroll(self) -> Decimal:
        return money(sum((employee.daily_wage for employee in self.employees), Decimal("0")))

    @property
    def net_worth(self) -> Decimal:
        inventory_value = sum(
            (product.unit_cost * self.inventory.quantity(name) for name, product in self.products.items()),
            Decimal("0"),
        )
        return money(self.cash + inventory_value)

    def add_product(self, product: Product, initial_stock: int = 0) -> None:
        if product.name in self.products:
            raise ValueError("A product with that name already exists.")
        if initial_stock < 0:
            raise ValueError("Initial stock cannot be negative.")
        self.products[product.name] = product
        if initial_stock:
            self.inventory.add(product.name, initial_stock)

    def buy_inventory(self, product_name: str, quantity: int, supplier: Supplier | None = None) -> Decimal:
        if product_name not in self.products:
            raise ValueError("Choose a product that belongs to this business.")
        if quantity <= 0:
            raise ValueError("Purchase quantity must be greater than zero.")
        product = self.products[product_name]
        unit_cost = supplier.quote(product_name, product.unit_cost) if supplier else product.unit_cost
        total_cost = money(unit_cost * quantity)
        if total_cost > self.cash:
            raise ValueError("There is not enough cash for this inventory purchase.")
        self.cash = money(self.cash - total_cost)
        self.inventory.add(product_name, quantity)
        return total_cost

    def hire(self, employee: Employee) -> None:
        self.employees.append(employee)

    def fire(self, index: int) -> Employee:
        if index < 0 or index >= len(self.employees):
            raise IndexError("Employee not found.")
        return self.employees.pop(index)

    def add_supplier(self, supplier: Supplier) -> None:
        if any(existing.name.casefold() == supplier.name.casefold() for existing in self.suppliers):
            raise ValueError("A supplier with that name already exists.")
        self.suppliers.append(supplier)

    def expand(self) -> None:
        if self.cash < self.EXPANSION_COST:
            raise ValueError("Not enough cash to expand.")
        self.cash = money(self.cash - self.EXPANSION_COST)
        self.expansion_level += 1

    def to_dict(self) -> dict:
        return {
            "version": 1,
            "name": self.name,
            "cash": str(self.cash),
            "products": [product.to_dict() for product in self.products.values()],
            "inventory": self.inventory.to_dict(),
            "employees": [employee.to_dict() for employee in self.employees],
            "suppliers": [supplier.to_dict() for supplier in self.suppliers],
            "financial_history": [record.to_dict() for record in self.financial_history],
            "day": self.day,
            "satisfaction": self.satisfaction,
            "economy": self.economy,
            "expansion_level": self.expansion_level,
            "advertising_days": self.advertising_days,
            "competitors": list(self.competitors),
            "random_state": self.random_state,
            "bankrupt": self.bankrupt,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Business":
        if data.get("version") != 1:
            raise ValueError("This save file version is not supported.")
        business = cls(data["name"], Decimal(data["cash"]))
        business.products = {item["name"]: Product.from_dict(item) for item in data.get("products", [])}
        business.inventory = Inventory.from_dict(data.get("inventory", {}))
        business.employees = [Employee.from_dict(item) for item in data.get("employees", [])]
        business.suppliers = [Supplier.from_dict(item) for item in data.get("suppliers", [])]
        business.financial_history = [FinancialRecord.from_dict(item) for item in data.get("financial_history", [])]
        business.day = int(data.get("day", 0))
        business.satisfaction = int(data.get("satisfaction", 70))
        business.economy = float(data.get("economy", 1.0))
        business.expansion_level = int(data.get("expansion_level", 1))
        business.advertising_days = int(data.get("advertising_days", 0))
        business.competitors = list(data.get("competitors", []))
        business.random_state = data.get("random_state")
        business.bankrupt = bool(data.get("bankrupt", False))
        return business

    def save(self, path: str | Path) -> None:
        destination = Path(path)
        destination.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "Business":
        source = Path(path)
        return cls.from_dict(json.loads(source.read_text(encoding="utf-8")))
