"""Load Freddie Mac Single-Family Loan-Level Dataset sample files and build the target.

Raw files (not redistributed, see Freddie Mac terms): data/raw/freddie/sample_YYYY/
    sample_orig_YYYY.txt  one row per loan, 31 pipe-separated fields
    sample_perf_YYYY.txt  one row per loan x month, 35 pipe-separated fields
Field positions follow the File Layout of July 2026 (file_layout_july_2026.xlsx).

Target (industry-standard "D90 within 24 months"):
    default_24m = 1 if, at a loan age <= 24 months, the loan is 90+ days delinquent
                  (status >= 03), becomes REO (status "RA"), or terminates with a
                  credit event (zero balance code 02, 03, 09 or 15).
Loans prepaid before month 24 without a credit event count as non-default.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "freddie"
PROC = ROOT / "data" / "processed"

ORIG_COLS = [
    "fico", "first_pay_date", "first_time_buyer", "maturity_date", "msa", "mi_pct",
    "n_units", "occupancy", "cltv", "dti", "orig_upb", "ltv", "orig_rate", "channel",
    "prepay_penalty", "amort_type", "state", "property_type", "postal_code", "loan_id",
    "loan_purpose", "orig_term", "n_borrowers", "seller", "super_conforming",
    "pre_harp_id", "special_program", "harp", "valuation_method", "interest_only",
    "vantage4",
]
# "Not available" codes from the User Guide
NA_CODES = {
    "fico": [9999], "mi_pct": [999], "n_units": [99], "cltv": [999], "dti": [999],
    "ltv": [999], "n_borrowers": [99], "vantage4": [9999],
}
NA_ALPHA = {"first_time_buyer": "9", "occupancy": "9", "channel": "9", "property_type": "99", "loan_purpose": "9"}

# Performance file: 0-based positions of the fields we need
PERF_USE = {0: "loan_id", 1: "period", 3: "dlq_status", 4: "loan_age", 8: "zero_bal_code"}
CREDIT_EVENT_ZBC = {"02", "03", "09", "15"}
HORIZON = 24


def load_orig(year: int) -> pd.DataFrame:
    f = RAW / f"sample_{year}" / f"sample_orig_{year}.txt"
    df = pd.read_csv(f, sep="|", header=None, names=ORIG_COLS, dtype=str, keep_default_na=False)
    num = ["fico", "mi_pct", "n_units", "cltv", "dti", "orig_upb", "ltv", "orig_rate", "orig_term", "n_borrowers", "vantage4"]
    for c in num:
        df[c] = pd.to_numeric(df[c].replace("", np.nan), errors="coerce")
        df.loc[df[c].isin(NA_CODES.get(c, [])), c] = np.nan
    for c, code in NA_ALPHA.items():
        df[c] = df[c].replace({code: np.nan, "": np.nan})
    df["harp"] = df["harp"].eq("Y")
    df["vintage"] = year
    df["first_pay_date"] = pd.to_datetime(df["first_pay_date"], format="%Y%m", errors="coerce")
    return df


def build_target(year: int, chunksize: int = 2_000_000) -> tuple[pd.DataFrame, pd.Timestamp]:
    """One row per loan (default_24m, prepaid_24m, months_observed capped at 24) + performance cutoff."""
    f = RAW / f"sample_{year}" / f"sample_perf_{year}.txt"
    parts, cutoff = [], None
    reader = pd.read_csv(
        f, sep="|", header=None, usecols=list(PERF_USE), dtype=str,
        keep_default_na=False, chunksize=chunksize,
    )
    for ch in reader:
        ch = ch.rename(columns=PERF_USE)
        ch["loan_age"] = pd.to_numeric(ch["loan_age"], errors="coerce")
        m = ch["period"].max()
        cutoff = m if cutoff is None else max(cutoff, m)
        ch = ch[ch["loan_age"] <= HORIZON]
        dlq_num = pd.to_numeric(ch["dlq_status"], errors="coerce")
        ch["event"] = (dlq_num >= 3) | ch["dlq_status"].eq("RA") | ch["zero_bal_code"].isin(CREDIT_EVENT_ZBC)
        ch["prepaid"] = ch["zero_bal_code"].eq("01")
        parts.append(ch.groupby("loan_id").agg(
            default_24m=("event", "max"), prepaid_24m=("prepaid", "max"), months_observed=("loan_age", "max")))
    t = pd.concat(parts).groupby(level=0).agg(
        default_24m=("default_24m", "max"), prepaid_24m=("prepaid_24m", "max"), months_observed=("months_observed", "max"))
    t["default_24m"] = t["default_24m"].astype(int)
    t["prepaid_24m"] = t["prepaid_24m"] & t["default_24m"].eq(0)
    return t.reset_index(), pd.to_datetime(cutoff, format="%Y%m")


def build(year: int) -> pd.DataFrame:
    orig = load_orig(year)
    tgt, cutoff = build_target(year)
    df = orig.merge(tgt, on="loan_id", how="left", validate="one_to_one")
    # Complete 24-month window = the loan COULD have been observed up to age 24
    # before the performance cutoff (loan age 24 is reached 23 months after the
    # first payment date). Using "observed to 24 OR terminated earlier" instead
    # would over-represent early defaults/prepayments in recent vintages
    # (censoring bias).
    df["complete_window"] = (
        df["default_24m"].notna()
        & (df["first_pay_date"] + pd.DateOffset(months=HORIZON - 1) <= cutoff)
    )
    df["perf_cutoff"] = cutoff
    PROC.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROC / f"loans_{year}.csv.gz", index=False)
    return df


def summary(df: pd.DataFrame) -> pd.Series:
    full = df[df["complete_window"]]
    return pd.Series({
        "perf_cutoff": df["perf_cutoff"].iloc[0].strftime("%Y-%m"),
        "loans": len(df),
        "with_performance": int(df["default_24m"].notna().sum()),
        "complete_24m_window": len(full),
        "defaults_24m": int(full["default_24m"].sum()),
        "default_rate_24m": full["default_24m"].mean(),
        "prepaid_24m_rate": full["prepaid_24m"].mean(),
        "harp_share": df["harp"].mean(),
        "fico_missing": df["fico"].isna().mean(),
        "dti_missing": df["dti"].isna().mean(),
        "median_fico": df["fico"].median(),
        "median_ltv": df["ltv"].median(),
        "median_dti": df["dti"].median(),
        "median_rate": df["orig_rate"].median(),
    })


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("years", nargs="*", type=int, default=[2007, 2012, 2017, 2024])
    years = p.parse_args().years
    out = {}
    for y in years:
        print(f"building {y} ...", flush=True)
        out[y] = summary(build(y))
    res = pd.DataFrame(out)
    res_dir = Path(__file__).resolve().parents[1] / "results"
    res_dir.mkdir(exist_ok=True)
    res.to_csv(res_dir / "data_summary.csv")
    print(res.round(4).to_string())
