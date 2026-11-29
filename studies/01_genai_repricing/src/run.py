"""Run study 01: did markets reprice industries after ChatGPT's release?

Usage (from repo root):
    uv run python studies/01_genai_repricing/src/run.py
    uv run python studies/01_genai_repricing/src/run.py --synthetic   # offline test
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import event_study as es  # noqa: E402

STUDY = Path(__file__).resolve().parents[1]
OUT = STUDY / "results"
# Event day 0 = first trading day on/after the date.
EVENTS = {
    "chatgpt": "2022-11-30",  # public release of ChatGPT
    "gpt4": "2023-03-14",     # release of GPT-4
    "nvidia": "2023-05-25",   # first trading day after Nvidia's Q1 FY24 results (24 May, after close)
}
# Common estimation anchor: all normal-return models are estimated on
# [-250, -30] trading days before ChatGPT, so no event contaminates another.
EST_ANCHOR = EVENTS["chatgpt"]
# Pre-specified "AI tech" basket (equal-weighted), tested as ONE hypothesis
# to avoid cherry-picking among 49 industries.
TECH_BASKET = ["Chips", "Softw", "Hardw", "BusSv"]
WINDOWS = {"0_5": (0, 5), "0_20": (0, 20), "0_60": (0, 60)}


def plot_tech_basket(tb: pd.DataFrame, path: Path) -> None:
    """Tech basket CAR per event with 95% CI (SE recovered as CAR / t)."""
    labels = {"chatgpt": "ChatGPT\n30 Nov 2022", "gpt4": "GPT-4\n14 Mar 2023", "nvidia": "Nvidia results\n25 May 2023"}
    x = np.arange(len(tb))
    fig, ax = plt.subplots(figsize=(7, 4))
    for off, (w, name, col) in zip((-0.15, 0.15), (("0_5", "5 days", "#9bbcd4"), ("0_20", "20 days", "#2a6f97"))):
        car, se = tb[f"car_{w}"] * 100, (tb[f"car_{w}"] / tb[f"t_{w}"]).abs() * 100
        ax.errorbar(x + off, car, yerr=1.96 * se, fmt="o", color=col, capsize=4, label=name)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(x, [labels.get(e, e) for e in tb.index])
    ax.set_ylabel("Cumulative abnormal return (%)")
    ax.set_title("AI tech basket: no abnormal repricing around key GenAI events\n(95% confidence intervals)", fontsize=10)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def synthetic() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fake data with a known +8% shock on 'Softw' to check the pipeline."""
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2020-01-01", "2023-12-31")
    fac = pd.DataFrame(rng.normal(0, 0.01, (len(idx), 5)), idx, es.FACTORS)
    fac["RF"] = 0.0001
    inds = ["Softw", "BusSv", "Banks", "Food", "Oil"]
    betas = rng.uniform(0.6, 1.4, len(inds))
    rets = pd.DataFrame(
        {i: fac["RF"] + b * fac["Mkt-RF"] + rng.normal(0, 0.008, len(idx)) for i, b in zip(inds, betas)}
    )
    t0 = idx.searchsorted(pd.Timestamp(EVENTS["chatgpt"]))
    rets.iloc[t0 : t0 + 21, 0] += 0.08 / 21
    return rets, fac


