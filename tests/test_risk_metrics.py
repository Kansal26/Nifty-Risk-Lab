"""Unit tests for Phase 2 Risk Metrics module.

Verifies:
1. Running maximum drawdown and discrete episode identification using hand-calculated examples.
2. Rolling realized volatility with sqrt(252) annualisation against hand-calculated values.
3. Parametric Normal VaR against hand-calculated formulas.
4. Historical Simulation VaR quantile calculation.
5. Strict zero look-ahead bias (VaR at t is completely invariant to return at t).
6. VaR backtest exception counting and breach ratios.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.risk import (
    ANNUALISATION_FACTOR,
    Z_95,
    Z_99,
    backtest_var,
    christoffersen_independence_test,
    compute_drawdown_series,
    compute_ewma_var,
    compute_ewma_volatility,
    compute_rolling_cvar,
    compute_rolling_realized_volatility,
    compute_rolling_var,
    compute_student_t_var,
    identify_top_drawdowns,
    student_t_cdf,
    student_t_ppf,
)


def test_drawdown_hand_calculated() -> None:
    """Verify drawdown calculation on a hand-calculated 5-day series:

    Prices: [100.0, 120.0, 90.0, 108.0, 130.0]
    Peak:   [100.0, 120.0, 120.0, 120.0, 130.0]
    DD:     [0.0,   0.0,   -0.25, -0.10, 0.0]
    """
    prices = pd.Series([100.0, 120.0, 90.0, 108.0, 130.0])
    peak, dd = compute_drawdown_series(prices)

    expected_peaks = [100.0, 120.0, 120.0, 120.0, 130.0]
    expected_dds = [0.0, 0.0, -0.25, -0.10, 0.0]

    np.testing.assert_allclose(peak.to_numpy(), expected_peaks, atol=1e-10)
    np.testing.assert_allclose(dd.to_numpy(), expected_dds, atol=1e-10)


def test_identify_top_drawdowns_hand_calculated() -> None:
    """Verify discrete drawdown episode identification from peak to recovery:

    Cycle: Peak at Day 1 (120), Trough at Day 2 (90), Recovery at Day 4 (130).
    Depth = (90 - 120) / 120 = -0.25 (-25%).
    """
    dates = pd.date_range("2024-01-01", periods=5, freq="D")
    prices = pd.Series([100.0, 120.0, 90.0, 108.0, 130.0])

    episodes = identify_top_drawdowns(dates.to_series(), prices, top_n=1)
    assert len(episodes) == 1

    ep = episodes[0]
    assert ep["peak_date"] == "2024-01-02"
    assert ep["trough_date"] == "2024-01-03"
    assert ep["recovery_date"] == "2024-01-05"
    assert math.isclose(ep["drawdown_pct"], -0.25, abs_tol=1e-10)
    assert ep["peak_price"] == 120.0
    assert ep["trough_price"] == 90.0
    assert ep["days_to_trough"] == 1
    assert ep["total_days"] == 3


def test_rolling_volatility_hand_calculated() -> None:
    """Verify rolling volatility on hand-calculated 3-period window:

    Returns: [0.01, -0.02, 0.04]
    Mean: 0.01
    Deviations: [0.0, -0.03, 0.03]
    Sum squared dev: 0.0018
    Sample variance (N-1=2): 0.0009
    Sample std: 0.03
    Annualised vol: 0.03 * sqrt(252)
    """
    returns = pd.Series([0.01, -0.02, 0.04])
    vol = compute_rolling_realized_volatility(returns, window=3)

    assert pd.isna(vol.iloc[0])
    assert pd.isna(vol.iloc[1])

    expected_ann_vol = 0.03 * ANNUALISATION_FACTOR
    assert math.isclose(vol.iloc[2], expected_ann_vol, abs_tol=1e-10)


def test_parametric_var_hand_calculated() -> None:
    """Verify parametric normal VaR formula:

    mu = 0.01, sigma = 0.03
    VaR_95 = mu + Z_95 * sigma = 0.01 - 1.6448536... * 0.03
    VaR_99 = mu + Z_99 * sigma = 0.01 - 2.3263478... * 0.03
    """
    returns = pd.Series([0.01, -0.02, 0.04, 0.00])
    # window = 3
    # Rolling window shifted by 1 means at index 3, it sees returns from index [0, 1, 2]
    _, _, vn95, vn99 = compute_rolling_var(returns, window=3)

    expected_95 = 0.01 + Z_95 * 0.03
    expected_99 = 0.01 + Z_99 * 0.03

    assert math.isclose(vn95.iloc[3], expected_95, abs_tol=1e-10)
    assert math.isclose(vn99.iloc[3], expected_99, abs_tol=1e-10)


def test_var_zero_lookahead_bias() -> None:
    """Verify that VaR at date t is strictly invariant to the realized return at date t."""
    # Base series
    np.random.seed(42)
    r_base = pd.Series(np.random.normal(0.001, 0.01, 300))
    vh95_base, _, vn95_base, _ = compute_rolling_var(r_base, window=250)

    # Modify return on day 260
    r_modified = r_base.copy()
    r_modified.iloc[260] = -0.20  # catastrophic crash on day 260

    vh95_mod, _, vn95_mod, _ = compute_rolling_var(r_modified, window=250)

    # VaR on day 260 MUST BE IDENTICAL because day 260 forecast only uses data up to day 259
    assert math.isclose(vh95_base.iloc[260], vh95_mod.iloc[260], abs_tol=1e-12)
    assert math.isclose(vn95_base.iloc[260], vn95_mod.iloc[260], abs_tol=1e-12)

    # VaR on day 261 SHOULD change because day 260's crash now enters the rolling lookback
    assert not math.isclose(vh95_base.iloc[261], vh95_mod.iloc[261], abs_tol=1e-5)
    assert not math.isclose(vn95_base.iloc[261], vn95_mod.iloc[261], abs_tol=1e-5)


def test_backtest_var_hand_calculated() -> None:
    """Verify backtesting exception count on hand-calculated numbers:

    Actual:    [-0.04, -0.01, -0.06,  0.02]
    Threshold: [-0.03, -0.03, -0.03, -0.03]
    Breaches: Day 0 (-0.04 < -0.03) and Day 2 (-0.06 < -0.03) -> 2 breaches
    Total days = 4 -> Exception rate = 50%
    """
    actual = pd.Series([-0.04, -0.01, -0.06, 0.02])
    threshold = pd.Series([-0.03, -0.03, -0.03, -0.03])

    res = backtest_var(actual, threshold, confidence_level=0.95)

    assert res["n_eval"] == 4
    assert res["exceptions"] == 2
    assert math.isclose(res["exception_rate"], 50.0, abs_tol=1e-2)
    assert math.isclose(res["expected_exceptions"], 4 * 0.05, abs_tol=1e-2)


def test_risk_metrics_dataset_if_present() -> None:
    """Validate data integrity and column existence of generated risk_metrics.parquet."""
    parquet_path = Path("data/clean/risk_metrics.parquet")
    if not parquet_path.exists():
        pytest.skip("risk_metrics.parquet not yet generated on disk.")

    df = pd.read_parquet(parquet_path)
    assert not df.empty
    expected_cols = [
        "nifty50_vol_20d",
        "nifty50_vol_60d",
        "nifty50_drawdown",
        "nifty50_var_hist_95",
        "nifty50_var_hist_99",
        "nifty50_var_norm_95",
        "nifty50_var_norm_99",
        "bank_nifty_vol_20d",
        "bank_nifty_vol_60d",
        "bank_nifty_drawdown",
        "bank_nifty_var_hist_95",
        "bank_nifty_var_hist_99",
        "bank_nifty_var_norm_95",
        "bank_nifty_var_norm_99",
    ]
    for col in expected_cols:
        assert col in df.columns

    # Drawdown is strictly <= 0
    assert (df["nifty50_drawdown"] <= 1e-10).all()
    assert (df["bank_nifty_drawdown"] <= 1e-10).all()

    # Volatility is strictly positive (where not NaN)
    assert (df["nifty50_vol_20d"].dropna() > 0).all()
    assert (df["bank_nifty_vol_20d"].dropna() > 0).all()


def test_cvar_hand_calculated_and_zero_lookahead() -> None:
    """Verify Historical and Normal CVaR formulas and strict zero look-ahead bias."""
    # 5 lagged returns at index 5: [-0.10, -0.05, 0.00, 0.02, 0.03]
    returns = pd.Series([-0.10, -0.05, 0.00, 0.02, 0.03, 0.01])
    vh95, vh99, vn95, vn99 = compute_rolling_var(returns, window=5)
    ch95, ch99, cn95, cn99 = compute_rolling_cvar(returns, window=5)

    # CVaR must be strictly <= VaR (more negative tail expectation)
    assert ch95.iloc[5] <= vh95.iloc[5] + 1e-12
    assert ch99.iloc[5] <= vh99.iloc[5] + 1e-12
    assert cn95.iloc[5] < vn95.iloc[5]
    assert cn99.iloc[5] < vn99.iloc[5]

    # Exact Normal CVaR check: mu - sigma * phi(z_alpha) / alpha
    w = np.array([-0.10, -0.05, 0.00, 0.02, 0.03])
    mu = float(np.mean(w))
    sig = float(np.std(w, ddof=1))
    phi_95 = math.exp(-0.5 * Z_95 * Z_95) / math.sqrt(2.0 * math.pi)
    phi_99 = math.exp(-0.5 * Z_99 * Z_99) / math.sqrt(2.0 * math.pi)
    assert math.isclose(cn95.iloc[5], mu - sig * (phi_95 / 0.05), abs_tol=1e-10)
    assert math.isclose(cn99.iloc[5], mu - sig * (phi_99 / 0.01), abs_tol=1e-10)

    # Zero look-ahead invariance at index 5 when return at index 5 changes
    returns_crash = returns.copy()
    returns_crash.iloc[5] = -0.35
    ch95_mod, ch99_mod, cn95_mod, cn99_mod = compute_rolling_cvar(returns_crash, window=5)
    assert math.isclose(ch95.iloc[5], ch95_mod.iloc[5], abs_tol=1e-12)
    assert math.isclose(cn99.iloc[5], cn99_mod.iloc[5], abs_tol=1e-12)


def test_ewma_volatility_and_var_zero_lookahead() -> None:
    """Verify RiskMetrics EWMA (lambda=0.94) recursion and zero look-ahead VaR."""
    returns = pd.Series([np.nan, 0.02, -0.01, 0.03, -0.04])
    lam = 0.94
    ewma_daily = compute_ewma_volatility(returns, lam=lam, annualisation_factor=1.0)

    # Index 1 seeded at |r_1| = 0.02
    assert math.isclose(ewma_daily.iloc[1], 0.02, abs_tol=1e-12)
    # Index 2: sqrt(0.94 * 0.02^2 + 0.06 * (-0.01)^2)
    exp_sig2 = math.sqrt(0.94 * 0.0004 + 0.06 * 0.0001)
    assert math.isclose(ewma_daily.iloc[2], exp_sig2, abs_tol=1e-12)

    ve95, ve99, ce95, ce99 = compute_ewma_var(returns, lam=lam, min_periods=2)
    assert pd.isna(ve95.iloc[2])  # only 1 lagged valid return prior to index 2
    # At index 3, lagged valid returns are indices 1 and 2 -> uses ewma_daily[2]
    assert math.isclose(ve95.iloc[3], Z_95 * exp_sig2, abs_tol=1e-12)
    assert math.isclose(ve99.iloc[3], Z_99 * exp_sig2, abs_tol=1e-12)
    assert ce99.iloc[3] < ve99.iloc[3]

    # Zero look-ahead invariance at index 3
    ret_shock = returns.copy()
    ret_shock.iloc[3] = -0.50
    ve95_mod, ve99_mod, _, _ = compute_ewma_var(ret_shock, lam=lam, min_periods=2)
    assert math.isclose(ve95.iloc[3], ve95_mod.iloc[3], abs_tol=1e-12)
    assert math.isclose(ve99.iloc[3], ve99_mod.iloc[3], abs_tol=1e-12)
    assert not math.isclose(ve99.iloc[4], ve99_mod.iloc[4], abs_tol=1e-6)


def test_student_t_quantiles_and_var_zero_lookahead() -> None:
    """Verify Student-t CDF/PPF accuracy and zero look-ahead of rolling Student-t VaR."""
    # Analytical quantiles: t_{df=4, 0.025} = -2.7764451052, t_{df=8, 0.025} = -2.3060041352
    q_df4 = student_t_ppf(0.025, 4.0)
    q_df8 = student_t_ppf(0.025, 8.0)
    assert math.isclose(q_df4, -2.7764451052, abs_tol=1e-7)
    assert math.isclose(q_df8, -2.3060041352, abs_tol=1e-7)
    assert math.isclose(student_t_cdf(q_df4, 4.0), 0.025, abs_tol=1e-10)

    rng = np.random.default_rng(123)
    # Heavy-tailed returns
    heavy = pd.Series(rng.standard_t(df=4.0, size=90) * 0.01)
    vt95, vt99, ct95, ct99, t_df = compute_student_t_var(heavy, window=60)

    assert pd.isna(vt99.iloc[59])
    assert pd.notna(vt99.iloc[60])
    assert ct99.iloc[75] < vt99.iloc[75] < vt95.iloc[75] < 0.0
    assert 2.2 <= t_df.iloc[75] <= 80.0

    # Zero look-ahead invariance at index 75
    heavy_mod = heavy.copy()
    heavy_mod.iloc[75] = -0.25
    _, vt99_mod, _, ct99_mod, _ = compute_student_t_var(heavy_mod, window=60)
    assert math.isclose(vt99.iloc[75], vt99_mod.iloc[75], abs_tol=1e-12)
    assert math.isclose(ct99.iloc[75], ct99_mod.iloc[75], abs_tol=1e-12)
    assert not math.isclose(vt99.iloc[76], vt99_mod.iloc[76], abs_tol=1e-6)


def test_christoffersen_independence_and_conditional_coverage() -> None:
    """Verify Christoffersen LR_ind detects clustered breaches vs dispersed breaches."""
    # Sequence A: 10 consecutive clustered breaches in 200 days
    clustered = np.zeros(200, dtype=int)
    clustered[50:60] = 1
    res_clust = christoffersen_independence_test(clustered)
    assert res_clust["n11"] == 9
    assert res_clust["n01"] == 1
    assert res_clust["n10"] == 1
    assert res_clust["lr_ind"] > 30.0
    assert res_clust["p_value_ind"] < 1e-4

    # Sequence B: 10 evenly spaced unclustered breaches in 200 days
    spaced = np.zeros(200, dtype=int)
    spaced[10::20] = 1
    res_spaced = christoffersen_independence_test(spaced)
    assert res_spaced["n11"] == 0
    assert res_spaced["lr_ind"] < 2.0
    assert res_spaced["p_value_ind"] > 0.15

    # Verify backtest_var satisfies LR_cc == LR_pof + LR_ind
    actual = pd.Series(np.where(clustered == 1, -0.05, 0.001))
    thresh = pd.Series(np.full(200, -0.02))
    bt = backtest_var(actual, thresh, confidence_level=0.95)
    assert math.isclose(bt["lr_cc"], bt["kupiec_lr"] + bt["lr_ind"], abs_tol=1e-2)
    assert bt["p_value_cc"] < 0.01

