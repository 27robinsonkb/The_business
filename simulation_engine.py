from decimal import Decimal

from .business import Business
from .customer_simulator import CustomerSimulator
from .financial_record import FinancialRecord
from .money import money


class SimulationEngine:
    def __init__(self, business: Business, seed: int | None = None) -> None:
        self.business = business
        self.customers = CustomerSimulator(seed)
        if business.random_state is not None:
            self.customers.import_state(business.random_state)

    def simulate_day(self) -> FinancialRecord:
        business = self.business
        if business.bankrupt:
            raise ValueError("This business is bankrupt. Start a new business to continue.")

        business.day += 1
        payroll = business.payroll
        advertising_expense = Decimal("25.00") if business.advertising_days > 0 else Decimal("0.00")
        operating_expenses = money(business.DAILY_OVERHEAD + payroll + advertising_expense)
        business.cash = money(business.cash - operating_expenses)

        employee_bonus = min(0.5, sum(employee.productivity_bonus for employee in business.employees))
        advertising_multiplier = 1.35 if business.advertising_days > 0 else 1.0
        seasonal_multiplier = (1.12, 1.0, 0.9, 1.04)[(business.day - 1) % 4]
        competitor_pressure = min(0.5, len(business.competitors) * 0.08)
        revenue = Decimal("0.00")
        cost_of_goods = Decimal("0.00")
        units_sold = 0
        units_requested = 0

        for product in business.products.values():
            demand = self.customers.requested_units(
                product,
                employee_bonus=employee_bonus,
                advertising_multiplier=advertising_multiplier,
                satisfaction=business.satisfaction,
                economy=business.economy,
                seasonal_multiplier=seasonal_multiplier,
                competitor_pressure=competitor_pressure,
                expansion_multiplier=1.0 + (business.expansion_level - 1) * 0.15,
            )
            units_requested += demand
            sold = min(demand, business.inventory.available_for(product))
            business.inventory.remove(product.name, sold)
            units_sold += sold
            revenue += product.price * sold
            cost_of_goods += product.unit_cost * sold

        revenue = money(revenue)
        cost_of_goods = money(cost_of_goods)
        business.cash = money(business.cash + revenue)
        profit = money(revenue - cost_of_goods - operating_expenses)
        fill_rate = units_sold / units_requested if units_requested else 1.0
        if fill_rate >= 0.9:
            business.satisfaction = min(100, business.satisfaction + 2)
        elif fill_rate < 0.5:
            business.satisfaction = max(0, business.satisfaction - 5)
        else:
            business.satisfaction = max(0, min(100, business.satisfaction - 1))
        business.economy = max(0.75, min(1.25, business.economy + self.customers.economic_shift()))
        if business.advertising_days > 0:
            business.advertising_days -= 1

        business.bankrupt = business.cash < 0
        notes = "Bankruptcy: cash balance fell below zero." if business.bankrupt else ""
        record = FinancialRecord(
            day=business.day,
            revenue=revenue,
            operating_expenses=operating_expenses,
            cost_of_goods=cost_of_goods,
            profit=profit,
            ending_cash=business.cash,
            units_sold=units_sold,
            units_requested=units_requested,
            satisfaction=business.satisfaction,
            notes=notes,
        )
        business.financial_history.append(record)
        business.random_state = self.customers.export_state()
        return record

    def start_advertising(self, days: int = 3) -> None:
        if days <= 0:
            raise ValueError("Campaign duration must be positive.")
        if self.business.advertising_days > 0:
            raise ValueError("An advertising campaign is already active.")
        self.business.advertising_days = days
