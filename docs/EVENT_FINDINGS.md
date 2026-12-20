# Union Budget Event Study: Findings & Empirical Analysis (2019–2026)

This report details the empirical findings from an event study evaluating the market impact of the **9 most recent Government of India Union Budget presentations** (July 2019 to February 2026) on the **NIFTY 50**, **Bank NIFTY**, **India VIX**, and **USD/INR**. All 9 presentations were delivered by Union Finance Minister Nirmala Sitharaman.

---

## 1. Executive Summary (Parametric & Non-Parametric Inference, $n = 9$)

Because $n = 9$ events provide low statistical power under Gaussian $t$-tests and can be distorted by single outliers (such as the $+8.99\%$ post-budget rally in February 2021), the table below pairs parametric Student's $t$-tests with an **exact two-sided binomial sign test** ($H_0: \text{median} = 0$) and a **10,000-resample percentile bootstrap 95% confidence interval** (`seed = 42`):

| Metric | Mean | Median | SE | $t$-stat ($p$-val) | Positive / Non-Zero | Sign Test $p$-val | Bootstrap 95% CI | Significant at 5%? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NIFTY 50 Day-0 AR** | $+0.042\%$ | $-0.245\%$ | $0.634\%$ | $+0.066$ ($0.9490$) | $2 / 9$ | $0.1797$ | $[-0.968\%, +1.325\%]$ | **No** |
| **NIFTY 50 $CAR[-1, +1]$** | $+0.710\%$ | $+0.524\%$ | $0.842\%$ | $+0.842$ ($0.4240$) | $5 / 9$ | $1.0000$ | $[-0.791\%, +2.306\%]$ | **No** |
| **NIFTY 50 $CAR[0, +5]$** | $+0.817\%$ | $+0.309\%$ | $1.158\%$ | $+0.705$ ($0.5006$) | $5 / 9$ | $1.0000$ | $[-1.071\%, +3.237\%]$ | **No** |
| **NIFTY 50 $CAR[-5, +5]$** | $-0.526\%$ | $+0.523\%$ | $0.742\%$ | $-0.708$ ($0.4989$) | $5 / 9$ | $1.0000$ | $[-1.912\%, +0.827\%]$ | **No** |
| **Bank NIFTY Day-0 AR** | $+0.162\%$ | $+0.087\%$ | $0.241\%$ | $+0.673$ ($0.5197$) | $6 / 9$ | $0.5078$ | $[-0.280\%, +0.595\%]$ | **No** |
| **Bank NIFTY $CAR[-1, +1]$** | $+0.284\%$ | $+0.325\%$ | $0.455\%$ | $+0.625$ ($0.5492$) | $5 / 9$ | $1.0000$ | $[-0.494\%, +1.178\%]$ | **No** |
| **Bank NIFTY $CAR[0, +5]$** | $-0.208\%$ | $+0.361\%$ | $0.483\%$ | $-0.431$ ($0.6777$) | $6 / 9$ | $0.5078$ | $[-1.182\%, +0.580\%]$ | **No** |
| **Bank NIFTY $CAR[-5, +5]$** | $+0.686\%$ | $+0.473\%$ | $1.002\%$ | $+0.684$ ($0.5131$) | $6 / 9$ | $0.5078$ | $[-1.101\%, +2.554\%]$ | **No** |
| **India VIX Day-0 $\Delta$** | **$-1.131$ pts** | **$-1.590$ pts** | **$0.354$ pts** | **$-3.196$ ($0.0127$)** | **$1 / 8$** | **$0.0703$** | **$[-1.780, -0.477]$** | **Yes** ($t$-test & CI $< 0$) |
| **USD/INR Day-0 $\Delta$** | $-0.105$ INR | $-0.059$ INR | $0.062$ INR | $-1.695$ ($0.1285$) | $1 / 8$ | $0.0703$ | $[-0.226, +0.003]$ | **No** |

