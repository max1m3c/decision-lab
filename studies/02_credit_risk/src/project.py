"""Study 02 — 2024 vintage: projection, risk segments and house-price stress test.

Champion model: Logit B (trained on 2007 + 2012), see model.py and challenger.py.

Steps (with the literature that motivates each one)
1. Recalibration ("calibration-in-the-large"). Default models drift when the
   lending environment changes (Rajan, Seru & Vig 2015; Kiefer & Mayock 2020), and
   EBA/GL/2017/16 requires PDs calibrated on representative recent data plus a
   margin of conservatism. We shift the intercept so that the mean PD equals the
   observed default rate of the 2024 loans whose 24-month window is complete, and
   carry the 95% confidence interval of that rate as an uncertainty band.
2. Baseline projection for ALL 2024 loans: realized state house prices up to the
   last FHFA quarter, then +1.6% a year (FHFA HPI, January 2026 year-on-year).
3. Decomposition: why is 2024 riskier than 2017? Re-score 2024 loans with the
   2017 house-price environment to separate borrower mix from house prices.
4. Stress test (counterfactual: the 2024 book facing a shock during its first
   24 months): -10% and -30% nominal house prices. -30% is the 2026 Federal Reserve
   severely adverse scenario. Training data include declines down to -46%, so the
   model is not extrapolating. The Fed scenario also lifts unemployment to 10%,
   which the model does not capture: Ganong & Noel (2023) and Elul et al. (2010)
   show cash-flow shocks drive most defaults, so stressed PDs are a LOWER BOUND.

Usage: uv run python studies/02_credit_risk/src/project.py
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
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).parent))
import model as m  # noqa: E402

BASELINE_GROWTH = 0.016  # FHFA HPI, +1.6% year on year (January 2026 monthly report)
SCENARIOS = {"baseline": None, "house prices -10%": -10.0, "Fed severely adverse: house prices -30%": -30.0}


def hpa_baseline(df: pd.DataFrame, hpi: pd.Series) -> pd.Series:
    """Realized state HPI change up to the last available quarter, then baseline growth."""
    last_q = hpi.index.get_level_values(1).max()
    fp = pd.to_datetime(df["first_pay_date"])
    q0 = (fp - pd.DateOffset(months=1)).dt.to_period("Q")
    q1 = (fp + pd.DateOffset(months=m.HORIZON - 1)).dt.to_period("Q")
    q_obs = q1.where(q1 <= last_q, last_q)
    i0 = hpi.reindex(pd.MultiIndex.from_arrays([df["state"], q0])).values
    i_obs = hpi.reindex(pd.MultiIndex.from_arrays([df["state"], q_obs])).values
    years_left = np.array([(a - b).n for a, b in zip(q1, q_obs)]) / 4
    return pd.Series(((i_obs / i0) * (1 + BASELINE_GROWTH) ** years_left - 1) * 100, index=df.index)


def with_hpa(df: pd.DataFrame, hpa: pd.Series | float) -> pd.DataFrame:
    d = df.copy()
    d["hpa_24m"] = hpa
    d["mtm_ltv"] = d["ltv"] / (1 + d["hpa_24m"] / 100)
    c = pd.cut(d["mtm_ltv"], [0, 80, 100, 1000], labels=["<=80", "80-100", ">100"]).astype(object)
    d["mtm_b"] = c.where(c.notna(), "missing").astype(str)
    return d


def shift_to(p: np.ndarray, target: float) -> float:
    """Intercept shift (log-odds) so that mean(p) == target."""
    lo, hi = -5.0, 5.0
    logit = np.log(p / (1 - p))
    for _ in range(100):
        mid = (lo + hi) / 2
        mean = (1 / (1 + np.exp(-(logit + mid)))).mean()
        lo, hi = (mid, hi) if mean < target else (lo, mid)
    return (lo + hi) / 2


def apply_shift(p: np.ndarray, s: float) -> np.ndarray:
    return 1 / (1 + np.exp(-(np.log(p / (1 - p)) + s)))


def main() -> None:
    hpi = m.load_hpi()
    train = pd.concat([m.sample(y, hpi) for y in m.TRAIN], ignore_index=True)
    fit = smf.logit(m.FORMULAS["B_macro"], data=train).fit(disp=0, maxiter=200)

    # --- all 2024 loans (complete window or not), same filters as model.sample except the window
    raw = pd.read_csv(m.PROC / f"loans_{m.RECENT}.csv.gz", low_memory=False)
    raw = raw[~raw["harp"] & raw["default_24m"].notna()]
    d24 = m.add_features(raw, hpi)
    d24 = d24[d24["fico"].notna() & d24["ltv"].notna() & d24["orig_rate"].notna() & d24["state"].isin(hpi.index.get_level_values(0))]
    d24 = d24.reset_index(drop=True)

    # 1. Recalibration on the complete-window subset (realized house prices)
    comp = d24[d24["complete_window"]]
    p_comp = fit.predict(comp).values
    k, n = int(comp["default_24m"].sum()), len(comp)
    obs = k / n
    ci = (beta.ppf(0.025, k, n - k + 1), beta.ppf(0.975, k + 1, n - k))  # Clopper-Pearson
    shifts = {"central": shift_to(p_comp, obs), "low": shift_to(p_comp, ci[0]), "high": shift_to(p_comp, ci[1])}
    calib = pd.DataFrame({"loans": [n], "defaults": [k], "observed_rate": [obs], "ci95_low": [ci[0]], "ci95_high": [ci[1]],
                          "raw_model_rate": [p_comp.mean()], "intercept_shift_logodds": [shifts["central"]]})

    # 2-4. Scenarios on the full 2024 book
    base_hpa = hpa_baseline(d24, hpi)
    rows, scored = [], {}
    for name, shock in SCENARIOS.items():
        d = with_hpa(d24, base_hpa if shock is None else shock)
        p_raw = fit.predict(d).values
        p = {b: apply_shift(p_raw, s) for b, s in shifts.items()}
        scored[name] = pd.Series(p["central"], index=d.index)
        upb = d["orig_upb"].values
        rows.append({"scenario": name, "mean_hpa_24m_%": d["hpa_24m"].mean(),
                     "share_mtm_ltv_over_100": (d["mtm_ltv"] > 100).mean(),
                     "pd_24m": p["central"].mean(), "pd_low": p["low"].mean(), "pd_high": p["high"].mean(),
                     "expected_defaults_per_10k_loans": p["central"].mean() * 1e4,
                     "upb_weighted_pd": np.average(p["central"], weights=upb)})
    scen = pd.DataFrame(rows)
    scen["multiple_of_baseline"] = scen["pd_24m"] / scen.loc[0, "pd_24m"]

    # 3. Decomposition: 2024 borrowers in the 2017 house-price environment
    hpa17 = m.sample(m.OOT, hpi)["hpa_24m"].mean()
    p_mix = apply_shift(fit.predict(with_hpa(d24, hpa17)).values, shifts["central"]).mean()
    decomp = pd.DataFrame({
        "item": ["2017 observed default rate", "2024 borrowers, 2017 house prices (+%.1f%%)" % hpa17, "2024 borrowers, baseline house prices"],
        "pd_24m": [m.sample(m.OOT, hpi)["default_24m"].mean(), p_mix, scen.loc[0, "pd_24m"]]})

    # Segments (baseline vs severe)
    seg = d24[["fico_b", "ltv_b", "dti_b", "ftb", "purpose", "occ", "state", "orig_upb"]].copy()
    seg["pd_base"] = scored["baseline"]; seg["pd_severe"] = scored["Fed severely adverse: house prices -30%"]
    tabs = []
    for g in ["fico_b", "ltv_b", "dti_b", "ftb", "purpose", "occ"]:
        t = seg.groupby(g).agg(loans=("pd_base", "size"), pd_base=("pd_base", "mean"), pd_severe=("pd_severe", "mean"))
        t.index = [f"{g}={i}" for i in t.index]; tabs.append(t)
    seg_tab = pd.concat(tabs)
    seg_tab["share_of_book"] = seg_tab["loans"] / len(seg)
    grid = seg.pivot_table(index="fico_b", columns="ltv_b", values="pd_base", aggfunc="mean")
    grid_n = seg.pivot_table(index="fico_b", columns="ltv_b", values="pd_base", aggfunc="size")
    states = seg.groupby("state").agg(loans=("pd_base", "size"), pd_base=("pd_base", "mean"), pd_severe=("pd_severe", "mean"))
    states = states[states["loans"] >= 300].sort_values("pd_base", ascending=False)
    # Concentration: share of expected defaults in the riskiest 10% / 20% of loans
    s = seg["pd_base"].sort_values(ascending=False)
    conc = pd.Series({"riskiest_10pct_share_of_expected_defaults": s.head(len(s) // 10).sum() / s.sum(),
                      "riskiest_20pct_share_of_expected_defaults": s.head(len(s) // 5).sum() / s.sum()})
    # Early-warning check: model ranking vs delinquencies observed so far on incomplete loans
    inc = d24[~d24["complete_window"]]
    early = pd.Series({"incomplete_loans": len(inc), "defaults_observed_so_far": int(inc["default_24m"].sum()),
                       "auc_vs_defaults_so_far": m.auc(inc["default_24m"].astype(int).values, scored["baseline"][inc.index].values)})

    out = m.OUT
    calib.to_csv(out / "proj_recalibration.csv", index=False, float_format="%.5f")
    scen.to_csv(out / "proj_scenarios.csv", index=False, float_format="%.5f")
    decomp.to_csv(out / "proj_decomposition.csv", index=False, float_format="%.5f")
    seg_tab.to_csv(out / "proj_segments.csv", float_format="%.5f")
    grid.round(5).to_csv(out / "proj_pd_grid_fico_ltv.csv"); grid_n.to_csv(out / "proj_n_grid_fico_ltv.csv")
    states.to_csv(out / "proj_states.csv", float_format="%.5f")
    pd.concat([conc, early]).to_csv(out / "proj_concentration_earlywarning.csv", header=["value"], float_format="%.4f")

    # Chart: PD by scenario with uncertainty band
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    y = scen["pd_24m"] * 100
    err = np.vstack([y - scen["pd_low"] * 100, scen["pd_high"] * 100 - y])
    ax.bar(range(len(scen)), y, color=["#2a6f97", "#e09f3e", "#c44536"], yerr=err, capsize=5)
    for i, v in enumerate(y):
        ax.text(i, v + err[1][i] + 0.3, f"{v:.1f}%", ha="center", fontsize=9)
    ax.set_xticks(range(len(scen)), ["Baseline", "House prices\n−10%", "Fed severely adverse\nhouse prices −30%"])
    ax.set_ylabel("24-month default rate (%)")
    ax.set_title("2024 mortgage vintage: projected default rate by scenario\n(house-price channel only: lower bound under the Fed scenario)", fontsize=9.5)
    fig.tight_layout(); fig.savefig(out / "proj_scenarios.png", dpi=200)

    for t in (calib, scen, decomp):
        print(t.round(4).to_string(index=False))
    print(seg_tab.round(4).to_string()); print((grid * 100).round(2)); print(grid_n)
    print(states.head(8).round(4)); print(states.tail(3).round(4)); print(pd.concat([conc, early]).round(4))


if __name__ == "__main__":
    main()
