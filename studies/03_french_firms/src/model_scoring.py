"""Study 03, version 2: model on scoring dates, with the "stopped filing" signals.

learn  : 1 July 2018 and 1 July 2023 (outcomes mid-2018 to mid-2019, mid-2023 to mid-2024)
test   : 1 July 2024 (never seen)
check  : 1 July 2025 (latest complete year)
project: 1 January 2026 (outcomes in 2026 only partly observed so far)
The value of the new variables is measured by refitting the same model without them.

A private watch list of named companies is written to data/private/ (excluded from
git, never published): a list of named companies with a risk score could harm
real companies if the model is wrong.

Usage: uv run python studies/03_french_firms/src/model_scoring.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance

sys.path.insert(0, str(Path(__file__).parent))
from model import CATS, RATIOS, SECTOR_NAMES, apply_shift, auc, shift_to  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PROC, PRIVATE = ROOT / "data" / "processed" / "fr", ROOT / "data" / "private"
OUT = Path(__file__).resolve().parents[1] / "results"
TRAIN, TEST, CHECK, PROJECT = ["2018-07-01", "2023-07-01"], "2024-07-01", "2025-07-01", "2026-01-01"
BASE = RATIOS + ["log_sales", "age_years", "sales_growth", "no_sales", "net_loss", "negative_ebitda",
                 "simplified", "confidential", "has_previous"]
FILING = ["months_since_accounts", "missing_latest", "filings_4y"]
MACRO = ["sector_recent_rate"]


def sector_recent_rate(d: pd.DataFrame) -> pd.Series:
    """Insolvency openings in the 6 months before each scoring date, per sector, as a yearly
    rate of the companies scored in that sector. Public (BODACC) and known on the scoring
    date; a proxy for the common 'frailty' factor of Duffie et al. (2009) and for sector
    shocks (energy prices, rates, demand) that firm accounts reveal only with a lag."""
    from build import load_openings, naf_section
    ops, _ = load_openings()
    sec = pd.read_csv(PROC / "sirene.csv.gz", dtype=str, usecols=["siren", "activitePrincipaleUniteLegale"])
    sec["sector"] = naf_section(sec["activitePrincipaleUniteLegale"].fillna(""))
    ops = ops.merge(sec[["siren", "sector"]], on="siren")
    rates = {}
    for t, g in d.groupby("score_date"):
        T = pd.Timestamp(t)
        recent = ops[(ops["date"] > T - pd.DateOffset(months=6)) & (ops["date"] <= T)]
        n_open = recent.drop_duplicates("siren").groupby("sector").size()
        n_firms = g.groupby("sector").size()
        rates[t] = (2 * n_open.reindex(n_firms.index).fillna(0) / n_firms)
    lookup = pd.concat(rates, names=["score_date", "sector"]).rename("r")
    idx = pd.MultiIndex.from_arrays([d["score_date"], d["sector"]])
    return pd.Series(lookup.reindex(idx).values, index=d.index)


def X(d: pd.DataFrame, cols: list[str], cats: dict) -> pd.DataFrame:
    x = d[cols].astype(float).copy()
    for c in CATS:
        v = d[c].fillna("unknown")
        x[c] = pd.Categorical(v.where(v.isin(cats[c]), "unknown"), categories=cats[c]).codes.astype(float)
    return x


def gbm(cols):
    return HistGradientBoostingClassifier(learning_rate=0.05, max_iter=500, max_leaf_nodes=31, min_samples_leaf=200,
                                          l2_regularization=1.0, early_stopping=True, validation_fraction=0.15,
                                          random_state=0, categorical_features=[c in CATS for c in cols + CATS])


def main() -> None:
    need = set(TRAIN + [TEST, CHECK, PROJECT])
    num = {c: "float32" for c in BASE + FILING + ["chiffre_d_affaires"]}
    parts = []
    for ch in pd.read_csv(PROC / "scoring_panel.csv.gz", chunksize=1_000_000,
                          usecols=["siren", "score_date", "default_12m"] + CATS + BASE + FILING + ["chiffre_d_affaires"],
                          dtype={"siren": str, "sector": "category", "legal_form": "category", **num}):
        ch["score_date"] = ch["score_date"].str[:10]
        parts.append(ch[ch["score_date"].isin(need)])
    d = pd.concat(parts, ignore_index=True)
    del parts
    for c in CATS:
        d[c] = d[c].astype(object).where(d[c].notna(), "unknown").astype(str)
    cats = {c: sorted(set(d[c]) | {"unknown"}) for c in CATS}
    d["sector_recent_rate"] = sector_recent_rate(d).astype("float32")
    tr = d[d["score_date"].isin(TRAIN)]
    te, ck, pj = (d[d["score_date"] == t].copy() for t in (TEST, CHECK, PROJECT))
    models = {"without filing signals": BASE, "with filing signals": BASE + FILING,
              "with filing signals + sector insolvency trend": BASE + FILING + MACRO}
    fitted, rows = {}, []
    for name, cols in models.items():
        m = gbm(cols).fit(X(tr, cols, cats), tr["default_12m"])
        fitted[name] = (m, cols)
        for label, s in [("test 2024", te), ("check 2025", ck)]:
            p = m.predict_proba(X(s, cols, cats))[:, 1]
            y = s["default_12m"].values
            top = np.argsort(-p)[: len(p) // 10]
            rows.append({"model": name, "sample": label, "companies": len(y), "defaults": int(y.sum()),
                         "observed_rate": y.mean(), "pred_to_obs": p.mean() / y.mean(), "auc": auc(y, p),
                         "defaults_in_top10pct": y[top].sum() / y.sum()})
    perf = pd.DataFrame(rows)
    perf.to_csv(OUT / "v2_model_performance.csv", index=False, float_format="%.4f")

    best = max(models, key=lambda k: perf[(perf["model"] == k) & (perf["sample"] == "test 2024")]["auc"].iloc[0])
    print("champion:", best)
    m, cols = fitted[best]
    p_te = m.predict_proba(X(te, cols, cats))[:, 1]
    p_ck = m.predict_proba(X(ck, cols, cats))[:, 1]
    s_te, s_ck = shift_to(p_te, te["default_12m"].mean()), shift_to(p_ck, ck["default_12m"].mean())
    pd.Series({"2025_pred_to_obs_before": p_ck.mean() / ck["default_12m"].mean(),
               "2025_pred_to_obs_after_2024_shift": apply_shift(p_ck, s_te).mean() / ck["default_12m"].mean(),
               "shift_used_for_projection": s_ck}).to_csv(OUT / "v2_recalibration.csv", header=["value"], float_format="%.4f")

    sub = te.sample(200_000, random_state=0)
    imp = permutation_importance(m, X(sub, cols, cats), sub["default_12m"], scoring="roc_auc", n_repeats=3, random_state=0)
    pd.Series(imp.importances_mean, index=cols + CATS).sort_values(ascending=False).rename("auc_drop").to_csv(
        OUT / "v2_permutation_importance.csv", float_format="%.4f")

    # Plain-language view: default rate by months since the latest available accounts (test date)
    band = pd.cut(te["months_since_accounts"], [6, 12, 18, 24, 36, 60],
                  labels=["6-12", "12-18", "18-24", "24-36", "36+"])
    by = te.groupby(band, observed=True)["default_12m"].agg(["size", "mean"])
    by.to_csv(OUT / "v2_default_rate_by_filing_delay.csv", float_format="%.5f")
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    bars = ax.bar(by.index.astype(str), by["mean"] * 100, color="#257de0", width=0.6)
    for b_, v in zip(bars, by["mean"] * 100):
        ax.text(b_.get_x() + b_.get_width() / 2, v + 0.03, f"{v:.1f}%", ha="center", fontsize=9)
    ax.set_xlabel("Months between the latest accounts and 1 July 2024", color="#666666")
    ax.set_ylabel("Insolvency in the next 12 months (%)", color="#666666")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Companies that stop filing accounts are far more likely to fail", fontsize=9.5, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "v2_default_rate_by_filing_delay.png", dpi=200); plt.close(fig)

    # Projection at 1 January 2026, recalibrated on the 2025 outcomes
    pj["pd"] = apply_shift(m.predict_proba(X(pj, cols, cats))[:, 1], s_ck)
    srt = pj["pd"].sort_values(ascending=False)
    pd.Series({"companies": len(pj), "mean_pd": pj["pd"].mean(), "expected_insolvencies": pj["pd"].sum(),
               "riskiest_10pct_share": srt.head(len(srt) // 10).sum() / srt.sum()}).to_csv(
        OUT / "v2_projection_summary.csv", header=["value"], float_format="%.4f")
    sec = pj.groupby("sector").agg(companies=("pd", "size"), mean_pd=("pd", "mean"))
    sec["name"] = sec.index.map(SECTOR_NAMES)
    sec.to_csv(OUT / "v2_projection_by_sector.csv", float_format="%.5f")

    # Private watch list: large companies (sales >= EUR 50m in latest accounts), highest risk first
    PRIVATE.mkdir(parents=True, exist_ok=True)
    big = pj[pj["chiffre_d_affaires"] >= 50e6].sort_values("pd", ascending=False)
    big[["siren", "pd", "chiffre_d_affaires", "sector", "legal_form", "months_since_accounts", "net_loss",
         "autonomie_financiere", "ratio_de_liquidite", "taux_d_endettement", "couverture_des_interets"]].head(200).to_csv(
        PRIVATE / "watchlist_large_companies.csv", index=False, float_format="%.4f")

    print(perf.round(4).to_string(index=False))
    print(pd.read_csv(OUT / "v2_recalibration.csv"))
    print(pd.read_csv(OUT / "v2_permutation_importance.csv").head(8))
    print(by)
    print(pd.read_csv(OUT / "v2_projection_summary.csv"))
    print(big.head(25)[["siren", "pd", "chiffre_d_affaires", "sector", "months_since_accounts", "net_loss",
                        "autonomie_financiere", "ratio_de_liquidite"]].round(3).to_string(index=False))
    print(f"large companies: {len(big):,}; with pd > 5%: {(big['pd'] > 0.05).sum()}")


if __name__ == "__main__":
    main()