### Key Conclusions:
1. **No Statistically Significant Abnormal Equity Return (Parametric or Non-Parametric)**: Across the 9 recent budget presentations, neither NIFTY 50 nor Bank NIFTY exhibits statistically significant abnormal returns over Day 0, $CAR[-1, +1]$, $CAR[0, +5]$, or the full 11-day window $CAR[-5, +5]$. For NIFTY 50, $CAR[-1, +1]$ averages $+0.710\%$ (95% bootstrap CI $[-0.791\%, +2.306\%]$, sign test $5/9$ positive, $p = 1.0000$) and $CAR[-5, +5]$ averages $-0.526\%$ (95% bootstrap CI $[-1.912\%, +0.827\%]$, sign test $5/9$ positive, $p = 1.0000$). Every equity confidence interval straddles zero.
2. **Day-0 Win Rate of 22.2%**: Only 2 out of 9 presentations recorded positive Day-0 abnormal returns for NIFTY 50 (February 1, 2021 at $+4.41\%$ and February 1, 2022 at $+1.29\%$; exact sign test $p = 0.1797$).
3. **Implied Volatility Crush on Budget Day**: The only consistent directional effect is the **Day-0 compression in India VIX** (mean $-1.131$ points, median $-1.590$ points, $t = -3.196, p = 0.0127$, 95% bootstrap CI $[-1.780, -0.477]$ points, excluding zero). Among the 8 non-zero Day-0 VIX observations, 7 contracted and 1 rose (`+0.24` on 2026-02-02), yielding a non-parametric sign-test $p = 0.0703$ (the minimum attainable two-sided $p$-value for $1/8$ vs $7/8$ is $18/256 = 0.0703$, reflecting the discrete power floor at $n = 8$).
4. **Muted Currency Response**: USD/INR moved by an average of $-0.105$ INR per USD on Day 0 ($t$-test $p = 0.1285$, 95% bootstrap CI $[-0.226, +0.003]$ INR).

---

## 2. Event-by-Event Results Table

*Source: `data/clean/budget_event_study.parquet` & `market_daily.parquet`*

| Event Date | Effective Trading Day 0 | Presentation Day Market Open? | Budget Type | NIFTY Day 0 AR (%) | NIFTY $CAR[-1,+1]$ (%) | NIFTY $CAR[0,+5]$ (%) | Bank NIFTY Day 0 AR (%) | Bank NIFTY $CAR[-1,+1]$ (%) | Bank NIFTY $CAR[0,+5]$ (%) | India VIX Day 0 $\Delta$ (pts) | USD/INR Day 0 $\Delta$ (₹) | Key Policy / Macro Context |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2019-07-05** | 2019-07-05 | Yes | Regular | $-1.24\%$ | $-3.35\%$ | $-3.95\%$ | $+1.29\%$ | $+0.89\%$ | $+0.90\%$ | $-0.46$ | $-0.27$ | Maiden budget of FM Nirmala Sitharaman; surcharge on high earners and FPIs. |
| **2020-02-01** | 2020-02-03 | **No** (Sat $\to$ Mon) | Regular | $-2.25\%$ | $-0.79\%$ | $-0.06\%$ | $+0.47\%$ | $+0.88\%$ | $+0.04\%$ | $-1.59$ | $-0.14$ | Saturday presentation; exchange closed, Day 0 rolled to Monday Feb 3 (2020-02-03). |
| **2021-02-01** | 2021-02-01 | Yes | Regular | $+4.41\%$ | $+5.17\%$ | $+8.99\%$ | $+0.85\%$ | $+3.14\%$ | $+0.44\%$ | $-2.02$ | $-0.03$ | First paperless post-COVID recovery budget with infrastructure capex. |
| **2022-02-01** | 2022-02-01 | Yes | Regular | $+1.29\%$ | $+3.69\%$ | $-0.82\%$ | $+0.01\%$ | $+0.32\%$ | $+1.08\%$ | $-1.97$ | $-0.48$ | Gati Shakti capex focus and taxation framework for virtual digital assets. |
| **2023-02-01** | 2023-02-01 | Yes | Regular | $-0.30\%$ | $-0.35\%$ | $+0.91\%$ | $-0.14\%$ | $+0.69\%$ | $+0.36\%$ | $-0.10$ | $+0.19$ | Rebate threshold increase under new income tax regime. |
| **2024-02-01** | 2024-02-01 | Yes | Interim | $-0.25\%$ | $+1.18\%$ | $-0.73\%$ | $+0.60\%$ | $-0.20\%$ | $-1.87\%$ | $-1.59$ | $-0.06$ | Interim Budget ahead of 2024 General Elections; fiscal deficit consolidation. |
| **2024-07-23** | 2024-07-23 | Yes | Regular | $-0.21\%$ | $-0.73\%$ | $+0.91\%$ | $-0.86\%$ | $-1.38\%$ | $-3.26\%$ | $-2.69$ | $-0.06$ | Post-election full Union Budget; revised capital gains tax structure and STT hike. |
| **2025-02-01** | 2025-02-01 | **Yes** (Special) | Regular | $-0.10\%$ | $+0.52\%$ | $+0.31\%$ | $+0.09\%$ | $-0.76\%$ | $+0.78\%$ | $0.00$ | $0.00$ | Saturday presentation; special live NSE trading session held on Saturday Feb 1 (2025-02-01). |
| **2026-02-01** | 2026-02-02 | **No** (Sun $\to$ Mon) | Regular | $-0.98\%$ | $+1.03\%$ | $+1.79\%$ | $-0.84\%$ | $-1.04\%$ | $-0.34\%$ | $+0.24$ | $-0.09$ | Sunday presentation; exchange closed, Day 0 rolled to Monday Feb 2 (2026-02-02). |
| **Average** | — | — | — | **$+0.04\%$** | **$+0.71\%$** | **$+0.82\%$** | **$+0.16\%$** | **$+0.28\%$** | **$-0.21\%$** | **$-1.13$** | **$-0.11$** | **Cross-Event Mean** |
| **Std Error** | — | — | — | **$0.63\%$** | **$0.84\%$** | **$1.16\%$** | **$0.24\%$** | **$0.45\%$** | **$0.48\%$** | **$0.35$** | **$0.06$** | **Standard Error ($s / \sqrt{N}$)** |

