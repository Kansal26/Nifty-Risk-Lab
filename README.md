# nifty-risk-lab

A disciplined, reproducible finance analytics and market risk laboratory in Python focusing on the **NIFTY 50** index and **India VIX**.

Built for rigorous equity risk measurement, volatility dynamics, and market regime analysis without look-ahead bias or synthetic data.

---

## Power BI Dashboard

A four-page report built in the Power BI service on the tidy datasets in `exports/`. Data as of 18 November 2026.

### 1. Market Overview
Latest closes and India VIX, with NIFTY 50 and Bank NIFTY rebased to 100.

![Market Overview](docs/screenshots/01_market_overview.png)

### 2. Risk and Volatility
India VIX against realized volatility, drawdown, 99% VaR breaches and backtest results. NIFTY 50 Normal 99% VaR had 50 exceptions against 26.7 expected.

![Risk and Volatility](docs/screenshots/02_risk_volatility.png)

### 3. Cross-Market Linkages
60-day rolling correlations of NIFTY 50 with the S&P 500, Brent crude, USD/INR and the US 10-year yield.

![Cross-Market Linkages](docs/screenshots/03_cross_market.png)

### 4. Budget Event Study
Returns and India VIX around nine Union Budgets. The sample is small, so read the results with caution.

![Budget Event Study](docs/screenshots/04_budget_event_study.png)

---

## Project Structure

```text
nifty-risk-lab/
├── data/
│   ├── raw/                   # Raw downloaded market data (untouched)
│   │   ├── nifty50_raw.csv
│   │   ├── bank_nifty_raw.csv
│   │   ├── india_vix_raw.csv
│   │   ├── sp500_raw.csv
│   │   ├── brent_crude_raw.csv
│   │   ├── usdinr_raw.csv
│   │   ├── us10y_yield_raw.csv
│   │   └── budget_events.csv      # Verified Union Budget presentation dates
│   └── clean/                 # Master aligned dataset & intermediate parquets
│       ├── market_daily.parquet
│       ├── market_daily.csv
│       ├── risk_metrics.parquet   # Daily risk analytics & VaR forecasts
│       ├── risk_metrics.csv
│       ├── vix_analysis.parquet   # India VIX vs Realized Vol & VRP spread
│       ├── vix_analysis.csv
│       ├── budget_event_study.parquet # Budget abnormal returns & CARs
│       ├── budget_event_study.csv
│       ├── budget_event_trajectories.parquet # Daily event window panel
│       └── budget_event_trajectories.csv
├── exports/                   # Tidy analytical datasets & Excel workbook for Power BI
│   ├── nifty_risk_lab.xlsx    # Multi-sheet Excel workbook with formatted native tables
│   ├── market_daily.csv       # Daily pricing, rebased indices (base 100), and returns
│   ├── risk_metrics.csv       # Rolling volatilities, drawdowns, VaR levels & exceptions
│   ├── vol_comparison.csv     # Implied vs trailing & retrospective forward realized vol
│   ├── var_backtest.csv       # Kupiec POF backtest results for 95% and 99% VaR
│   ├── budget_events_summary.csv # Budget event study cross-sectional summary
│   ├── budget_event_paths.csv # Daily event trajectories with cross-event average
│   ├── correlations.csv       # Rolling 60d correlations with global series
│   ├── date_table.csv         # Calendar date dimension table with budget flags
│   └── kpi_summary.csv        # Executive KPI metric deck for dashboard cards
├── docs/
│   ├── screenshots/           # Power BI dashboard page images
│   ├── figures/               # High-resolution risk distribution & VaR charts
│   │   ├── returns_distribution.png
│   │   ├── rolling_volatility.png
│   │   ├── drawdown_curve.png
│   │   ├── var_exceptions.png
│   │   ├── vix_vs_trailing_vol.png
│   │   ├── volatility_risk_premium_over_time.png
│   │   ├── vix_vs_forward_realized_scatter.png
│   │   ├── atm_option_greeks_surface.png
│   │   └── budget_event_study_car.png
│   ├── METHODS.md             # Mathematical definitions, Black-Scholes & event study formulas
│   ├── DATA_DICTIONARY.md     # Complete column units, data types, and definitions
│   ├── DATA_QUALITY.md        # Audit table of missing, filled, stale, and 5-sigma moves
│   ├── RISK_FINDINGS.md       # VaR backtest analysis, VRP breakdown & tail risk findings
│   ├── EVENT_FINDINGS.md      # Union Budget event study empirical findings & limitations
│   ├── POWERBI_GUIDE.md       # Data model, DAX measures, visual layouts & limitations
│   └── PHASE_1_REPORT.md      # Phase 1 delivery report
├── notebooks/
│   └── option_greeks_surface.ipynb # ATM NIFTY option pricing & Greeks surface analysis
├── src/
│   ├── __init__.py
│   ├── download_data.py       # Ingests raw market data from Yahoo Finance
│   ├── clean_data.py          # Calendar alignment, 3-day fill limit, and auditing
│   ├── risk.py                # Volatility, drawdowns, VaR models & backtests
│   ├── vix_analysis.py        # India VIX vs realized vol, VRP spread & scatter analysis
│   ├── options.py             # European option pricing, Greeks, and implied vol solver
│   ├── event_study.py         # Union Budget event study, CAR analysis & market models
│   └── export_powerbi.py      # Generates tidy CSV exports & date dimension table
├── tests/
│   ├── test_data_pipeline.py  # Tests for unique dates, sorting, alignment, and fill limit
│   ├── test_risk_metrics.py   # Hand-calculated tests for drawdowns, volatility, and VaR
│   ├── test_vix_comparison.py # Tests for trailing/forward realized volatility and VRP
│   ├── test_options.py        # Tests for Hull benchmark, put-call parity, finite diffs & IV
│   ├── test_event_study.py    # Tests for market model OLS, synthetic ARs & calendar roll
│   └── test_export_powerbi.py # Tests for Power BI tidy CSV schemas and ISO dates
├── pyproject.toml             # Ruff and Pytest configurations
├── requirements.txt           # Minimal pinned dependencies
└── README.md
```

---

## Quickstart

```bash
# Set up virtual environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run tests & lint checks
ruff check .
pytest -v

# Run complete pipeline
python -m src.download_data
python -m src.clean_data
python -m src.risk
python -m src.vix_analysis
python -m src.event_study
python -m src.export_powerbi
```

For mathematical formulas and assumptions, see [METHODS.md](docs/METHODS.md).  
For complete column schemas and units, see [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).  
For the data quality audit, see [DATA_QUALITY.md](docs/DATA_QUALITY.md).  
For risk analytics, VaR backtests & VRP findings, see [RISK_FINDINGS.md](docs/RISK_FINDINGS.md).  
For Union Budget event study findings & limitations, see [EVENT_FINDINGS.md](docs/EVENT_FINDINGS.md).  
For Power BI web data modeling & DAX measures, see [POWERBI_GUIDE.md](docs/POWERBI_GUIDE.md).  
For option pricing and Greeks surfaces, see [option_greeks_surface.ipynb](notebooks/option_greeks_surface.ipynb).
