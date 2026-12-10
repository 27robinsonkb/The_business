# Venture Day

Venture Day is an object-oriented virtual business simulator with a browser interface built with Streamlit and a desktop interface built with Python's standard library and Tkinter. The simulation domain is independent from both interfaces, and customer demand uses a seedable random-number generator for reproducible play and tests.

## Run

Requires Python 3.10 or later with Tkinter available.

For the browser app, install dependencies and start Streamlit:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For the desktop app:

```powershell
python main.py
```

`python run.py` is also available as a desktop development launcher.

## Publish a public web app

1. Push this project to a **public** GitHub repository.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and choose **Create app**.
3. Select the repository and branch, set the app file path to `app.py`, and deploy.

The deployed app gets a shareable `streamlit.app` URL. Browser-session progress is temporary; use the **Download business save** button to keep a JSON save between visits. Each visitor's game runs in their own session.

## Test

```powershell
python -m unittest discover -v
```

Create a business with a starting budget and opening inventory, then manage products, supplier quotes, employees, advertising, competitors, and expansion. Each simulated day deducts overhead, payroll, and campaign costs; models seasonal and economic demand; limits sales to stock on hand; and records revenue, cost of goods, profit, cash, and customer satisfaction. Save and load business progress as JSON from the dashboard.

## Project layout

- `src/domain/`: business, product, inventory, employee, supplier, customer, finance, and simulation classes.
- `src/ui.py`: Tkinter desktop interface.
- `app.py`: Streamlit browser interface.
- `tests/`: focused unit tests for pricing, inventory, payroll, revenue, profit, bankruptcy, and save/load randomness.