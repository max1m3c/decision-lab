"""Study 03, macro layer: monthly insolvencies by sector explained by public macro-financial series.

Why a separate model. The company-level model (model_scoring.py) ranks companies well but is
trained on two dates, so it cannot learn how the overall level of risk moves with interest
rates, demand or energy prices. Here the unit is a sector and a month (13 sectors x 106
months, January 2018 to October 2026): enough variation over time to estimate those effects.
The approach follows the literature on default waves:
- Duffie, Saita and Wang (2007) and Duffie, Eckner, Horel and Saita (2009): default intensities
  depend on firm data and on common macro-financial factors (rates, market returns).
- Jacobson, Lindé and Roszbach (2013): firm-level ratios rank firms; macro factors are needed
  for the level and for stress testing ("satellite" models used in bank stress tests).
- Carling, Jacobson, Lindé and Roszbach (2007); Bonfim (2009): the same on bank loan data.

Model. Poisson regression (quasi-likelihood, standard errors clustered by month) of the number
of companies opening insolvency proceedings in sector s and month t, with the number of active
companies as exposure, sector and calendar-month effects (courts slow down in August), and
lagged macro variables. From March 2020 to December 2021 the State support measures (loan
guarantees, deferrals, solidarity fund) cut the usual link between activity and insolvencies,
so this period gets its own level and the macro variables are switched off during it.

Validation: estimated on July 2018 - December 2023, tested on January 2024 - October 2026.
Then re-estimated on all months and used for 2027 scenarios.

Inputs : data/processed/fr/{sirene,bodacc_pcl}.csv.gz, data/raw/macro/*.csv (macro_download.py)
Outputs: studies/03_french_firms/results/v3_*.csv|png ; data/private/watchlist_stressed.csv if the
         private watchlist exists.

Usage: uv run python studies/03_french_firms/src/sector_month.py
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).parent))
from build import load_openings, naf_section  # noqa: E402

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[3]
PROC, MACRO = ROOT / "data" / "processed" / "fr", ROOT / "data" / "raw" / "macro"
OUT, PRIV = ROOT / "studies" / "03_french_firms" / "results", ROOT / "data" / "private"
FIRST, LAST = pd.Period("2018-01", "M"), pd.Period("2026-10", "M")
TRAIN_END, TEST_START = pd.Period("2023-12", "M"), pd.Period("2024-01", "M")
SUPPORT = (pd.Period("2020-03", "M"), pd.Period("2021-12", "M"))
KEEP = ["C", "F", "G", "H", "I", "J", "L", "M", "N", "Q", "R", "S"]  # others pooled
NAMES = {"C": "Manufacturing", "F": "Construction", "G": "Trade", "H": "Transport", "I": "Hotels & restaurants",
         "J": "Information & communication", "L": "Real estate", "M": "Professional services",
         "N": "Administrative services", "Q": "Health & social work", "R": "Arts & leisure",
         "S": "Other services", "other": "Other sectors"}
# candidate drivers, each signed so that a higher value should mean more insolvencies
LABELS = {
    "climate_gap": "Business climate below its average (INSEE), 10 points",
    "rate_level": "3-month Euribor, 12-month average, 1 point",
    "rate_change": "Rise in 3-month Euribor over 12 months, 1 point",
    "gas_level": "EU gas price, 12-month average (log), +50%",
    "gas_change": "Rise in EU gas price over 12 months (log)",
    "unemp_change": "Rise in unemployment over 12 months, 1 point",
    "sovereign_spread": "France-Germany 10-year spread, 1 point",
    "market_stress": "Market stress, VIX (log)",
}
# specifications compared out of time (all reported in v3_specifications.csv, see the README)
SPECS = {
    "A. rates (change), spread, energy (change), market stress, demand":
        ["climate_gap", "rate_change", "sovereign_spread", "gas_change", "market_stress"],
    "B. rates (level), spread, energy (change), market stress, demand":
        ["climate_gap", "rate_level", "sovereign_spread", "gas_change", "market_stress"],
    "C. demand, rates (level)": ["climate_gap", "rate_level"],
    "D. demand, rates (level), spread": ["climate_gap", "rate_level", "sovereign_spread"],
    "E. demand, rates (level), energy (level)": ["climate_gap", "rate_level", "gas_level"],
    "F. demand, rates (level), energy (level), unemployment (chosen)":
        ["climate_gap", "rate_level", "gas_level", "unemp_change"],
}
CHOSEN = "F. demand, rates (level), energy (level), unemployment (chosen)"
DRIVERS = {k: LABELS[k] for k in SPECS[CHOSEN]}
STEP = {"climate_gap": 1.0, "rate_level": 1.0, "rate_change": 1.0, "gas_level": np.log(1.5),
        "unemp_change": 1.0, "sovereign_spread": 1.0}
INTERACT = {"gas_level": ["C", "I"], "rate_level": ["F", "L"]}  # energy-intensive; rate-sensitive (chosen spec only)


# ---------------------------------------------------------------- data
def coverage_spans() -> pd.DataFrame:
    """Months during which each company has published accounts in hand, as in the company score:
    accounts closed between 54 and 6 months before. Using the same definition every month keeps
    the population comparable over time (a company that failed in 2018 had less time to appear
    in an accounts file that starts in 2016 than one that failed in 2024)."""
    files = sorted((PROC / "ratios_by_year").glob("ratios_*.csv.gz")) or [PROC / "ratios.csv.gz"]
    r = pd.concat([pd.read_csv(f, usecols=["siren", "date_cloture_exercice"], dtype=str) for f in files])
    r["siren"] = r["siren"].str.zfill(9)
    c = pd.to_datetime(r["date_cloture_exercice"], errors="coerce").dt.to_period("M")
    r = pd.DataFrame({"siren": r["siren"].values, "c": c.values}).dropna().drop_duplicates()
    r["start"] = (r["c"] + 6).apply(lambda q: q.ordinal)
    r["end"] = r["start"] + 48  # exclusive: covered while closing in (m-54, m-6]
    r = r.sort_values(["siren", "start"]).reset_index(drop=True)
    prev_end = r.groupby("siren")["end"].cummax().groupby(r["siren"]).shift()
    r["seg"] = (prev_end.isna() | (r["start"] > prev_end)).cumsum()
    return r.groupby("seg").agg(siren=("siren", "first"), start=("start", "min"), end=("end", "max"))


def sector_panel() -> pd.DataFrame:
    s = pd.read_csv(PROC / "sirene.csv.gz", dtype=str,
                    usecols=["siren", "etatAdministratifUniteLegale", "dateDebut", "activitePrincipaleUniteLegale"])
    s["sector"] = naf_section(s["activitePrincipaleUniteLegale"].fillna(""))
    s.loc[~s["sector"].isin(KEEP), "sector"] = "other"
    death = pd.to_datetime(s["dateDebut"], errors="coerce").dt.to_period("M").where(
        s["etatAdministratifUniteLegale"] == "C")
    s["death"] = death.apply(lambda q: q.ordinal if pd.notna(q) else np.nan)
    sp = coverage_spans().merge(s[["siren", "sector", "death"]], on="siren")
    sp["end"] = np.where(sp["death"].notna(), np.minimum(sp["end"], sp["death"] + 1), sp["end"])
    sp = sp[sp["end"] > sp["start"]]

    months = pd.period_range(FIRST, "2027-12", freq="M")
    o = np.array([m.ordinal for m in months])
    rows = []
    for sec, g in sp.groupby("sector"):
        st, en = np.sort(g["start"].values), np.sort(g["end"].values)
        active = np.searchsorted(st, o, side="right") - np.searchsorted(en, o, side="right")
        rows += [(sec, m, int(a)) for m, a in zip(months, active)]
    p = pd.DataFrame(rows, columns=["sector", "month", "active"])

    ops, _ = load_openings()
    ops = ops.sort_values("date")
    gap = ops.groupby("siren")["date"].diff().dt.days
    ops = ops[gap.isna() | (gap > 365)].copy()  # a new failure, not a follow-up judgment
    ops["month"] = ops["date"].dt.to_period("M")
    ops["mo"] = ops["month"].apply(lambda q: q.ordinal)
    ops = ops.merge(sp[["siren", "sector", "start", "end"]], on="siren")
    ops = ops[(ops["mo"] >= ops["start"]) & (ops["mo"] < ops["end"])].drop_duplicates(["siren", "month"])
    n = ops.groupby(["sector", "month"]).size().rename("openings")
    p = p.merge(n, left_on=["sector", "month"], right_index=True, how="left")
    p.loc[p["month"] <= LAST, "openings"] = p.loc[p["month"] <= LAST, "openings"].fillna(0)
    last = p[p["month"] == LAST].set_index("sector")["active"]
    p.loc[p["month"] > LAST, "active"] = last.reindex(p.loc[p["month"] > LAST, "sector"]).values  # held constant
    return p


def load_macro() -> pd.DataFrame:
    idx = pd.period_range("2016-01", "2027-12", freq="M")
    m = pd.DataFrame(index=idx)
    for f in sorted(MACRO.glob("*.csv")):
        d = pd.read_csv(f)
        m[f.stem] = pd.Series(d["value"].values, index=pd.to_datetime(d["date"]).dt.to_period("M"))
    return m


def drivers(m: pd.DataFrame) -> pd.DataFrame:
    """Turn the raw series into lagged drivers known at the start of each month."""
    m = m.ffill()
    smooth = lambda x: x.rolling(6, min_periods=1).mean()  # noqa: E731 (6-month average)
    year = lambda x: x.rolling(12, min_periods=1).mean()  # noqa: E731 (12-month average)
    x = pd.DataFrame(index=m.index)
    x["climate_gap"] = (100 - smooth(m["business_climate_fr"])).shift(3) / 10
    x["rate_level"] = year(m["euribor_3m"]).shift(6)
    x["rate_change"] = (m["euribor_3m"] - m["euribor_3m"].shift(12)).shift(6)
    x["gas_level"] = np.log(year(m["gas_price_eu"])).shift(6)
    x["gas_change"] = (np.log(m["gas_price_eu"]) - np.log(m["gas_price_eu"].shift(12))).shift(6)
    x["unemp_change"] = (m["unemployment_fr"] - m["unemployment_fr"].shift(12)).shift(3)
    x["sovereign_spread"] = smooth(m["yield_10y_fr"] - m["yield_10y_de"]).shift(3)
    x["market_stress"] = np.log(smooth(m["vix"])).shift(3)
    return x


def design(p: pd.DataFrame, x: pd.DataFrame, macro: bool, cols_ref: list[str] | None = None,
           drv: list[str] | None = None) -> pd.DataFrame:
    drv = drv or list(DRIVERS)
    d = p[["sector", "month"]].copy()
    X = pd.get_dummies(d["sector"], prefix="s", dtype=float).drop(columns="s_other")
    X = X.join(pd.get_dummies(d["month"].dt.month, prefix="m", dtype=float).drop(columns="m_1"))
    sup = d["month"].between(*SUPPORT).astype(float)
    X["support_period"] = sup
    if macro:
        v = x.reindex(d["month"]).reset_index(drop=True)
        v.index = d.index
        for c in drv:
            X[c] = v[c] * (1 - sup)
        for c, secs in (INTERACT.items() if drv == list(DRIVERS) else []):
            for s_ in secs:
                X[f"{c}_x_{s_}"] = X[c] * (d["sector"] == s_)
    X = sm.add_constant(X, has_constant="add")
    return X.reindex(columns=cols_ref, fill_value=0.0) if cols_ref else X


def fit(p: pd.DataFrame, x: pd.DataFrame, macro: bool, drv: list[str] | None = None):
    X = design(p, x, macro, drv=drv)
    groups = p["month"].astype(str).factorize()[0]
    res = sm.GLM(p["openings"], X, family=sm.families.Poisson(), offset=np.log(p["active"])).fit(
        cov_type="cluster", cov_kwds={"groups": groups})
    return res, list(X.columns)


def predict(res, cols, p, x, macro, beta=None, drv=None) -> np.ndarray:
    X = design(p, x, macro, cols, drv)
    b = res.params.values if beta is None else beta
    return np.exp(X.values @ b + np.log(p["active"].values))


# ---------------------------------------------------------------- scenarios
SCEN = {  # end-point of each series, reached linearly between Nov 2026 and Apr 2027, then held
    "Baseline": {},  # every series stays at its latest value
    # demand falls to its 2012-2013 low, rates and energy back towards their 2023 levels
    "Adverse": {"business_climate_fr": 88, "euribor_3m": +1.5, "gas_price_eu": 2.0, "unemployment_fr": +1.0},
    # demand as in 2009, rates at their 2023 peak plus, energy as in late 2022
    "Severe": {"business_climate_fr": 78, "euribor_3m": +2.5, "gas_price_eu": 3.0, "unemployment_fr": +2.0},
}


def scenario(m: pd.DataFrame, shocks: dict) -> pd.DataFrame:
    m = m.ffill().copy()
    start, end = pd.Period("2026-11", "M"), pd.Period("2027-04", "M")
    for col, target in shocks.items():
        base = m.loc[pd.Period("2026-10", "M"), col]
        if col == "business_climate_fr":
            goal = target
        elif col == "gas_price_eu":
            goal = base * target
        else:
            goal = base + target
        path = pd.period_range(start, "2027-12", freq="M")
        w = np.clip([(t - start).n / (end - start).n for t in path], 0, 1)
        m.loc[path, col] = base + w * (goal - base)
    return m


# ---------------------------------------------------------------- main
def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = sector_panel()
    m = load_macro()
    x = drivers(m)
    hist = p[(p["month"] >= pd.Period("2018-07", "M")) & (p["month"] <= LAST)].reset_index(drop=True)
    train = hist[hist["month"] <= TRAIN_END].reset_index(drop=True)
    test = hist[hist["month"] >= TEST_START].reset_index(drop=True)

    # 1. out-of-time test: no macro vs macro vs persistence of the last 12 months
    out = {}
    for name, macro in [("No macro (sector, season, support period)", False), ("With macro drivers", True)]:
        res, cols = fit(train, x, macro)
        out[name] = predict(res, cols, test, x, macro)
    r0, _ = fit(train, x, False)
    seas = np.exp([0.0] + [r0.params[f"m_{k}"] for k in range(2, 13)])
    seas = seas / seas.mean()
    last12 = train[train["month"] > TRAIN_END - 12].groupby("sector")[["openings", "active"]].sum()
    rate12 = (last12["openings"] / last12["active"]).reindex(test["sector"]).values
    out["Persistence (rate of the last 12 months)"] = rate12 * test["active"].values * seas[test["month"].dt.month.values - 1]
    test["year"] = test["month"].dt.year
    rows = []
    for name, pred in out.items():
        t = test.assign(pred=pred)
        by_year = t.groupby("year")[["openings", "pred"]].sum()
        sy = t.groupby(["year", "sector"])[["openings", "pred"]].sum()
        for yr, g in by_year.iterrows():
            e = sy.loc[yr]
            rows.append({"model": name, "year": int(yr) if yr < 2026 else "2026 (Jan-Oct)",
                         "observed": int(g["openings"]), "predicted": round(g["pred"]),
                         "error_total_%": round(100 * (g["pred"] / g["openings"] - 1), 1),
                         "mean_abs_error_by_sector_%": round(100 * (abs(e["pred"] / e["openings"] - 1)).mean(), 1)})
    perf = pd.DataFrame(rows)
    perf.to_csv(OUT / "v3_out_of_time.csv", index=False)
    print(perf.to_string(index=False))

    # 1b. every specification tried, out of time (transparency on the specification search)
    spec_rows = []
    for name, drv in SPECS.items():
        r_, c_ = fit(train, x, True, drv)
        pr = predict(r_, c_, test, x, True, drv=drv)
        t = test.assign(pred=pr).groupby("year")[["openings", "pred"]].sum()
        rf, _ = fit(hist, x, True, drv)
        row = {"specification": name}
        row.update({f"error_{y}_%": round(100 * (g["pred"] / g["openings"] - 1), 1) for y, g in t.iterrows()})
        row["wrong_sign_or_p>0.10_full_sample"] = ", ".join(
            c for c in drv if rf.params[c] <= 0 or rf.pvalues[c] > 0.10) or "none"
        spec_rows.append(row)
    specs = pd.DataFrame(spec_rows)
    specs.to_csv(OUT / "v3_specifications.csv", index=False)
    print(specs.to_string(index=False))

    # 2. full-sample model: effects of the drivers
    res, cols = fit(hist, x, True)
    sd = x.loc[hist["month"].unique()].std()
    eff = []
    for c, label in DRIVERS.items():
        step = STEP.get(c, sd[c])
        b, se = res.params[c], res.bse[c]
        eff.append({"driver": label, "variable": c, "shock": round(step, 2), "coef": round(b, 4),
                    "se_clustered": round(se, 4), "p_value": round(res.pvalues[c], 4),
                    "effect_%": round(100 * (np.exp(b * step) - 1), 1),
                    "low_90_%": round(100 * (np.exp((b - 1.645 * se) * step) - 1), 1),
                    "high_90_%": round(100 * (np.exp((b + 1.645 * se) * step) - 1), 1)})
    for c, secs in INTERACT.items():
        for s_ in secs:
            k = f"{c}_x_{s_}"
            eff.append({"driver": f"extra effect in {NAMES[s_]}", "variable": k, "shock": None,
                        "coef": round(res.params[k], 4), "se_clustered": round(res.bse[k], 4),
                        "p_value": round(res.pvalues[k], 4)})
    eff.append({"driver": "Support period Mar 2020 - Dec 2021 (level)", "variable": "support_period",
                "coef": round(res.params["support_period"], 4), "se_clustered": round(res.bse["support_period"], 4),
                "p_value": round(res.pvalues["support_period"], 4),
                "effect_%": round(100 * (np.exp(res.params["support_period"]) - 1), 1)})
    eff = pd.DataFrame(eff)
    eff.to_csv(OUT / "v3_macro_effects.csv", index=False)
    print(eff.to_string(index=False))
    disp = (res.resid_pearson ** 2).sum() / res.df_resid
    print(f"overdispersion (Pearson chi2 / df): {disp:.2f}")

    # 3. scenarios for 2027 with parameter uncertainty (draws from the clustered covariance)
    fut = p[(p["month"] >= pd.Period("2026-11", "M"))].reset_index(drop=True)
    rng = np.random.default_rng(3)
    draws = rng.multivariate_normal(res.params.values, res.cov_params().values, 1000)
    sc_rows, sc_sector, paths = [], [], {}
    for name, shocks in SCEN.items():
        xs = drivers(scenario(m, shocks))
        pred = predict(res, cols, fut, xs, True)
        f27 = fut["month"].dt.year == 2027
        sims = np.array([predict(res, cols, fut[f27].reset_index(drop=True), xs, True, b).sum() for b in draws[:300]])
        sc_rows.append({"scenario": name, "insolvencies_2027": round(pred[f27].sum()),
                        "low_90": round(np.percentile(sims, 5)), "high_90": round(np.percentile(sims, 95))})
        sec = fut[f27].assign(pred=pred[f27]).groupby("sector")["pred"].sum()
        act = fut[f27].groupby("sector")["active"].mean()
        sc_sector.append(pd.DataFrame({"scenario": name, "sector": sec.index, "name": sec.index.map(NAMES),
                                       "insolvencies_2027": sec.round().values,
                                       "rate_2027_%": (100 * sec / act).round(2).values}))
        paths[name] = fut.assign(pred=pred).groupby("month")["pred"].sum()
    sc = pd.DataFrame(sc_rows)
    sc["vs_baseline_%"] = (100 * (sc["insolvencies_2027"] / sc.loc[0, "insolvencies_2027"] - 1)).round(1)
    sc.to_csv(OUT / "v3_scenarios_2027.csv", index=False)
    scs = pd.concat(sc_sector)
    base = scs[scs["scenario"] == "Baseline"].set_index("sector")["insolvencies_2027"]
    scs["multiplier_vs_baseline"] = (scs["insolvencies_2027"] / scs["sector"].map(base)).round(3)
    scs.to_csv(OUT / "v3_scenarios_2027_by_sector.csv", index=False)
    print(sc.to_string(index=False))
    print(scs[scs["scenario"] != "Baseline"].pivot(index="name", columns="scenario", values="multiplier_vs_baseline"))

    # 4. private: stressed PDs of the watchlist (sector multiplier applied on the odds)
    wl = PRIV / "watchlist_large_companies.csv"
    if wl.exists():
        w = pd.read_csv(wl, dtype={"siren": str})
        key = w["sector"].where(w["sector"].isin(KEEP), "other")
        for name in ("Adverse", "Severe"):
            mult = scs[scs["scenario"] == name].set_index("sector")["multiplier_vs_baseline"]
            odds = w["pd"] / (1 - w["pd"]) * key.map(mult).fillna(1).values
            w[f"pd_{name.lower()}"] = (odds / (1 + odds)).round(4)
        w.to_csv(PRIV / "watchlist_stressed.csv", index=False)

    # 5. charts
    blue, grey, red, text2 = "#257de0", "#9a9a9a", "#d64545", "#666666"
    nat = hist.groupby("month")["openings"].sum()
    r_tr, c_tr = fit(train, x, True)
    fitted = pd.Series(predict(r_tr, c_tr, hist, x, True), index=hist.index).groupby(hist["month"]).sum()
    r_n, c_n = fit(train, x, False)
    nomac = pd.Series(predict(r_n, c_n, hist, x, False), index=hist.index).groupby(hist["month"]).sum()
    roll = lambda s: s.rolling(12).sum()  # noqa: E731
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ts = lambda s: s.index.to_timestamp()  # noqa: E731
    ax.plot(ts(roll(nat)), roll(nat) / 1e3, color="#222222", lw=2, label="Observed")
    ax.plot(ts(roll(fitted)), roll(fitted) / 1e3, color=blue, lw=1.6, ls="--",
            label="Model with macro drivers (estimated up to 2023)")
    ax.plot(ts(roll(nomac)), roll(nomac) / 1e3, color=grey, lw=1.4, ls=":", label="Model without macro drivers")
    for name, col in [("Baseline", blue), ("Adverse", "#e08a25"), ("Severe", red)]:
        s = pd.concat([nat, paths[name]])
        s = roll(s).loc[pd.Period("2026-10", "M"):]
        ax.plot(ts(s), s / 1e3, color=col, lw=1.6, label=f"2027 scenario: {name.lower()}")
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-31"), color="#eeeeee", zorder=0)
    ax.text(pd.Timestamp("2020-04-01"), ax.get_ylim()[0] + 0.3, "State support\nmeasures", fontsize=8, color=text2)
    ax.axvline(pd.Timestamp("2024-01-01"), color=text2, lw=0.8)
    ax.text(pd.Timestamp("2024-02-01"), ax.get_ylim()[0] + 1, "test period", fontsize=8, color=text2)
    ax.set_ylabel("Insolvency openings over the past 12 months\n(thousands, companies filing accounts)", color=text2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    ax.set_title("Macro drivers account for most of the rise in insolvencies since 2022", fontsize=9.5, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "v3_insolvencies_and_scenarios.png", dpi=200); plt.close(fig)

    e = eff.dropna(subset=["effect_%"]).iloc[:len(DRIVERS)].iloc[::-1]
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ax.barh(e["driver"], e["effect_%"], color=blue, height=0.55)
    ax.errorbar(e["effect_%"], range(len(e)), xerr=[e["effect_%"] - e["low_90_%"], e["high_90_%"] - e["effect_%"]],
                fmt="none", ecolor="#222222", lw=1, capsize=3)
    ax.axvline(0, color=text2, lw=0.8)
    ax.set_xlabel("Change in insolvencies (%), other drivers unchanged, with 90% interval", color=text2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Effect of an adverse move in each driver", fontsize=9.5, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "v3_macro_effects.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    main()
