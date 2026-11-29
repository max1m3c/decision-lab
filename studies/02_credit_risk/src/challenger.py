"""Study 02 — gradient boosting challenger vs the logit benchmark (Model B features).

Two challengers (scikit-learn HistGradientBoostingClassifier):
  - GBM_free: unconstrained
  - GBM_mono: monotonic constraints matching economic intuition (risk rises with
    LTV, DTI, rate spread and mark-to-market LTV; falls with FICO and house-price
    growth). Constraints make the model easier to explain and to validate.
Then a "winners and losers" analysis in the spirit of Fuster et al. (2022):
who gets a lower / higher predicted PD when switching from logit to GBM?

Usage: uv run python studies/02_credit_risk/src/challenger.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance

sys.path.insert(0, str(Path(__file__).parent))
import model as m  # noqa: E402

NUM = ["fico", "ltv", "dti", "sato", "hpa_24m", "mtm_ltv"]
CAT = ["occ", "purpose", "ftb", "prop"]
BIN = ["retail", "short_term", "multi_unit", "multi_borrower"]
MONO = {"fico": -1, "ltv": 1, "dti": 1, "sato": 1, "hpa_24m": -1, "mtm_ltv": 1}


def design(df: pd.DataFrame, cats: dict[str, list[str]]) -> pd.DataFrame:
    X = df[NUM + BIN].astype(float).copy()
    for c in CAT:  # ordinal codes with a fixed category list (same coding in every sample)
        X[c] = pd.Categorical(df[c], categories=cats[c]).codes.astype(float)
        X.loc[X[c] < 0, c] = np.nan
    return X


def gbm(monotone: bool, cols: list[str]) -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(
        learning_rate=0.05, max_iter=600, max_leaf_nodes=15, min_samples_leaf=100,
        l2_regularization=1.0, early_stopping=True, validation_fraction=0.2,
        n_iter_no_change=30, random_state=42,
        categorical_features=[c in CAT for c in cols],
        monotonic_cst=[MONO.get(c, 0) for c in cols] if monotone else None,
    )


def main() -> None:
    m.OUT.mkdir(exist_ok=True)
    hpi = m.load_hpi()
    data = {y: m.sample(y, hpi) for y in m.TRAIN + [m.OOT, m.RECENT]}
    train = pd.concat([data[y] for y in m.TRAIN], ignore_index=True)
    cats = {c: sorted(train[c].dropna().unique().tolist()) for c in CAT}
    Xtr, ytr = design(train, cats), train["default_24m"].astype(int).values

    logit = smf.logit(m.FORMULAS["B_macro"], data=train).fit(disp=0, maxiter=200)
    models = {"GBM_free": gbm(False, list(Xtr.columns)), "GBM_mono": gbm(True, list(Xtr.columns))}
    for g in models.values():
        g.fit(Xtr, ytr)

    preds, rows = {}, []
    samples = {"train 2007+2012": train, f"OOT {m.OOT}": data[m.OOT], f"recent {m.RECENT}": data[m.RECENT]}
    for label, d in samples.items():
        y = d["default_24m"].astype(int).values
        p = {"Logit_B": logit.predict(d).values}
        X = design(d, cats)
        for name, g in models.items():
            p[name] = g.predict_proba(X)[:, 1]
        for name, pr in p.items():
            rows.append(m.metrics(name, label, y, pr))
        preds[label] = (d, y, p)
    perf = pd.DataFrame(rows)
    perf.to_csv(m.OUT / "challenger_performance.csv", index=False, float_format="%.4f")

    # Which variables matter? (permutation importance on the out-of-time sample, AUC drop)
    d, y, _ = preds[f"OOT {m.OOT}"]
    imp = permutation_importance(models["GBM_mono"], design(d, cats), y, scoring="roc_auc",
                                 n_repeats=5, random_state=0)
    pd.Series(imp.importances_mean, index=Xtr.columns).sort_values(ascending=False).rename(
        "auc_drop").to_csv(m.OUT / "gbm_permutation_importance.csv", float_format="%.4f")

    # Winners and losers: logit B -> monotone GBM, out-of-time 2017
    d, y, p = preds[f"OOT {m.OOT}"]
    w = d[["fico_b", "ftb", "purpose", "state", "ltv_b", "dti_b"]].copy()
    # The GBM is shifted down overall out of time, so "winners" are measured
    # relative to the average shift: a winner gets a larger PD cut than the median loan.
    raw = np.log(p["GBM_mono"]) - np.log(p["Logit_B"])
    w["delta_log_pd"] = raw - np.median(raw)
    w["winner"] = w["delta_log_pd"] < 0
    w["default"] = y
    groups = []
    for g in ["fico_b", "ltv_b", "dti_b", "ftb", "purpose"]:
        t = w.groupby(g).agg(loans=("winner", "size"), share_winners=("winner", "mean"),
                             median_delta_log_pd=("delta_log_pd", "median"), default_rate=("default", "mean"))
        t.index = [f"{g}={i}" for i in t.index]
        groups.append(t)
    pd.concat(groups).to_csv(m.OUT / "winners_losers_2017.csv", float_format="%.4f")

    # Chart: calibration of the three models out of time
    fig, ax = plt.subplots(figsize=(6, 4))
    obs = None
    for name, style in [("Logit_B", "s--"), ("GBM_free", "^:"), ("GBM_mono", "d-.")]:
        c = m.calibration(y, p[name])
        obs = c["observed"] if obs is None else obs
        ax.plot(c.index, c["predicted"] * 100, style, label=f"Predicted — {name}")
    ax.plot(obs.index, obs * 100, "o-", color="black", label="Observed (Logit_B risk deciles)")
    ax.set_xlabel("Risk decile (1 = safest)"); ax.set_ylabel("24-month default rate (%)")
    ax.set_xticks(range(1, 11)); ax.legend(frameon=False, fontsize=8)
    ax.set_title(f"Logit vs gradient boosting, out-of-time {m.OOT}", fontsize=10)
    fig.tight_layout(); fig.savefig(m.OUT / "challenger_calibration_2017.png", dpi=200)

    print(perf.round(4).to_string(index=False))
    print(pd.read_csv(m.OUT / "gbm_permutation_importance.csv").round(4).to_string(index=False))
    print(pd.read_csv(m.OUT / "winners_losers_2017.csv", index_col=0).round(3).to_string())


if __name__ == "__main__":
    main()