def main(use_synthetic: bool) -> None:
    OUT.mkdir(exist_ok=True)
    if use_synthetic:
        rets, fac = synthetic()
    else:
        from data import load

        rets, fac = load("industries"), load("factors")
    rets = rets.loc["2019-01-01":]
    basket = [c for c in TECH_BASKET if c in rets.columns]
    if basket:
        rets["Tech4"] = rets[basket].mean(axis=1)
    fac = fac.loc["2019-01-01":]

    # 1. Placebo null (pseudo-events Jun 2020 - Jun 2022, each with its own
    #    estimation window). Same window length -> reused for every event.
    null = es.placebo(rets, fac, "2020-06-01", "2022-06-30", n=200, win=WINDOWS["0_20"])

    # 2. CARs for each event x window
    long_rows, per_event = [], {}
    for ev, date in EVENTS.items():
        tables = {k: es.car_table(rets, fac, date, win=w, est_date=EST_ANCHOR) for k, w in WINDOWS.items()}
        res = pd.concat({k: t[["car", "t"]] for k, t in tables.items()}, axis=1)
        res.columns = [f"{b}_{a}" for a, b in res.columns]
        res["beta_mkt"] = tables["0_20"]["beta_mkt"]
        res["placebo_p_0_20"] = es.placebo_pvalues(tables["0_20"]["car"], null)
        res = res.sort_values("car_0_20", ascending=False)
        res.index.name = "industry"
        res.to_csv(OUT / f"car_by_industry_{ev}.csv", float_format="%.4f")
        per_event[ev] = res
        long_rows.append(res.reset_index().assign(event=ev, event_date=date))

    # Long format (one row per industry x event): ready for panel regressions
    long = pd.concat(long_rows, ignore_index=True)
    cols = ["industry", "event", "event_date"] + [c for c in long.columns if c not in ("industry", "event", "event_date")]
    long[cols].to_csv(OUT / "car_long.csv", index=False, float_format="%.4f")

    # Summary: car_0_20 side by side + average across events
    wide = pd.DataFrame({ev: r["car_0_20"] for ev, r in per_event.items()})
    wide["mean_3_events"] = wide.mean(axis=1)
    wide.sort_values("mean_3_events", ascending=False).to_csv(OUT / "car_0_20_by_event.csv", float_format="%.4f")
    res = per_event["chatgpt"]

    # Multiple-testing check: with 49 industries, ~5% should be "significant"
    # at 5% by pure chance. Binomial test of the observed count vs that.
    from scipy.stats import binomtest
    mt = []
    for ev, r in per_event.items():
        p = r.drop(index="Tech4", errors="ignore")["placebo_p_0_20"].dropna()
        for a in (0.05, 0.10):
            k = int((p < a).sum())
            mt.append({"event": ev, "alpha": a, "n_tests": len(p), "n_significant": k,
                       "expected_by_chance": round(a * len(p), 1),
                       "binomial_p": binomtest(k, len(p), a, alternative="greater").pvalue})
    pd.DataFrame(mt).to_csv(OUT / "multiple_testing.csv", index=False, float_format="%.4f")
    if "Tech4" in rets.columns:
        pd.DataFrame({ev: r.loc["Tech4"] for ev, r in per_event.items()}).T.to_csv(
            OUT / "tech_basket.csv", index_label="event", float_format="%.4f")
        plot_tech_basket(pd.read_csv(OUT / "tech_basket.csv", index_col="event"), OUT / "tech_basket_ci.png")

    # 3. Optional step 2: cross-sectional test on an AI-exposure score you document
    exp_file = STUDY / "exposure.csv"
    if exp_file.exists():
        expo = pd.read_csv(exp_file, index_col="industry")["exposure"]
        fit = es.cross_section(tables["0_20"]["car"], expo)
        (OUT / "cross_section.txt").write_text(fit.summary().as_text())

    # 4. Charts: top / bottom 10 industries for each event
    for ev, r in per_event.items():
        sr = r["car_0_20"].dropna()
        sr = pd.concat([sr.head(10), sr.tail(10)])
        sr = sr[~sr.index.duplicated()]
        fig, ax = plt.subplots(figsize=(7, 6))
        ax.barh(sr.index[::-1], sr.values[::-1] * 100, color=np.where(sr.values[::-1] > 0, "#2a6f97", "#c44536"))
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlabel(f"Cumulative abnormal return, 20 trading days after {EVENTS[ev]} (%)")
        ax.set_title(f"Industry repricing around event: {ev}")
        fig.tight_layout()
        fig.savefig(OUT / f"car_top_bottom_{ev}.png", dpi=200)
        plt.close(fig)
    res = wide.sort_values("mean_3_events", ascending=False)
    print(res.head(10).round(4).to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--synthetic", action="store_true")
    main(p.parse_args().synthetic)
