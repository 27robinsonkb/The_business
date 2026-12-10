from .product import Product


class Inventory:
    def __init__(self) -> None:
        self._stock: dict[str, int] = {}

    def quantity(self, product_name: str) -> int:
        return self._stock.get(product_name, 0)

    def add(self, product_name: str, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Inventory quantity must be greater than zero.")
        self._stock[product_name] = self.quantity(product_name) + quantity

    def remove(self, product_name: str, quantity: int) -> None:
        if quantity < 0:
            raise ValueError("Inventory quantity cannot be negative.")
        if quantity > self.quantity(product_name):
            raise ValueError("Not enough inventory available.")
        self._stock[product_name] = self.quantity(product_name) - quantity

    def available_for(self, product: Product) -> int:
        return self.quantity(product.name)

    def to_dict(self) -> dict[str, int]:
        return dict(self._stock)

    @classmethod
    def from_dict(cls, data: dict[str, int]) -> "Inventory":
        inventory = cls()
        inventory._stock = {name: int(quantity) for name, quantity in data.items()}
        return inventory
