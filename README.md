# 🚚 Smart Logistics Management & Analytics Platform

A full-stack analytics application built with **Python**, **MySQL**, and **Streamlit** that consolidates logistics data and provides real-time operational insights.

---

## 📁 Project Structure

```
smart_logistics/
│
├── app.py                        # Streamlit entry point
├── db.py                         # MySQL connection utility
├── load_data.py                  # CSV → MySQL loader
├── requirements.txt
│
├── data_generation/
│   └── generate_data.py          # Generates 6 CSV datasets (70,000+ records)
│
├── data/                         # CSV files (auto-created by generate_data.py)
│   ├── courier_staff.csv
│   ├── routes.csv
│   ├── warehouses.csv
│   ├── shipments.csv
│   ├── shipment_tracking.csv
│   └── costs.csv
│
├── sql/
│   └── schema.sql                # MySQL table definitions
│
└── pages/
    ├── overview.py               # Home dashboard
    ├── shipment_search.py        # Search & filter shipments
    ├── kpi_dashboard.py          # Operational KPIs
    ├── delivery_performance.py   # Route & delivery analytics
    ├── courier_performance.py    # Courier metrics
    ├── cost_analytics.py         # Cost breakdowns
    ├── cancellation_analysis.py  # Cancellation patterns
    └── warehouse_insights.py     # Warehouse capacity & traffic
```

---

## ⚙️ Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.10+ |
| MySQL | 8.0+ |
| VS Code | Latest |

---

## 🚀 Setup Steps (VS Code)

### Step 1 – Clone / open the project
Open VS Code, then open this `smart_logistics/` folder.

### Step 2 – Create a virtual environment
Open the VS Code terminal (`Ctrl + `` ` ``):

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### Step 3 – Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 – Configure MySQL credentials

Edit **two files** and set your MySQL password:

1. `db.py` → `"password": "your_password"`
2. `load_data.py` → `"password": "your_password"`

### Step 5 – Create the database & tables

Open MySQL Workbench (or terminal) and run:

```sql
SOURCE sql/schema.sql;
```

Or via terminal:

```bash
mysql -u root -p < sql/schema.sql
```

### Step 6 – Generate sample data (70,000 shipments)

```bash
python data_generation/generate_data.py
```

This creates 6 CSV files inside the `data/` folder.

### Step 7 – Load data into MySQL

```bash
python load_data.py
```

You should see each table load with progress messages.

### Step 8 – Launch the Streamlit app

```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**

---

## 🗂️ Dashboard Pages

| Page | Description |
|------|-------------|
| 🏠 Overview | Live shipment count, status breakdown, recent shipments |
| 🔎 Shipment Search | Filter by ID, status, city, courier, date range |
| 📊 KPI Dashboard | Core metrics + monthly & weekly trends |
| 📈 Delivery Performance | Route delays, on-time %, delivery vs distance |
| 👤 Courier Performance | Shipments handled, on-time %, rating by vehicle |
| 💰 Cost Analytics | Fuel/labor/misc breakdown, cost per route, cost vs weight |
| ❌ Cancellation Analysis | Rates by origin, courier, destination, month |
| 🏭 Warehouse Insights | Capacity by city/state, traffic heatmap |

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `mysql.connector.errors.InterfaceError` | Check MySQL is running; verify credentials in `db.py` |
| `ModuleNotFoundError: streamlit` | Activate venv, run `pip install -r requirements.txt` |
| Blank charts | Ensure `load_data.py` completed without errors |
| Slow queries | Add indexes — `schema.sql` already includes them |

---

## 🧠 Skills Demonstrated

- **Python scripting** – data generation, CSV parsing, DB loading
- **MySQL** – normalized schema, FK constraints, indexes, complex JOINs & aggregations
- **Streamlit** – multi-page app, interactive filters, charts, KPIs
- **Data Analysis** – route performance, courier benchmarking, cost transparency

---

## 📌 Submission Checklist

- [ ] All 6 CSV files generated
- [ ] MySQL schema created & data loaded
- [ ] Streamlit app runs without errors
- [ ] All 8 dashboard pages working
- [ ] Code pushed to GitHub
- [ ] README included
- [ ] Live evaluation session booked
