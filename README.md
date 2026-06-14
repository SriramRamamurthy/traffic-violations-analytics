# 🚦 Traffic Violations Insight System

[cite_start]An enterprise-grade data analytics and engineering platform designed to process, optimize, index, and visualize high-volume urban traffic safety records (≈ 10 Lakh rows)[cite: 5, 7]. [cite_start]Built using Python, SQLAlchemy, SQLite, and an interactive Streamlit dashboard interface[cite: 1, 5].

---

## 🏗️ Project Architecture Layout

The platform uses a strict separation of concerns to decouple the heavy Extract-Transform-Load (ETL) pipeline from the dashboard interface components:

```text
traffic-violations-analytics/
│
├── config/
│   └── database.py          # Database infrastructure & connection pool engine
│
├── src/
│   ├── __init__.py
│   ├── cleaning.py          # Vectorized data transformation pipeline
│   ├── features.py          # Analytical feature engineering components
│   └── repository.py        # Database loading, streaming, and indexing scripts
│
├── views/
│   ├── __init__.py
│   ├── filters.py           # Reactive sidebar UI filter widgets
│   ├── kpis.py              # Analytical aggregate summary metric cards
│   └── charts.py            # Plotly distributions and geospatial hot-mapping
│
├── app.py                   # Main Streamlit UI entry point
└── run_migration.py         # Standalone batch data migration script
```
