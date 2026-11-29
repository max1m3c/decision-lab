"""Event study on industry portfolios (Fama-French 5-factor normal-return model).

Standard design (MacKinlay 1997; Campbell, Lo & MacKinlay 1997):
  1. Estimate normal returns on an estimation window before the event.
  2. Abnormal return AR_t = R_t - RF_t - predicted excess return.
  3. Cumulate over the event window -> CAR, with t-stat from the
     estimation-window residual volatility.
  4. Placebo: repeat on pseudo-event dates to get an empirical null
     distribution (guards against "something else happened that week").
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm

FACTORS = ["Mkt-RF", "SMB", "HML", "RMW", "CMA"]


def _position(index: pd.DatetimeIndex, date) -> int:
    """Index of the first trading day on or after `date`."""
    return int(index.searchsorted(pd.Timestamp(date)))


def car_one(
    ret: pd.Series,
    fac: pd.DataFrame,
    event_date,
    est: tuple[int, int] = (-250, -30),
    win: tuple[int, int] = (0, 20),
    est_date=None,
) -> dict:
    """CAR of one portfolio around one event date.

    est_date: anchor of the estimation window (default = event_date). Use a
    common pre-period anchor when events are close together, so that one
    event's reaction does not contaminate another event's normal-return model.
    """
    df = pd.concat([ret.rename("r"), fac], axis=1, join="inner").dropna()
    t0 = _position(df.index, event_date)
    te = t0 if est_date is None else _position(df.index, est_date)
    e = df.iloc[te + est[0] : te + est[1]]
    w = df.iloc[t0 + win[0] : t0 + win[1] + 1]
    if len(e) < 100 or len(w) < (win[1] - win[0] + 1):
        return {"car": np.nan, "t": np.nan, "beta_mkt": np.nan}
    X = sm.add_constant(e[FACTORS])
    fit = sm.OLS(e["r"] - e["RF"], X).fit()
    # Normal return excludes alpha (common choice; alpha kept for robustness elsewhere)
    pred = w[FACTORS] @ fit.params[FACTORS]
    ar = (w["r"] - w["RF"]) - pred
    sigma = np.sqrt(fit.mse_resid)
    car = ar.sum()
    return {
        "car": car,
        "t": car / (sigma * np.sqrt(len(ar))),
        "beta_mkt": fit.params["Mkt-RF"],
    }


def car_table(rets: pd.DataFrame, fac: pd.DataFrame, event_date, **kw) -> pd.DataFrame:
    out = {c: car_one(rets[c], fac, event_date, **kw) for c in rets.columns}
    return pd.DataFrame(out).T.sort_values("car", ascending=False)


def placebo(
    rets: pd.DataFrame,
    fac: pd.DataFrame,
    start,
    end,
    n: int = 200,
    seed: int = 42,
    **kw,
) -> pd.DataFrame:
    """CARs on n random pseudo-event dates in [start, end] (industry x draw)."""
    rng = np.random.default_rng(seed)
    days = fac.loc[start:end].index
    draws = rng.choice(days, size=min(n, len(days)), replace=False)
    res = {pd.Timestamp(d): car_table(rets, fac, d, **kw)["car"] for d in draws}
    return pd.DataFrame(res)  # rows = industries, cols = pseudo dates


def placebo_pvalues(actual: pd.Series, null: pd.DataFrame) -> pd.Series:
    """Two-sided empirical p-value of each industry's CAR vs its own placebo CARs."""
    null = null.loc[actual.index]
    exceed = null.abs().ge(actual.abs(), axis=0).sum(axis=1)
    return (exceed + 1) / (null.notna().sum(axis=1) + 1)


def cross_section(car: pd.Series, exposure: pd.Series) -> sm.regression.linear_model.RegressionResultsWrapper:
    """Step 2: CAR_i = a + b * AIExposure_i + e_i, HC3 robust SE."""
    d = pd.concat([car.rename("car"), exposure.rename("exposure")], axis=1).dropna()
    return sm.OLS(d["car"], sm.add_constant(d["exposure"])).fit(cov_type="HC3")
