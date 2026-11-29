"""Study 02 — baseline logit PD models, trained on 2007 + 2012, validated out of time.

Model A ("origination scorecard"): only what the lender knows at origination.
Model B ("macro-conditional"): A + realized state house-price change over the
24-month window (FHFA purchase-only state HPI) and a mark-to-market LTV proxy.
B is NOT a pure origination model (it uses the realized price path); it is the
model used for stress testing, where the price path is set by a scenario.

Usage: uv run python studies/02_credit_risk/src/model.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed"
HPI_FILE = ROOT / "data" / "raw" / "fhfa" / "hpi_master.csv"
OUT = Path(__file__).resolve().parents[1] / "results"
TRAIN, OOT, RECENT = [2007, 2012], 2017, 2024
HORIZON = 24


# ---------- data ----------
def load_hpi() -> pd.Series:
    """State purchase-only HPI (NSA), quarterly, indexed by (state, Period[Q])."""
    d = pd.read_csv(HPI_FILE, low_memory=False)
    d = d[(d.level == "State") & (d.hpi_type == "traditional")
          & (d.hpi_flavor == "purchase-only") & (d.frequency == "quarterly")]
    q = pd.PeriodIndex.from_fields(year=d.yr.astype(int), quarter=d.period.astype(int), freq="Q")
    return pd.Series(d.index_nsa.values, index=pd.MultiIndex.from_arrays([d.place_id.values, q]))


def add_features(df: pd.DataFrame, hpi: pd.Series) -> pd.DataFrame:
    df = df.copy()
    fp = pd.to_datetime(df["first_pay_date"])
    # House-price change over the window: origination quarter (~1 month before first
    # payment) to the quarter in which the loan reaches age 24.
    q0 = (fp - pd.DateOffset(months=1)).dt.to_period("Q")
    q1 = (fp + pd.DateOffset(months=HORIZON - 1)).dt.to_period("Q")
    i0 = hpi.reindex(pd.MultiIndex.from_arrays([df["state"], q0])).values
    i1 = hpi.reindex(pd.MultiIndex.from_arrays([df["state"], q1])).values
    df["hpa_24m"] = (i1 / i0 - 1) * 100  # in %
    df["mtm_ltv"] = df["ltv"] / (1 + df["hpa_24m"] / 100)

    # Spread at origination (SATO): rate minus median rate of loans originated the same quarter
    oq = q0.astype(str)
    df["sato"] = df["orig_rate"] - df.groupby([df["vintage"], oq])["orig_rate"].transform("median")

    def cut(s, b, l):  # bins as strings; missing values -> "missing" (works on pandas 2 and 3)
        c = pd.cut(s, b, labels=l, right=True).astype(object)
        return c.where(c.notna(), "missing").astype(str)
    df["fico_b"] = cut(df["fico"], [0, 619, 659, 699, 739, 779, 900], ["<620", "620-659", "660-699", "700-739", "740-779", "780+"])
    df["ltv_b"] = cut(df["ltv"], [0, 60, 80, 90, 95, 200], ["<=60", "60-80", "80-90", "90-95", ">95"])
    df["dti_b"] = cut(df["dti"], [-1, 30, 36, 43, 50, 100], ["<=30", "30-36", "36-43", "43-50", ">50"])
    df["mtm_b"] = cut(df["mtm_ltv"], [0, 80, 100, 1000], ["<=80", "80-100", ">100"])
    df["occ"] = df["occupancy"].fillna("P")
    df["purpose"] = df["loan_purpose"].fillna("P")
    df["ftb"] = df["first_time_buyer"].fillna("N")
    df["multi_borrower"] = (df["n_borrowers"].fillna(1) > 1).astype(int)
    df["prop"] = df["property_type"].where(df["property_type"].isin(["SF", "PU", "CO"]), "other")
    df["retail"] = (df["channel"] == "R").astype(int)
    df["short_term"] = (df["orig_term"] <= 240).astype(int)
    df["multi_unit"] = (df["n_units"].fillna(1) > 1).astype(int)
    return df


def sample(year: int, hpi: pd.Series) -> pd.DataFrame:
    df = pd.read_csv(PROC / f"loans_{year}.csv.gz", low_memory=False)
    df = df[df["complete_window"] & ~df["harp"]]
    df = add_features(df, hpi)
    keep = df["fico"].notna() & df["ltv"].notna() & df["hpa_24m"].notna() & df["orig_rate"].notna()
    return df[keep]


BASE = ("C(fico_b, Treatment('740-779')) + C(ltv_b, Treatment('60-80')) + C(dti_b, Treatment('<=30'))"
        " + sato + C(occ, Treatment('P')) + C(purpose, Treatment('P')) + C(ftb) + multi_borrower"
        " + C(prop, Treatment('SF')) + retail + short_term + multi_unit")
FORMULAS = {
    "A_origination": f"default_24m ~ {BASE}",
    "B_macro": f"default_24m ~ {BASE} + hpa_24m + C(mtm_b, Treatment('<=80'))",
}


# ---------- metrics ----------
def auc(y: np.ndarray, p: np.ndarray) -> float:
    """Rank-based AUC (Mann-Whitney)."""
    r = pd.Series(p).rank().values
    n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def metrics(name, label, y, p) -> dict:
    a = auc(y, p)
    return {"model": name, "sample": label, "loans": len(y), "defaults": int(y.sum()),
            "observed_rate": y.mean(), "mean_predicted": p.mean(),
            "pred_to_obs": p.mean() / y.mean(), "auc": a, "gini": 2 * a - 1,
            "brier": np.mean((p - y) ** 2)}


def calibration(y, p, n=10) -> pd.DataFrame:
    d = pd.DataFrame({"y": y, "p": p})
    d["decile"] = pd.qcut(d["p"].rank(method="first"), n, labels=False) + 1
    return d.groupby("decile").agg(loans=("y", "size"), observed=("y", "mean"), predicted=("p", "mean"))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    hpi = load_hpi()
    data = {y: sample(y, hpi) for y in TRAIN + [OOT, RECENT]}
    train = pd.concat([data[y] for y in TRAIN], ignore_index=True)

    rows, calib, coefs = [], {}, {}
    for name, f in FORMULAS.items():
        fit = smf.logit(f, data=train).fit(disp=0, maxiter=200)
        ci = fit.conf_int()
        coefs[name] = pd.DataFrame({"odds_ratio": np.exp(fit.params), "ci_low": np.exp(ci[0]),
                                    "ci_high": np.exp(ci[1]), "p_value": fit.pvalues})
        for label, d in [("train 2007+2012", train), (f"OOT {OOT}", data[OOT]), (f"recent {RECENT} (complete window)", data[RECENT])]:
            p = fit.predict(d).values; y = d["default_24m"].values.astype(int)
            rows.append(metrics(name, label, y, p))
            if label.startswith("OOT") or label.startswith("recent"):
                calib[(name, label.split()[0])] = calibration(y, p)

    perf = pd.DataFrame(rows)
    perf.to_csv(OUT / "model_performance.csv", index=False, float_format="%.4f")
    pd.concat(coefs, names=["model", "term"]).to_csv(OUT / "logit_odds_ratios.csv", float_format="%.4f")
    pd.concat(calib, names=["model", "sample"]).to_csv(OUT / "calibration_deciles.csv", float_format="%.4f")

    # Calibration chart, OOT 2017
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, name in zip(axes, FORMULAS):
        c = calib[(name, "OOT")]
        ax.plot(c.index, c["observed"] * 100, "o-", color="#c44536", label="Observed")
        ax.plot(c.index, c["predicted"] * 100, "s--", color="#2a6f97", label="Predicted")
        ax.set_title(f"{name} — out-of-time {OOT}", fontsize=10)
        ax.set_xlabel("Risk decile (1 = safest)")
        ax.set_xticks(range(1, 11))
    axes[0].set_ylabel("24-month default rate (%)")
    axes[0].legend(frameon=False)
    fig.suptitle("Calibration: trained on 2007+2012, tested on 2017", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / "calibration_oot_2017.png", dpi=200)

    # House prices: training vs later vintages
    hp = pd.DataFrame({y: d["hpa_24m"].describe()[["mean", "50%", "min", "max"]] for y, d in data.items()}).T
    hp.to_csv(OUT / "hpa_24m_by_vintage.csv", float_format="%.2f")
    print(perf.round(4).to_string(index=False))
    print(hp.round(1))


if __name__ == "__main__":
    main()
