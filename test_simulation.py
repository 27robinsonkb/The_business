import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from src.domain import Business, Employee, Product, SimulationEngine
from src.domain.money import money


class ProductAndInventoryTests(unittest.TestCase):
    def test_price_updates_are_rounded_and_positive(self) -> None:
        product = Product("Tea", "3.456", "1.25")
        self.assertEqual(product.price, Decimal("3.46"))
        product.set_price("4.105")
        self.assertEqual(product.price, Decimal("4.11"))
        with self.assertRaises(ValueError):
            product.set_price(0)

    def test_inventory_purchase_and_sales_cannot_overdraw_stock(self) -> None:
        business = Business("Corner Shop", 1000)
        product = Product("Tea", 5, 2)
        business.add_product(product)
        business.buy_inventory("Tea", 4)
        self.assertEqual(business.inventory.quantity("Tea"), 4)
        self.assertEqual(business.cash, Decimal("992.00"))
        with self.assertRaises(ValueError):
            business.inventory.remove("Tea", 5)


class FinanceTests(unittest.TestCase):
    def test_payroll_is_rounded_and_summed(self) -> None:
        business = Business("Corner Shop", 1000)
        business.hire(Employee("Ari", "Cashier", "42.105"))
        business.hire(Employee("Bo", "Stocker", "33.10"))
        self.assertEqual(business.payroll, Decimal("75.21"))

    def test_revenue_and_profit_use_only_available_inventory(self) -> None:
        business = Business("Corner Shop", 1000)
        product = Product("Tea", 10, 4, base_demand=8)
        business.add_product(product)
        business.inventory.add("Tea", 1)
        record = SimulationEngine(business, seed=5).simulate_day()
        self.assertEqual(record.units_sold, 1)
        self.assertGreaterEqual(record.units_requested, record.units_sold)
        self.assertEqual(record.revenue, Decimal("10.00"))
        self.assertEqual(record.cost_of_goods, Decimal("4.00"))
        self.assertEqual(record.profit, money(record.revenue - record.cost_of_goods - record.operating_expenses))
        self.assertEqual(business.inventory.quantity("Tea"), 0)

    def test_operating_expenses_include_payroll_and_overhead(self) -> None:
        business = Business("Corner Shop", 1000)
        business.hire(Employee("Ari", "Cashier", 50))
        record = SimulationEngine(business, seed=1).simulate_day()
        self.assertEqual(record.operating_expenses, Decimal("95.00"))
        self.assertEqual(record.profit, Decimal("-95.00"))

    def test_bankruptcy_is_detected_and_stops_future_days(self) -> None:
        business = Business("Corner Shop", 40)
        engine = SimulationEngine(business, seed=1)
        record = engine.simulate_day()
        self.assertTrue(business.bankrupt)
        self.assertEqual(record.ending_cash, Decimal("-5.00"))
        self.assertIn("Bankruptcy", record.notes)
        with self.assertRaises(ValueError):
            engine.simulate_day()

    def test_seed_and_saved_random_state_resume_the_same_simulation(self) -> None:
        first = Business("Corner Shop", 1000)
        product = Product("Tea", 10, 3, base_demand=12)
        first.add_product(product)
        first.inventory.add("Tea", 100)
        engine = SimulationEngine(first, seed=19)
        engine.simulate_day()
        with tempfile.TemporaryDirectory() as directory:
            save_path = Path(directory) / "business.json"
            first.save(save_path)
            restored = Business.load(save_path)
            result_after_load = SimulationEngine(restored, seed=999).simulate_day()
        uninterrupted = engine.simulate_day()
        self.assertEqual(result_after_load.to_dict(), uninterrupted.to_dict())
        self.assertEqual(restored.cash, first.cash)


if __name__ == "__main__":
    unittest.main()
