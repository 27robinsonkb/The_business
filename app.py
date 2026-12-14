import json
from decimal import Decimal, InvalidOperation

import streamlit as st

from src.domain import Business, Employee, Product, SimulationEngine, Supplier
from src.domain.money import money


st.set_page_config(page_title="Venture Day", page_icon="📈", layout="wide")


def dollars(value: Decimal | int | float) -> str:
    return f"${money(value):,.2f}"


def start_business(
    name: str,
    budget: Decimal,
    product_name: str,
    price: Decimal,
    cost: Decimal,
    stock: int,
) -> None:
    business = Business(name, budget)
    product = Product(product_name, price, cost)
    business.add_product(product)
    business.buy_inventory(product.name, stock)
    business.add_supplier(Supplier("Standard Supplier", {product.name: product.unit_cost}))
    st.session_state.business = business
    st.session_state.engine = SimulationEngine(business, seed=7)


def show_setup() -> None:
    st.title("📈 Venture Day")
    st.subheader("Build a business. One day at a time.")
    st.write("Create a company, manage the details, and see how it performs.")
    with st.form("create_business"):
        st.subheader("Start your business")
        name = st.text_input("Business name", value="Northstar Goods")
        budget = st.number_input("Starting budget ($)", min_value=1.0, value=5000.0, step=100.0)
        product_name = st.text_input("First product", value="Everyday Goods")
        price = st.number_input("Selling price ($)", min_value=0.01, value=24.0, step=1.0)
        cost = st.number_input("Supplier cost per item ($)", min_value=0.0, value=9.0, step=0.5)
        stock = st.number_input("Opening inventory (units)", min_value=0, value=40, step=1)
        submitted = st.form_submit_button("Create business", type="primary")
    st.caption("A daily overhead of $45 is applied during every simulated business day.")
    if submitted:
        try:
            start_business(name.strip(), money(budget), product_name.strip(), money(price), money(cost), stock)
            st.rerun()
        except ValueError as error:
            st.error(str(error))


def simulate_day() -> None:
    try:
        record = st.session_state.engine.simulate_day()
        st.session_state.latest_result = record
    except ValueError as error:
        st.error(str(error))


def show_daily_tab(business: Business, engine: SimulationEngine) -> None:
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Daily outlook")
        st.write(
            f"Day {business.day + 1} is ready · {len(business.employees)} employees · "
            f"{business.satisfaction}% customer satisfaction · "
            f"{business.expansion_level} expansion level"
        )
        if business.bankrupt:
            st.error("Bankruptcy: this business can no longer continue.")
        if st.button("Simulate next day", type="primary", disabled=business.bankrupt):
            simulate_day()
            st.rerun()
    with right:
        st.subheader("Take action")
        st.write(f"Payroll: **{dollars(business.payroll)} / day**")
        st.write(f"Advertising: **{business.advertising_days} days remaining**")
        st.write(f"Market economy: **{business.economy:.2f}×**")

    record = st.session_state.get("latest_result")
    if record:
        st.divider()
        st.subheader(f"Day {record.day} results")
        st.write(
            f"Sold **{record.units_sold}** of {record.units_requested} requested units. "
            f"Revenue **{dollars(record.revenue)}** · Operating costs **{dollars(record.operating_expenses)}** · "
            f"Cost of goods **{dollars(record.cost_of_goods)}** · Net profit **{dollars(record.profit)}** · "
            f"Closing cash **{dollars(record.ending_cash)}**."
        )
        if record.notes:
            st.error(record.notes)


