# Power BI Artifacts & Screenshot Checklist

Place the refreshed Power BI report package and exported dashboard page screenshots in this directory (`powerbi/`) so they link cleanly from the repository root `README.md`.

## Data Source
- Primary workbook: `../exports/nifty_risk_lab.xlsx` (9 native Excel Tables with typed `yyyy-mm-dd` dates, CVaR, EWMA VaR, Student-t VaR, and Christoffersen backtest metrics).
- Data model relationships and DAX measures: `../docs/POWERBI_GUIDE.md`.

## Required Deliverables in `powerbi/`
- [ ] `nifty_risk_lab.pbix` — Saved Power BI report file connected to `exports/nifty_risk_lab.xlsx` (or downloaded from Power BI Service via `File -> Download this file`).
- [ ] `powerbi_page1_overview.png` — Screenshot of **Page 1: Market Overview** (KPI cards for Latest NIFTY 50 Close, Latest Daily Return, Latest India VIX, Bank NIFTY Close; rebased `idx100` comparative line chart; India VIX area chart).
- [ ] `powerbi_page2_risk.png` — Screenshot of **Page 2: Risk and Volatility** (20D Realized Vol, VIX minus Realized Vol spread, Current Drawdown, 99% VaR Exceptions; Implied vs Trailing 21D Vol chart; underwater drawdown curve; 99% Normal vs EWMA vs Student-t VaR breach scatter & Kupiec/Christoffersen backtest matrix).
- [ ] `powerbi_page3_linkages.png` — Screenshot of **Page 3: Cross-Market Linkages** (60-day rolling correlations of NIFTY 50 against S&P 500, USD/INR, Brent Crude, and US 10Y Treasury Yield, plus regime summary table).
- [ ] *(Optional)* `powerbi_page4_budget.png` — Screenshot of **Page 4: Budget Event Study** (`CAR[-5, +5]` trajectories with `'Average'` overlay and 9-Budget summary table).
