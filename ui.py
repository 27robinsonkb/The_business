import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import filedialog, messagebox, ttk

from .domain import Business, Employee, Product, SimulationEngine, Supplier
from .domain.money import money


def dollars(value: Decimal | int | float) -> str:
    return f"${money(value):,.2f}"


class BusinessSimulatorApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Venture Day | Virtual Business Simulator")
        self.root.geometry("1180x790")
        self.root.minsize(1000, 680)
        self.root.configure(bg="#f4f6fb")
        self.business: Business | None = None
        self.engine: SimulationEngine | None = None
        self._style()
        self.show_setup()

    def _style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f4f6fb")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#f4f6fb", foreground="#17243a", font=("Segoe UI", 10))
        style.configure("Card.TLabel", background="#ffffff", foreground="#17243a", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 25), foreground="#142746")
        style.configure("Section.TLabel", font=("Segoe UI Semibold", 14), foreground="#142746")
        style.configure("Metric.TLabel", background="#ffffff", foreground="#142746", font=("Segoe UI Semibold", 21))
        style.configure("Muted.TLabel", background="#ffffff", foreground="#77839a")
        style.configure("TButton", font=("Segoe UI Semibold", 10), padding=(12, 8))
        style.configure("Accent.TButton", background="#3277db", foreground="#ffffff")
        style.map("Accent.TButton", background=[("active", "#2463bf")])
        style.configure("TNotebook", background="#f4f6fb", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(15, 9), font=("Segoe UI Semibold", 10))
        style.configure("Treeview", rowheight=31, font=("Segoe UI", 10), background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI Semibold", 9))

    def _entry(self, parent: ttk.Frame, label: str, default: str = "", width: int = 20) -> ttk.Entry:
        ttk.Label(parent, text=label).pack(anchor="w", pady=(8, 3))
        entry = ttk.Entry(parent, width=width)
        entry.pack(anchor="w", fill="x")
        if default:
            entry.insert(0, default)
        return entry

    def _panel(self, parent: ttk.Frame, title: str) -> ttk.Frame:
        panel = ttk.Frame(parent, style="Card.TFrame", padding=18)
        panel.pack(fill="x", pady=(0, 14))
        ttk.Label(panel, text=title, style="Section.TLabel").pack(anchor="w", pady=(0, 7))
        return panel

    def _parse_decimal(self, text: str, label: str) -> Decimal:
        try:
            result = money(text)
        except (InvalidOperation, ValueError):
            raise ValueError(f"{label} must be a valid amount.") from None
        return result

    def _parse_int(self, text: str, label: str) -> int:
        try:
            return int(text)
        except ValueError:
            raise ValueError(f"{label} must be a whole number.") from None

    def _error(self, callback) -> None:
        try:
            callback()
        except (ValueError, IndexError, InvalidOperation) as error:
            messagebox.showerror("Could not complete action", str(error), parent=self.root)

    def show_setup(self) -> None:
        for child in self.root.winfo_children():
            child.destroy()
        outer = ttk.Frame(self.root, padding=40)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="VENTURE DAY", foreground="#3277db", font=("Segoe UI Semibold", 10)).pack(anchor="w")
        ttk.Label(outer, text="Build a business.\nOne day at a time.", style="Title.TLabel").pack(anchor="w", pady=(8, 8))
        ttk.Label(outer, text="Create a company, manage the details, and see how it performs.", wraplength=500).pack(anchor="w")
        card = ttk.Frame(outer, style="Card.TFrame", padding=24)
        card.pack(anchor="w", fill="x", pady=(28, 0))
        ttk.Label(card, text="Start your business", style="Section.TLabel").pack(anchor="w")
        form = ttk.Frame(card, style="Card.TFrame")
        form.pack(fill="x", pady=(8, 0))
        self.setup_name = self._entry(form, "Business name", "Northstar Goods")
        self.setup_budget = self._entry(form, "Starting budget ($)", "5000")
        self.setup_product = self._entry(form, "First product", "Everyday Goods")
        self.setup_price = self._entry(form, "Selling price ($)", "24.00")
        self.setup_cost = self._entry(form, "Supplier cost per item ($)", "9.00")
        self.setup_stock = self._entry(form, "Opening inventory (units)", "40")
        ttk.Button(card, text="Create business", style="Accent.TButton", command=lambda: self._error(self._create_business)).pack(anchor="w", pady=(18, 0))
        ttk.Label(outer, text="A daily overhead of $45 is applied during every simulated business day.").pack(anchor="w", pady=(16, 0))

    def _create_business(self) -> None:
        business = Business(self.setup_name.get(), self._parse_decimal(self.setup_budget.get(), "Budget"))
        product = Product(
            self.setup_product.get().strip(),
            self._parse_decimal(self.setup_price.get(), "Selling price"),
            self._parse_decimal(self.setup_cost.get(), "Supplier cost"),
        )
        business.add_product(product)
        business.buy_inventory(product.name, self._parse_int(self.setup_stock.get(), "Opening inventory"))
        business.add_supplier(Supplier("Standard Supplier", {product.name: product.unit_cost}))
        self.business = business
        self.engine = SimulationEngine(business, seed=7)
        self.show_dashboard()

    def show_dashboard(self) -> None:
        if self.business is None:
            self.show_setup()
            return
        for child in self.root.winfo_children():
            child.destroy()
        shell = ttk.Frame(self.root, padding=(24, 18))
        shell.pack(fill="both", expand=True)
        header = ttk.Frame(shell)
        header.pack(fill="x", pady=(0, 15))
        title_box = ttk.Frame(header)
        title_box.pack(side="left")
        ttk.Label(title_box, text="VENTURE DAY", foreground="#3277db", font=("Segoe UI Semibold", 9)).pack(anchor="w")
        ttk.Label(title_box, text=self.business.name, style="Title.TLabel").pack(anchor="w")
        actions = ttk.Frame(header)
        actions.pack(side="right", anchor="e")
        ttk.Button(actions, text="Save", command=self._save).pack(side="left", padx=4)
        ttk.Button(actions, text="Load", command=self._load).pack(side="left", padx=4)
        ttk.Button(actions, text="New business", command=self._new_business).pack(side="left", padx=4)

        metrics = ttk.Frame(shell)
        metrics.pack(fill="x", pady=(0, 14))
        self.metric_labels: dict[str, ttk.Label] = {}
        for title, key in (("AVAILABLE CASH", "cash"), ("TODAY'S REVENUE", "revenue"), ("TODAY'S PROFIT", "profit"), ("BUSINESS DAY", "day")):
            card = ttk.Frame(metrics, style="Card.TFrame", padding=(15, 12))
            card.pack(side="left", fill="x", expand=True, padx=(0, 10))
            ttk.Label(card, text=title, style="Muted.TLabel").pack(anchor="w")
            value = ttk.Label(card, text="—", style="Metric.TLabel")
            value.pack(anchor="w", pady=(4, 0))
            self.metric_labels[key] = value
        tabs = ttk.Notebook(shell)
        tabs.pack(fill="both", expand=True)
        self.overview_tab = ttk.Frame(tabs, padding=16)
        self.products_tab = ttk.Frame(tabs, padding=16)
        self.employees_tab = ttk.Frame(tabs, padding=16)
        self.market_tab = ttk.Frame(tabs, padding=16)
        self.reports_tab = ttk.Frame(tabs, padding=16)
        for page, title in (
            (self.overview_tab, "Daily operations"),
            (self.products_tab, "Products & suppliers"),
            (self.employees_tab, "Employees"),
            (self.market_tab, "Market & growth"),
            (self.reports_tab, "Financial reports"),
        ):
            tabs.add(page, text=title)
        self._build_overview()
        self._build_products()
        self._build_employees()
        self._build_market()
        self._build_reports()
        self.refresh()

    def _build_overview(self) -> None:
        frame = self.overview_tab
        top = ttk.Frame(frame)
        top.pack(fill="x")
        summary = ttk.Frame(top, style="Card.TFrame", padding=18)
        summary.pack(side="left", fill="both", expand=True, padx=(0, 12))
        ttk.Label(summary, text="Daily outlook", style="Section.TLabel").pack(anchor="w")
        ttk.Label(summary, text="Your store runs one day at a time. Review inventory and staffing before advancing.", style="Card.TLabel", wraplength=560).pack(anchor="w", pady=(8, 14))
        self.state_label = ttk.Label(summary, text="", style="Card.TLabel")
        self.state_label.pack(anchor="w")
        controls = ttk.Frame(top, style="Card.TFrame", padding=18)
        controls.pack(side="left", fill="y")
        ttk.Label(controls, text="Take action", style="Section.TLabel").pack(anchor="w")
        ttk.Button(controls, text="Simulate next day", style="Accent.TButton", command=lambda: self._error(self._simulate)).pack(fill="x", pady=(12, 6))
        ttk.Button(controls, text="Expand business ($500)", command=lambda: self._error(self._expand)).pack(fill="x", pady=6)
        ttk.Label(frame, text="Latest result", style="Section.TLabel").pack(anchor="w", pady=(20, 8))
        self.result_label = ttk.Label(frame, text="Create your first day to see sales and operating results.", wraplength=900)
        self.result_label.pack(anchor="w")

    def _build_products(self) -> None:
        frame = self.products_tab
        panel = self._panel(frame, "Product catalog")
        columns = ("product", "price", "cost", "stock", "demand")
        self.product_tree = ttk.Treeview(panel, columns=columns, show="headings", height=5)
        for column, heading, width in (
            ("product", "Product", 230), ("price", "Price", 120), ("cost", "Unit cost", 120),
            ("stock", "In stock", 100), ("demand", "Base demand / day", 170),
        ):
            self.product_tree.heading(column, text=heading)
            self.product_tree.column(column, width=width, anchor="w")
        self.product_tree.pack(fill="x")
        add = self._panel(frame, "Add a product")
        row = ttk.Frame(add, style="Card.TFrame")
        row.pack(fill="x")
        self.new_product_name = self._entry(row, "Name", width=18)
        self.new_product_price = self._entry(row, "Price ($)", width=12)
        self.new_product_cost = self._entry(row, "Unit cost ($)", width=12)
        self.new_product_demand = self._entry(row, "Expected demand/day", "8", width=12)
        ttk.Button(row, text="Add product", command=lambda: self._error(self._add_product)).pack(side="left", padx=(14, 0), pady=(28, 0))
        manage = self._panel(frame, "Manage selected product")
        row = ttk.Frame(manage, style="Card.TFrame")
        row.pack(fill="x")
        self.update_price_entry = self._entry(row, "New selling price ($)", width=15)
        self.purchase_quantity = self._entry(row, "Purchase quantity", "20", width=12)
        self.supplier_var = tk.StringVar()
        ttk.Label(row, text="Supplier").pack(side="left", padx=(14, 4), pady=(28, 0))
        self.supplier_combo = ttk.Combobox(row, textvariable=self.supplier_var, state="readonly", width=20)
        self.supplier_combo.pack(side="left", padx=(0, 8), pady=(28, 0))
        ttk.Button(row, text="Update price", command=lambda: self._error(self._update_price)).pack(side="left", padx=4, pady=(28, 0))
        ttk.Button(row, text="Buy stock", command=lambda: self._error(self._buy_stock)).pack(side="left", padx=4, pady=(28, 0))
        suppliers = self._panel(frame, "Supplier directory")
        row = ttk.Frame(suppliers, style="Card.TFrame")
        row.pack(fill="x")
        self.supplier_name_entry = self._entry(row, "Supplier name", width=20)
        self.supplier_cost_entry = self._entry(row, "Selected product quote ($)", width=18)
        ttk.Button(row, text="Add supplier", command=lambda: self._error(self._add_supplier)).pack(side="left", padx=(14, 0), pady=(28, 0))

    def _build_employees(self) -> None:
        frame = self.employees_tab
        panel = self._panel(frame, "Your team")
        self.employee_tree = ttk.Treeview(panel, columns=("name", "role", "wage", "bonus"), show="headings", height=9)
        for column, title, width in (("name", "Name", 200), ("role", "Role", 220), ("wage", "Daily wage", 160), ("bonus", "Productivity boost", 180)):
            self.employee_tree.heading(column, text=title)
            self.employee_tree.column(column, width=width, anchor="w")
        self.employee_tree.pack(fill="x")
        ttk.Button(panel, text="Fire selected employee", command=lambda: self._error(self._fire_employee)).pack(anchor="w", pady=(10, 0))
        hire = self._panel(frame, "Hire an employee")
        row = ttk.Frame(hire, style="Card.TFrame")
        row.pack(fill="x")
        self.employee_name = self._entry(row, "Name", width=20)
        self.employee_role = self._entry(row, "Role", "Sales associate", width=20)
        self.employee_wage = self._entry(row, "Daily wage ($)", "85", width=15)
        self.employee_bonus = self._entry(row, "Productivity boost (0.05 = 5%)", "0.05", width=24)
        ttk.Button(row, text="Hire employee", command=lambda: self._error(self._hire_employee)).pack(side="left", padx=(14, 0), pady=(28, 0))
        ttk.Label(frame, text="Payroll is deducted from cash each business day. Team productivity can increase customer demand.", wraplength=850).pack(anchor="w", pady=(2, 0))

    def _build_market(self) -> None:
        frame = self.market_tab
        panel = self._panel(frame, "Market conditions")
        self.market_label = ttk.Label(panel, text="", style="Card.TLabel")
        self.market_label.pack(anchor="w")
        campaign = self._panel(frame, "Advertising")
        ttk.Label(campaign, text="Run a three-day campaign to boost demand. It costs $25 per campaign day.", style="Card.TLabel").pack(anchor="w")
        ttk.Button(campaign, text="Launch campaign", command=lambda: self._error(self._advertise)).pack(anchor="w", pady=(10, 0))
        competition = self._panel(frame, "Competitors")
        ttk.Label(competition, text="Competitors divide local customer demand. Add competing businesses to the market.", style="Card.TLabel").pack(anchor="w")
        row = ttk.Frame(competition, style="Card.TFrame")
        row.pack(fill="x", pady=(8, 0))
        self.competitor_entry = self._entry(row, "Competitor name", width=26)
        ttk.Button(row, text="Add competitor", command=lambda: self._error(self._add_competitor)).pack(side="left", padx=(14, 0), pady=(28, 0))
        self.competitor_list = ttk.Label(competition, text="", style="Card.TLabel")
        self.competitor_list.pack(anchor="w", pady=(10, 0))
        growth = self._panel(frame, "Business expansion")
        ttk.Label(growth, text="Invest $500 to grow your business. Each level adds 15% potential customer reach.", style="Card.TLabel").pack(anchor="w")
        ttk.Button(growth, text="Expand business ($500)", command=lambda: self._error(self._expand)).pack(anchor="w", pady=(10, 0))

    def _build_reports(self) -> None:
        frame = self.reports_tab
        panel = self._panel(frame, "Financial history")
        columns = ("day", "revenue", "operating", "cogs", "profit", "cash", "sales", "satisfaction")
        self.report_tree = ttk.Treeview(panel, columns=columns, show="headings", height=12)
        for column, title, width in (
            ("day", "Day", 55), ("revenue", "Revenue", 105), ("operating", "Operating costs", 125),
            ("cogs", "Cost of goods", 115), ("profit", "Profit", 105), ("cash", "Cash", 110),
            ("sales", "Units sold", 90), ("satisfaction", "Satisfaction", 105),
        ):
            self.report_tree.heading(column, text=title)
            self.report_tree.column(column, width=width, anchor="w")
        self.report_tree.pack(fill="both", expand=True)
        self.report_totals = ttk.Label(frame, text="")
        self.report_totals.pack(anchor="w", pady=(0, 8))
        self.bankruptcy_label = ttk.Label(frame, text="", foreground="#b42318")
        self.bankruptcy_label.pack(anchor="w")

    def _simulate(self) -> None:
        assert self.engine is not None
        record = self.engine.simulate_day()
        self.refresh()
        self.result_label.configure(
            text=(
                f"Day {record.day}: sold {record.units_sold} of {record.units_requested} requested units. "
                f"Revenue {dollars(record.revenue)} · Operating costs {dollars(record.operating_expenses)} · "
                f"Cost of goods {dollars(record.cost_of_goods)} · Net profit {dollars(record.profit)}. "
                f"Closing cash: {dollars(record.ending_cash)}."
                + (f" {record.notes}" if record.notes else "")
            )
        )

    def _selected_product(self) -> Product:
        assert self.business is not None
        selection = self.product_tree.selection()
        if not selection:
            raise ValueError("Select a product first.")
        name = self.product_tree.item(selection[0], "values")[0]
        return self.business.products[name]

    def _add_product(self) -> None:
        assert self.business is not None
        product = Product(
            self.new_product_name.get().strip(),
            self._parse_decimal(self.new_product_price.get(), "Price"),
            self._parse_decimal(self.new_product_cost.get(), "Unit cost"),
            self._parse_int(self.new_product_demand.get(), "Expected daily demand"),
        )
        self.business.add_product(product)
        self.new_product_name.delete(0, "end")
        self.refresh()

    def _update_price(self) -> None:
        product = self._selected_product()
        product.set_price(self._parse_decimal(self.update_price_entry.get(), "Price"))
        self.refresh()

    def _buy_stock(self) -> None:
        assert self.business is not None
        product = self._selected_product()
        selected_supplier = self.supplier_var.get()
        supplier = next((item for item in self.business.suppliers if item.name == selected_supplier), None)
        self.business.buy_inventory(product.name, self._parse_int(self.purchase_quantity.get(), "Purchase quantity"), supplier)
        self.refresh()

    def _add_supplier(self) -> None:
        assert self.business is not None
        product = self._selected_product()
        quote = self._parse_decimal(self.supplier_cost_entry.get(), "Supplier quote")
        self.business.add_supplier(Supplier(self.supplier_name_entry.get().strip(), {product.name: quote}))
        self.refresh()

    def _hire_employee(self) -> None:
        assert self.business is not None
        try:
            bonus = float(self.employee_bonus.get())
        except ValueError:
            raise ValueError("Productivity boost must be a decimal number.") from None
        self.business.hire(Employee(
            self.employee_name.get().strip(),
            self.employee_role.get().strip(),
            self._parse_decimal(self.employee_wage.get(), "Daily wage"),
            bonus,
        ))
        self.refresh()

    def _fire_employee(self) -> None:
        selection = self.employee_tree.selection()
        if not selection:
            raise ValueError("Select an employee first.")
        self.business.fire(self.employee_tree.index(selection[0]))
        self.refresh()

    def _advertise(self) -> None:
        assert self.engine is not None
        self.engine.start_advertising(3)
        self.refresh()

    def _add_competitor(self) -> None:
        assert self.business is not None
        name = self.competitor_entry.get().strip()
        if not name:
            raise ValueError("Competitor name cannot be empty.")
        if any(existing.casefold() == name.casefold() for existing in self.business.competitors):
            raise ValueError("That competitor is already in the market.")
        self.business.competitors.append(name)
        self.competitor_entry.delete(0, "end")
        self.refresh()

    def _expand(self) -> None:
        assert self.business is not None
        self.business.expand()
        self.refresh()

    def _save(self) -> None:
        assert self.business is not None
        path = filedialog.asksaveasfilename(
            parent=self.root, title="Save business", defaultextension=".json",
            filetypes=(("Business save", "*.json"),),
        )
        if path:
            try:
                self.business.save(path)
            except OSError as error:
                messagebox.showerror("Save failed", str(error), parent=self.root)
                return
            messagebox.showinfo("Business saved", "Your business progress has been saved.", parent=self.root)

    def _load(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root, title="Load business", filetypes=(("Business save", "*.json"),),
        )
        if not path:
            return
        try:
            business = Business.load(path)
        except (OSError, ValueError, KeyError, TypeError) as error:
            messagebox.showerror("Load failed", str(error), parent=self.root)
            return
        self.business = business
        self.engine = SimulationEngine(business, seed=7)
        self.show_dashboard()

    def _new_business(self) -> None:
        if messagebox.askyesno("Start over?", "Start a new business? Unsaved progress will be lost.", parent=self.root):
            self.business = None
            self.engine = None
            self.show_setup()

    def refresh(self) -> None:
        assert self.business is not None
        business = self.business
        latest = business.financial_history[-1] if business.financial_history else None
        self.metric_labels["cash"].configure(text=dollars(business.cash))
        self.metric_labels["revenue"].configure(text=dollars(latest.revenue) if latest else "$0.00")
        self.metric_labels["profit"].configure(text=dollars(latest.profit) if latest else "$0.00")
        self.metric_labels["day"].configure(text=str(business.day))
        self.state_label.configure(
            text=f"Day {business.day + 1} is ready · {len(business.employees)} employees · "
            f"{business.satisfaction}% customer satisfaction · {business.expansion_level} expansion level"
            + (" · BANKRUPT" if business.bankrupt else "")
        )
        self.product_tree.delete(*self.product_tree.get_children())
        for product in business.products.values():
            self.product_tree.insert("", "end", values=(
                product.name, dollars(product.price), dollars(product.unit_cost),
                business.inventory.quantity(product.name), product.base_demand,
            ))
        self.employee_tree.delete(*self.employee_tree.get_children())
        for employee in business.employees:
            self.employee_tree.insert("", "end", values=(
                employee.name, employee.role, dollars(employee.daily_wage), f"{employee.productivity_bonus:.0%}",
            ))
        supplier_names = [supplier.name for supplier in business.suppliers]
        self.supplier_combo.configure(values=supplier_names)
        self.supplier_var.set(supplier_names[0] if supplier_names else "")
        if hasattr(self, "market_label"):
            self.market_label.configure(
                text=f"Economy: {business.economy:.2f}×    Seasonal demand: varies by day    "
                f"Customer satisfaction: {business.satisfaction}%    Expansion level: {business.expansion_level}"
            )
            self.competitor_list.configure(
                text="Competitors: " + (", ".join(business.competitors) if business.competitors else "None")
            )
        self.report_tree.delete(*self.report_tree.get_children())
        for record in reversed(business.financial_history):
            self.report_tree.insert("", "end", values=(
                record.day, dollars(record.revenue), dollars(record.operating_expenses),
                dollars(record.cost_of_goods), dollars(record.profit), dollars(record.ending_cash),
                record.units_sold, f"{record.satisfaction}%",
            ))
        total_revenue = money(sum((record.revenue for record in business.financial_history), Decimal("0")))
        total_profit = money(sum((record.profit for record in business.financial_history), Decimal("0")))
        self.report_totals.configure(
            text=f"All-time revenue {dollars(total_revenue)}    All-time profit {dollars(total_profit)}    "
            f"Current net worth {dollars(business.net_worth)}"
        )
        self.bankruptcy_label.configure(
            text="BANKRUPTCY: this business can no longer continue." if business.bankrupt else ""
        )