def show_products_tab(business: Business) -> None:
    st.subheader("Product catalog")
    rows = [
        {
            "Product": product.name,
            "Price": dollars(product.price),
            "Unit cost": dollars(product.unit_cost),
            "In stock": business.inventory.quantity(product.name),
            "Base demand / day": product.base_demand,
        }
        for product in business.products.values()
    ]
    st.dataframe(rows, width="stretch", hide_index=True)

    st.subheader("Add a product")
    st.caption("Set up the product and its opening stock together. Stock is charged at unit cost.")
    with st.form("add_product"):
        name = st.text_input("Product name")
        price = st.number_input("Selling price ($)", min_value=0.01, value=10.0, step=0.5)
        cost = st.number_input("Unit cost ($)", min_value=0.0, value=4.0, step=0.5)
        demand = st.number_input("Expected demand per day", min_value=0, value=8, step=1)
        opening_stock = st.number_input("Opening stock (units)", min_value=0, value=10, step=1)
        submitted = st.form_submit_button("Add product", type="primary")
    if submitted:
        try:
            product = Product(name.strip(), money(price), money(cost), demand)
            if product.name in business.products:
                raise ValueError("A product with that name already exists.")
            stock_cost = money(product.unit_cost * opening_stock)
            if stock_cost > business.cash:
                raise ValueError(
                    f"Opening stock costs {dollars(stock_cost)}, but only "
                    f"{dollars(business.cash)} cash is available."
                )
            business.add_product(product)
            if opening_stock:
                business.buy_inventory(product.name, opening_stock)
            st.success(
                f"Added {product.name} with {opening_stock} units in stock "
                f"({dollars(stock_cost)})."
            )
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    if not business.products:
        return
    st.subheader("Manage a product")
    selected_name = st.selectbox("Select product", list(business.products))
    product = business.products[selected_name]
    with st.form("update_price"):
        price = st.number_input("New selling price ($)", min_value=0.01, value=float(product.price), step=0.5)
        submitted = st.form_submit_button("Update price")
    if submitted:
        try:
            product.set_price(money(price))
            st.success(f"{product.name} price updated to {dollars(product.price)}.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    st.subheader("Purchase inventory")
    supplier_names = ["Default product cost"] + [supplier.name for supplier in business.suppliers]
    with st.form("buy_inventory"):
        quantity = st.number_input("Quantity", min_value=1, value=20, step=1)
        supplier_name = st.selectbox("Supplier", supplier_names)
        submitted = st.form_submit_button("Buy stock")
    if submitted:
        try:
            supplier = next((item for item in business.suppliers if item.name == supplier_name), None)
            total = business.buy_inventory(selected_name, quantity, supplier)
            st.success(f"Purchased {quantity} units for {dollars(total)}.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    with st.expander("Manage suppliers"):
        if business.suppliers:
            st.dataframe(
                [{"Supplier": item.name, "Quotes": ", ".join(
                    f"{name}: {dollars(cost)}" for name, cost in item.catalog.items()
                ) or "Default product cost"} for item in business.suppliers],
                width="stretch",
                hide_index=True,
            )
        with st.form("add_supplier"):
            supplier_name = st.text_input("Supplier name")
            quote = st.number_input("Quote for selected product ($)", min_value=0.0, value=float(product.unit_cost), step=0.5)
            submitted = st.form_submit_button("Add supplier")
        if submitted:
            try:
                business.add_supplier(Supplier(supplier_name.strip(), {selected_name: money(quote)}))
                st.success(f"Added supplier {supplier_name.strip()}.")
                st.rerun()
            except ValueError as error:
                st.error(str(error))


def show_employees_tab(business: Business) -> None:
    st.subheader("Your team")
    st.write(f"Daily payroll: **{dollars(business.payroll)}**")
    st.dataframe(
        [
            {
                "Name": employee.name,
                "Role": employee.role,
                "Daily wage": dollars(employee.daily_wage),
                "Productivity boost": f"{employee.productivity_bonus:.0%}",
            }
            for employee in business.employees
        ],
        width="stretch",
        hide_index=True,
    )
    if business.employees:
        selected = st.selectbox(
            "Employee to remove",
            range(len(business.employees)),
            format_func=lambda index: f"{business.employees[index].name} — {business.employees[index].role}",
        )
        if st.button("Fire selected employee"):
            business.fire(selected)
            st.success("Employee removed from the team.")
            st.rerun()

    st.subheader("Hire an employee")
    with st.form("hire_employee"):
        name = st.text_input("Name")
        role = st.text_input("Role", value="Sales associate")
        wage = st.number_input("Daily wage ($)", min_value=0.0, value=85.0, step=5.0)
        bonus = st.number_input("Productivity boost", min_value=0.0, max_value=0.5, value=0.05, step=0.01, format="%.2f")
        submitted = st.form_submit_button("Hire employee")
    if submitted:
        try:
            business.hire(Employee(name.strip(), role.strip(), money(wage), bonus))
            st.success(f"Hired {name.strip()}.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))


def show_market_tab(business: Business, engine: SimulationEngine) -> None:
    st.subheader("Market conditions")
    st.write(
        f"Economy: **{business.economy:.2f}×** · Customer satisfaction: **{business.satisfaction}%** · "
        f"Expansion level: **{business.expansion_level}**"
    )
    st.caption("Seasonal demand varies with each business day.")

    st.subheader("Advertising")
    if business.advertising_days:
        st.info(f"Campaign active for {business.advertising_days} more simulated days.")
    if st.button("Launch three-day campaign ($25 per day)", disabled=business.advertising_days > 0):
        try:
            engine.start_advertising(3)
            st.success("Advertising campaign launched.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    st.subheader("Competitors")
    if business.competitors:
        st.write(", ".join(business.competitors))
    else:
        st.write("No competitors in the market.")
    with st.form("add_competitor"):
        competitor = st.text_input("Competitor business name")
        submitted = st.form_submit_button("Add competitor")
    if submitted:
        name = competitor.strip()
        if not name:
            st.error("Competitor name cannot be empty.")
        elif any(item.casefold() == name.casefold() for item in business.competitors):
            st.error("That competitor is already in the market.")
        else:
            business.competitors.append(name)
            st.success(f"Added competitor {name}.")
            st.rerun()

    st.subheader("Business expansion")
    st.write("Invest $500 to grow your business. Each level adds 15% potential customer reach.")
    if st.button("Expand business ($500)", disabled=business.bankrupt):
        try:
            business.expand()
            st.success(f"Business expanded to level {business.expansion_level}.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))


def show_reports_tab(business: Business) -> None:
    st.subheader("Financial history")
    records = list(reversed(business.financial_history))
    if records:
        st.dataframe(
            [
                {
                    "Day": item.day,
                    "Revenue": dollars(item.revenue),
                    "Operating costs": dollars(item.operating_expenses),
                    "Cost of goods": dollars(item.cost_of_goods),
                    "Profit": dollars(item.profit),
                    "Closing cash": dollars(item.ending_cash),
                    "Units sold": item.units_sold,
                    "Satisfaction": f"{item.satisfaction}%",
                    "Notes": item.notes,
                }
                for item in records
            ],
            width="stretch",
            hide_index=True,
        )
        chart_rows = [
            {
                "Day": item.day,
                "Revenue": float(item.revenue),
                "Profit": float(item.profit),
                "Cash": float(item.ending_cash),
            }
            for item in reversed(business.financial_history)
        ]
        st.line_chart(chart_rows, x="Day", y=["Revenue", "Profit", "Cash"])
    else:
        st.info("Simulate your first business day to start a financial history.")

    total_revenue = money(sum((record.revenue for record in business.financial_history), Decimal("0")))
    total_profit = money(sum((record.profit for record in business.financial_history), Decimal("0")))
    st.write(
        f"All-time revenue: **{dollars(total_revenue)}** · All-time profit: **{dollars(total_profit)}** · "
        f"Current net worth: **{dollars(business.net_worth)}**"
    )

    st.subheader("Save and load progress")
    save_data = json.dumps(business.to_dict(), indent=2).encode("utf-8")
    st.download_button(
        "Download business save",
        data=save_data,
        file_name=f"{business.name.lower().replace(' ', '-')}-save.json",
        mime="application/json",
    )
    uploaded_file = st.file_uploader("Load a business save", type=("json",), key="save_upload")
    if uploaded_file is not None and st.button("Load uploaded save"):
        try:
            loaded = Business.from_dict(json.loads(uploaded_file.getvalue().decode("utf-8")))
            st.session_state.business = loaded
            st.session_state.engine = SimulationEngine(loaded, seed=7)
            st.session_state.latest_result = loaded.financial_history[-1] if loaded.financial_history else None
            st.success(f"Loaded {loaded.name}.")
            st.rerun()
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError, KeyError, TypeError) as error:
            st.error(f"Could not load save: {error}")


def main() -> None:
    st.markdown(
        "<style>.block-container{padding-top:2rem;padding-bottom:3rem}"
        "[data-testid='stMetric']{background:#fff;padding:1rem;border-radius:.65rem;"
        "border:1px solid #e8ebf2}</style>",
        unsafe_allow_html=True,
    )
    if "business" not in st.session_state:
        show_setup()
        return

    business: Business = st.session_state.business
    engine: SimulationEngine = st.session_state.engine
    st.title(f"📈 {business.name}")
    st.caption(f"Business day {business.day} · {len(business.employees)} employees · {business.satisfaction}% satisfaction")
    cash, revenue, profit, day = st.columns(4)
    latest = business.financial_history[-1] if business.financial_history else None
    cash.metric("Available cash", dollars(business.cash))
    revenue.metric("Today's revenue", dollars(latest.revenue) if latest else "$0.00")
    profit.metric("Today's profit", dollars(latest.profit) if latest else "$0.00")
    day.metric("Business day", business.day)

    daily, products, employees, market, reports = st.tabs(
        ["Daily operations", "Products & suppliers", "Employees", "Market & growth", "Financial reports"]
    )
    with daily:
        show_daily_tab(business, engine)
    with products:
        show_products_tab(business)
    with employees:
        show_employees_tab(business)
    with market:
        show_market_tab(business, engine)
    with reports:
        show_reports_tab(business)


if __name__ == "__main__":
    main()