---

## 3. Visual Trajectory Analysis

![Union Budget Cumulative Abnormal Return Paths](figures/budget_event_study_car.png)

The chart above displays the cumulative abnormal return trajectories across the $[-5, +5]$ event window:
- **Individual event paths** (light gray lines) illustrate large dispersion across different budget years. In 2021 (post-COVID capex budget), NIFTY 50 experienced a dramatic $+8.99\%$ CAR drift over $[0, +5]$, whereas in 2019 (super-rich surcharge and FPI tax friction), NIFTY suffered a $-3.95\%$ post-budget downward drift.
- **Cross-event average CAAR** (bold blue line for NIFTY 50, bold orange line for Bank NIFTY) plots cumulative abnormal return from $\tau = -5$: NIFTY 50 CAAR$[-5, \tau]$ ends at $-0.53\%$ at $\tau = +5$ (while sub-window $CAAR[-1, +1]$ is $+0.71\%$), remaining statistically indistinguishable from zero throughout the window.

---

## 4. Methodological Limitations

When interpreting these results, several critical limitations must be explicitly considered:

### 1. Small Sample Size ($n = 9$) and Low Statistical Power
With only $n = 9$ budget events between 2019 and 2026, cross-sectional statistical power is severely constrained:
- **Parametric Power Constraint**: A two-sided Student's $t$-test with $df = 8$ requires $|t| \ge 2.306$ to reject $H_0$ at $\alpha = 0.05$. At the observed cross-sectional dispersion of NIFTY 50 $CAR[-1, +1]$ ($s = 2.53\%$), the minimum detectable mean effect at $80\%$ statistical power is roughly $\pm 2.8\%$—far larger than plausible announcement drifts.
- **Non-Parametric Granularity Floor**: Under an exact two-sided binomial sign test with $n = 9$, at least $8$ of $9$ events must share the same sign to achieve $p < 0.05$ ($2 \times 10 / 512 = 0.0391$; $7$ of $9$ yields $p = 0.1797$, and $7$ of $8$ non-zero events yields $p = 0.0703$). Consequently, failure to reject $H_0$ reflects limited sample power as much as absence of signal, and all estimates must be treated as descriptive historical evidence rather than high-power structural inference.

### 2. Overlapping Macro Confounders
No national budget takes place in a vacuum:
- **2020 Budget**: Presented just as initial reports of the COVID-19 outbreak in Wuhan emerged globally, culminating in the March 2020 global liquidity shock.
- **Global Monetary Cycles**: The 2022–2023 budgets coincided with US Federal Reserve monetary tightening cycles and foreign institutional investor (FII) capital reallocation.
- **Geopolitical Shocks**: Pre-budget and post-budget windows frequently coincide with global crude oil price swings and geopolitical tension.

### 3. Structural Heterogeneity: Interim vs. Full Budgets
The sample pools **8 Full Budgets** and **1 Interim Budget** (February 2024):
- Interim budgets are constitutional "votes on account" intended to fund government operations until elections conclude; by convention, major structural taxation overhauls are avoided.
- Full budgets carry far higher policy scope.

### 4. Presentation During Active Market Hours
Unlike US corporate earnings releases (which occur pre-market or after-hours), the Union Budget speech begins at **11:00 AM IST on the presentation day**:
- The announcement unfolds sequentially over 90 to 120 minutes during live exchange trading.
- Markets frequently experience severe intraday swings (spiking on corporate tax cuts, crashing on capital gains tax increases, whipsawing on sector capex allocations) before settling by 3:30 PM IST.
- Daily close-to-close returns compress these large intraday volatility spikes into a single net move, understating the actual execution risk faced by intraday market participants.
