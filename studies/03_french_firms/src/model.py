"""Study 03: default model for French companies, tested on later years.

Design (same logic as study 02):
  learn  : accounts closed in 2017 (outcome mid-2018 to end-2019, before COVID)
           and 2022 (outcome mid-2023 to end-2024, after the support measures ended)
  test   : accounts closed in 2023 (never seen by the model)
  recent : accounts closed in 2024 (outcome window ends in 2026)
  project: accounts closed in 2025 (outcome window runs into 2027)
Cohorts 2018-2021 are left out of training: their outcome windows fall in
2019-2023, when COVID support measures held insolvencies artificially low and
the catch-up that followed inflated them.

Champion: logistic regression on binned financial ratios (a scorecard, the
standard tool in banks). Challenger: gradient boosting on the raw values.

Usage: uv run python studies/03_french_firms/src/model.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed" / "fr"
OUT = Path(__file__).resolve().parents[1] / "results"
TRAIN, TEST, RECENT, PROJECT = [2017, 2022], 2023, 2024, 2025

RATIOS = ["taux_d_endettement", "ratio_de_liquidite", "ratio_de_vetuste", "autonomie_financiere",
          "poids_bfr_exploitation_sur_ca_jours", "couverture_des_interets", "caf_sur_ca",
          "capacite_de_remboursement", "marge_ebe", "resultat_courant_avant_impots_sur_ca",
          "rotation_des_stocks_jours", "credit_clients_jours", "credit_fournisseurs_jours"]
CONT = RATIOS + ["log_sales", "age_years", "sales_growth"]
FLAGS = ["no_sales", "net_loss", "negative_ebitda", "simplified", "confidential", "has_previous"]
CATS = ["sector", "legal_form"]
LABELS = {
    "autonomie_financiere": "Equity / total balance sheet", "taux_d_endettement": "Debt / equity",
    "ratio_de_liquidite": "Liquidity ratio", "capacite_de_remboursement": "Debt / cash flow",
    "couverture_des_interets": "Interest coverage", "marge_ebe": "EBITDA margin",
    "resultat_courant_avant_impots_sur_ca": "Pre-tax margin", "caf_sur_ca": "Cash flow / sales",
    "credit_fournisseurs_jours": "Supplier payment days", "credit_clients_jours": "Customer payment days",
    "rotation_des_stocks_jours": "Inventory days", "poids_bfr_exploitation_sur_ca_jours": "Working capital days",
    "ratio_de_vetuste": "Asset age ratio", "log_sales": "Size (log sales)", "age_years": "Company age",
    "sales_growth": "Sales growth",
}


def load() -> pd.DataFrame:
    d = pd.read_csv(PROC / "panel.csv.gz", dtype={"siren": str, "sector": str, "legal_form": str})
    d = d[~d["already_in_proceedings"].astype(bool)]
    return d


class Binner:
    """Quintile bins learned on the training sample, plus a 'missing' bin; one-hot output."""

    def fit(self, d: pd.DataFrame):
        self.edges = {c: np.unique(np.nanquantile(d[c].astype(float), [0.2, 0.4, 0.6, 0.8])) for c in CONT}
        self.cats = {c: sorted(set(d[c].fillna("unknown").unique()) | {"unknown"}) for c in CATS}
        return self

    def frame(self, d: pd.DataFrame) -> pd.DataFrame:
        out = {}
        for c in CONT:
            x = d[c].astype(float).values
            b = np.digitize(x, self.edges[c]).astype(object)
            b[np.isnan(x)] = "missing"
            out[c] = pd.Categorical(b.astype(str), categories=[str(i) for i in range(len(self.edges[c]) + 1)] + ["missing"])
        for c in CATS:
            v = d[c].fillna("unknown")
            out[c] = pd.Categorical(v.where(v.isin(self.cats[c]), "unknown"), categories=self.cats[c])
        f = pd.DataFrame(out, index=d.index)
        return f

    def transform(self, d: pd.DataFrame):
        f = self.frame(d)
        mats = [sparse.csr_matrix(pd.get_dummies(f[c], prefix=c, dtype=np.float32).values) for c in f]
        mats.append(sparse.csr_matrix(d[FLAGS].fillna(0).values.astype(np.float32)))
        return sparse.hstack(mats).tocsr()

    def names(self) -> list[str]:
        n = []
        for c in CONT:
            n += [f"{c}={i}" for i in range(len(self.edges[c]) + 1)] + [f"{c}=missing"]
        for c in CATS:
            n += [f"{c}={v}" for v in self.cats[c]]
        return n + FLAGS


SECTOR_NAMES = {"A": "Agriculture", "B": "Mining", "C": "Manufacturing", "D": "Energy", "E": "Water & waste",
                "F": "Construction", "G": "Trade", "H": "Transport", "I": "Hotels & restaurants",
                "J": "Information & communication", "K": "Finance & insurance", "L": "Real estate",
                "M": "Professional services", "N": "Administrative services", "P": "Education",
                "Q": "Health & social work", "R": "Arts & leisure", "S": "Other services"}


def shift_to(p: np.ndarray, target: float) -> float:
    """Log-odds shift so that mean(p) equals target (recalibration, as in study 02)."""
    lo, hi, lg = -5.0, 5.0, np.log(p / (1 - p))
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (1 / (1 + np.exp(-(lg + mid)))).mean() < target else (lo, mid)
    return (lo + hi) / 2


def apply_shift(p: np.ndarray, s: float) -> np.ndarray:
    return 1 / (1 + np.exp(-(np.log(p / (1 - p)) + s)))


def auc(y, p) -> float:
    r = pd.Series(p).rank().values
    n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def raw(d: pd.DataFrame, cats: dict) -> pd.DataFrame:
    X = d[CONT + FLAGS].astype(float).copy()
    for c in CATS:
        v = d[c].fillna("unknown")
        X[c] = pd.Categorical(v.where(v.isin(cats[c]), "unknown"), categories=cats[c]).codes.astype(float)
    return X


def main() -> None:
    OUT.mkdir(exist_ok=True)
    d = load()
    full = d[d["complete_window"].astype(bool)]
    train = full[full["cohort"].isin(TRAIN)]
    samples = {"train 2017+2022": train, f"test {TEST}": full[full["cohort"] == TEST],
               f"recent {RECENT}": full[full["cohort"] == RECENT]}
    print({k: (len(v), int(v["default_12m"].sum())) for k, v in samples.items()})

    binner = Binner().fit(train)
    Xtr, ytr = binner.transform(train), train["default_12m"].values
    logit = LogisticRegression(C=1.0, max_iter=2000, solver="lbfgs").fit(Xtr, ytr)
    gbm = HistGradientBoostingClassifier(learning_rate=0.05, max_iter=500, max_leaf_nodes=31, min_samples_leaf=200,
                                         l2_regularization=1.0, early_stopping=True, validation_fraction=0.15,
                                         random_state=0, categorical_features=[c in CATS for c in CONT + FLAGS + CATS])
    gbm.fit(raw(train, binner.cats), ytr)

    rows, calib = [], {}
    for label, s in samples.items():
        y = s["default_12m"].values
        preds = {"Logit scorecard": logit.predict_proba(binner.transform(s))[:, 1],
                 "Gradient boosting": gbm.predict_proba(raw(s, binner.cats))[:, 1]}
        for name, p in preds.items():
            a = auc(y, p)
            rows.append({"model": name, "sample": label, "accounts": len(y), "defaults": int(y.sum()),
                         "observed_rate": y.mean(), "mean_predicted": p.mean(), "pred_to_obs": p.mean() / y.mean(),
                         "auc": a, "gini": 2 * a - 1})
            if not label.startswith("train"):
                dd = pd.DataFrame({"y": y, "p": p})
                dd["decile"] = pd.qcut(dd["p"].rank(method="first"), 10, labels=False) + 1
                calib[(name, label)] = dd.groupby("decile").agg(observed=("y", "mean"), predicted=("p", "mean"))
                # share of defaults caught in the riskiest 10% / 20%
                dd = dd.sort_values("p", ascending=False)
                rows[-1]["defaults_in_top10pct"] = dd["y"].head(len(dd) // 10).sum() / y.sum()
                rows[-1]["defaults_in_top20pct"] = dd["y"].head(len(dd) // 5).sum() / y.sum()
    perf = pd.DataFrame(rows)
    perf.to_csv(OUT / "model_performance.csv", index=False, float_format="%.4f")
    pd.concat(calib, names=["model", "sample"]).to_csv(OUT / "calibration_deciles.csv", float_format="%.5f")

    # Default rate by cohort (context chart data)
    coh = full[full["cohort"].between(2017, 2024)].groupby("cohort").agg(
        accounts=("default_12m", "size"), defaults=("default_12m", "sum"), rate=("default_12m", "mean"))
    coh.to_csv(OUT / "default_rate_by_cohort.csv", float_format="%.5f")

    # Scorecard: observed default rate by bin of the main ratios (train), easier to read than coefficients
    f = binner.frame(train)
    prof = []
    for c in CONT:
        g = pd.DataFrame({"bin": f[c], "y": ytr, "x": train[c].values}).groupby("bin", observed=True).agg(
            accounts=("y", "size"), default_rate=("y", "mean"), median_value=("x", "median"))
        g.insert(0, "variable", c)
        prof.append(g.reset_index())
    pd.concat(prof).to_csv(OUT / "default_rate_by_bin.csv", index=False, float_format="%.5f")
    pd.Series(logit.coef_[0], index=binner.names()).to_csv(OUT / "logit_coefficients.csv", header=["coef"], float_format="%.4f")

    # Champion = gradient boosting (better ranking out of time, see model_performance.csv).
    # Recalibration check: shift fitted on 2023, evaluated on 2024.
    te, rec = samples[f"test {TEST}"], samples[f"recent {RECENT}"].copy()
    p23 = gbm.predict_proba(raw(te, binner.cats))[:, 1]
    p24 = gbm.predict_proba(raw(rec, binner.cats))[:, 1]
    s23 = shift_to(p23, te["default_12m"].mean())
    s24 = shift_to(p24, rec["default_12m"].mean())
    recal = pd.Series({"shift_fitted_on_2023": s23, "2024_pred_to_obs_before": p24.mean() / rec["default_12m"].mean(),
                       "2024_pred_to_obs_after_2023_shift": apply_shift(p24, s23).mean() / rec["default_12m"].mean(),
                       "shift_fitted_on_2024_used_for_projection": s24})
    recal.to_csv(OUT / "recalibration.csv", header=["value"], float_format="%.4f")

    # Which variables drive the champion (AUC lost when a variable is shuffled), test sample
    sub = te.sample(min(len(te), 200_000), random_state=0)
    imp = permutation_importance(gbm, raw(sub, binner.cats), sub["default_12m"].values, scoring="roc_auc",
                                 n_repeats=3, random_state=0)
    cols = CONT + FLAGS + CATS
    pd.Series(imp.importances_mean, index=cols).sort_values(ascending=False).rename("auc_drop").to_csv(
        OUT / "gbm_permutation_importance.csv", float_format="%.4f")

    # Projection: accounts closed in 2025 (window runs into 2027), recalibrated on 2024
    proj = d[d["cohort"] == PROJECT].copy()
    proj["pd"] = apply_shift(gbm.predict_proba(raw(proj, binner.cats))[:, 1], s24)
    rec["pd"] = apply_shift(p24, s24)
    seg = []
    for name, sdf in [("2024 accounts (observed)", rec), ("2025 accounts (projection)", proj)]:
        sdf = sdf.copy()
        sdf["age_band"] = pd.cut(sdf["age_years"], [-1, 2, 5, 10, 20, 200], labels=["<2", "2-5", "5-10", "10-20", "20+"])
        for g in ["sector", "legal_form", "age_band"]:
            agg = {"accounts": ("pd", "size"), "mean_pd": ("pd", "mean")}
            if name.startswith("2024"):
                agg["observed"] = ("default_12m", "mean")
            t = sdf.groupby(g, observed=True).agg(**agg)
            t.insert(0, "group", g); t.insert(0, "sample", name)
            seg.append(t.reset_index().rename(columns={g: "value"}))
    seg = pd.concat(seg)
    seg.to_csv(OUT / "pd_by_segment.csv", index=False, float_format="%.5f")
    top = proj.sort_values("pd", ascending=False)
    pd.Series({"projection_accounts": len(proj), "projection_mean_pd": proj["pd"].mean(),
               "projection_expected_defaults": proj["pd"].sum(),
               "riskiest_10pct_share_of_expected_defaults": top["pd"].head(len(top) // 10).sum() / top["pd"].sum(),
               "share_pd_above_5pct": (proj["pd"] > 0.05).mean()}).to_csv(
        OUT / "projection_summary.csv", header=["value"], float_format="%.4f")

    # Charts (plain-language, for the README)
    blue, text2 = "#257de0", "#666666"
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    x = coh.index.astype(int).astype(str)
    colors = ["#a9c7ee" if c in (2018, 2019, 2020, 2021) else blue for c in coh.index]
    bars = ax.bar(x, coh["rate"] * 100, color=colors, width=0.6)
    for b_, v in zip(bars, coh["rate"] * 100):
        ax.text(b_.get_x() + b_.get_width() / 2, v + 0.02, f"{v:.2f}%", ha="center", fontsize=8.5)
    ax.set_ylabel("Insolvency within 6-18 months (%)", color=text2)
    ax.set_xlabel("Year the accounts were closed", color=text2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("French companies: share entering insolvency proceedings after their accounts\n(light bars: outcome windows affected by COVID support measures)", fontsize=9.5, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "default_rate_by_cohort.png", dpi=200); plt.close(fig)

    sec = seg[(seg["sample"].str.startswith("2025")) & (seg["group"] == "sector") & (seg["accounts"] >= 2000)].copy()
    sec["name"] = sec["value"].map(SECTOR_NAMES)
    sec = sec.dropna(subset=["name"]).sort_values("mean_pd")
    fig, ax = plt.subplots(figsize=(6.6, 4.6))
    ax.barh(sec["name"], sec["mean_pd"] * 100, color=blue, height=0.6)
    for i, v in enumerate(sec["mean_pd"] * 100):
        ax.text(v + 0.01, i, f"{v:.2f}%", va="center", fontsize=8.5)
    ax.set_xlabel("Projected probability of insolvency proceedings within 6-18 months (%)", color=text2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Accounts closed in 2025: projected insolvency risk by sector", fontsize=9.5, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "projected_pd_by_sector.png", dpi=200); plt.close(fig)

    print(recal.round(4)); print(pd.read_csv(OUT / "gbm_permutation_importance.csv").head(10))
    print(pd.read_csv(OUT / "projection_summary.csv"))
    print(sec[["name", "accounts", "mean_pd"]].round(4).to_string(index=False))
    print(perf.round(4).to_string(index=False))
    print(coh.round(4))


if __name__ == "__main__":
    main()
