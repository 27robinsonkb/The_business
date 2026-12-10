import random

from .product import Product


class CustomerSimulator:
    def __init__(self, seed: int | None = None) -> None:
        self._random = random.Random(seed)

    def requested_units(
        self,
        product: Product,
        *,
        employee_bonus: float,
        advertising_multiplier: float,
        satisfaction: int,
        economy: float,
        seasonal_multiplier: float,
        competitor_pressure: float,
        expansion_multiplier: float,
    ) -> int:
        price_ratio = float(product.price / product.base_price)
        price_effect = max(0.25, min(1.6, 1.0 - (price_ratio - 1.0) * 0.8))
        satisfaction_effect = 0.75 + max(0, min(100, satisfaction)) / 200
        noise = self._random.uniform(0.85, 1.15)
        demand = (
            product.base_demand
            * price_effect
            * (1.0 + employee_bonus)
            * advertising_multiplier
            * satisfaction_effect
            * economy
            * seasonal_multiplier
            * max(0.35, 1.0 - competitor_pressure)
            * expansion_multiplier
            * noise
        )
        return max(0, int(round(demand)))

    def economic_shift(self) -> float:
        return self._random.uniform(-0.025, 0.025)

    def export_state(self) -> object:
        return self._random.getstate()

    def import_state(self, state: object) -> None:
        def as_tuple(value: object) -> object:
            if isinstance(value, list):
                return tuple(as_tuple(item) for item in value)
            return value

        self._random.setstate(as_tuple(state))
