# 🚕 RideIQ — Universal Ride Price Comparison Engine

> A polished fare estimation and comparison tool that shows you the cheapest, fastest, and best-value ride option across providers. 
![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?style=flat-square)
![Plotly](https://img.shields.io/badge/Plotly-5.18+-green?style=flat-square)

---

## 📌 Project Objective

RideIQ simulates what a real multi-provider ride comparison product looks like under the hood. A user enters a pickup and destination, and the engine estimates fares for UberX, Lyft, Taxi, UberBlack, and Lyft Lux — then recommends the Cheapest, Fastest, and Best Value option using a transparent scoring model.

This project demonstrates:
- **Product thinking** — recommendation logic with clear user value
- **Backend modelling** — provider-specific pricing formulas with surge simulation
- **Data engineering** — normalised scoring, distance estimation, time-of-day effects
- **Visualisation** — five analytics charts covering fare breakdown, surge impact, and distance scaling
- **Clean architecture** — modular `utils/` package separating pricing, scoring, and charts

---

## 🧠 Why This Matters

Real ride-hailing APIs (Uber, Lyft) are restricted or require production approval. Rather than pretend to call them, this project honestly models pricing using documented rate structures — and builds an analytics layer on top that is arguably more insightful than raw API prices.

This is the same approach used by price comparison startups: model the underlying economics, calibrate against observed data, and surface actionable recommendations.

---

## 📊 Pricing Model

### Formula (per provider)

```
fare = max(
    (base_fare + distance × per_mile + duration × per_minute + service_fee) × surge_multiplier,
    minimum_fare
)
```

### Provider rates (US urban market approximation)

| Provider   | Base  | /mile | /min  | Min Fare | Fee   |
|------------|-------|-------|-------|----------|-------|
| UberX      | $1.20 | $1.10 | $0.22 | $5.00    | $2.75 |
| Lyft       | $1.00 | $1.05 | $0.20 | $4.50    | $2.50 |
| Taxi       | $3.00 | $2.50 | $0.40 | $8.00    | $0.50 |
| UberBlack  | $8.00 | $3.75 | $0.65 | $20.00   | $4.50 |
| Lyft Lux   | $7.50 | $3.50 | $0.60 | $18.00   | $4.00 |

### Surge multipliers by traffic

| Traffic   | Surge |
|-----------|-------|
| Low       | 1.0×  |
| Moderate  | 1.2×  |
| High      | 1.5×  |
| Gridlock  | 2.1×  |

---

## 🎯 Recommendation Logic

Three recommendation tags are assigned:

| Tag | Logic |
|-----|-------|
| 🏆 Cheapest | Lowest `total_fare` |
| ⚡ Fastest | Lowest `wait_time + ride_duration` |
| 💎 Best Value | Weighted score: 60% price + 40% time, normalised across providers |

The Best Value score is computed by normalising both fare and total time to [0,1] and computing a weighted inverse — so a provider that is moderately cheap and moderately fast can outrank one that is cheapest but slowest.

---

## 📈 Analytics Charts

1. **Fare Breakdown** — stacked bar showing base/distance/time/surge components per provider
2. **Time Breakdown** — wait time vs ride duration per provider
3. **Surge Impact** — how fare scales across traffic levels for each provider
4. **Distance vs Fare** — price curves from 0.5 to 25 miles
5. **Fare by Hour** — how time-of-day affects estimated price

---

## 🗂 Project Structure

```
ride-price-engine/
├── app.py                  # Streamlit dashboard
├── requirements.txt
├── README.md
└── utils/
    ├── __init__.py
    ├── pricing.py          # Provider configs + fare estimation
    ├── scoring.py          # Recommendation tagging + ranking
    └── charts.py           # All Plotly chart builders
```

---

## 🛠 Tech Stack

| Tool | Role |
|------|------|
| Python 3.10+ | Core language |
| Streamlit | Dashboard framework |
| Plotly | Interactive charts |
| Pandas | Data manipulation |
| NumPy | Numerical computation |

---

## 🚀 How to Run Locally

```bash
git clone https://github.com/yourusername/ride-price-engine.git
cd ride-price-engine
pip install -r requirements.txt
python -m streamlit run app.py
```

Opens at `http://localhost:8501`.


---

## ⚠️ Disclaimer

This project uses pricing formulas modelled from publicly available information about ride-hailing services. It does not connect to official Uber, Lyft, or taxi APIs. All estimates are approximations intended for comparison purposes and portfolio demonstration only.