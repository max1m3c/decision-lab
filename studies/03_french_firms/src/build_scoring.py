"""Study 03, version 2: score every company at fixed dates, including companies
that have stopped filing accounts.

Version 1 (build.py) followed each set of accounts. Companies that stop filing
before they fail were therefore invisible. Here the unit is a company on a
scoring date T, as a bank would see its portfolio:
  - latest accounts available on T (closed at least 6 months before T, at most 4 years);
  - months since those accounts closed, number of filings in the last 4 years,
    and a flag when the expected yearly accounts are missing;
  - target: insolvency proceedings opened in the 12 months after T.
Excluded: companies already in proceedings in the 24 months before T, and
companies recorded as ceased in SIRENE before T.

Scoring dates: 1 July 2018 ... 1 July 2025 (outcome observed), plus the
projection date 1 January 2026. The open accounts file lags by about a year, so a
later date would wrongly show most companies as late filers; outcomes for 2026
are only partly observed so far.

Output: data/processed/fr/scoring_panel.csv.gz
Usage: uv run python studies/03_french_firms/src/build_scoring.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from build import PROC, RATIOS, load_openings, load_ratios, naf_section  # noqa: E402

DATES = [f"{y}-07-01" for y in range(2018, 2026)] + ["2026-01-01"]


def latest_accounts(r: pd.DataFrame, T: pd.Timestamp) -> pd.DataFrame:
    avail = r[(r["closing"] <= T - pd.DateOffset(months=6)) & (r["closing"] > T - pd.DateOffset(months=54))]
    n = avail.groupby("siren").size().rename("filings_4y")
    last = avail.drop_duplicates("siren", keep="last").set_index("siren")
    prev = avail[~avail.index.isin(avail.drop_duplicates("siren", keep="last").index)]
    prev = prev.drop_duplicates("siren", keep="last").set_index("siren")[["closing", "chiffre_d_affaires"]]
    last = last.join(n).join(prev.add_prefix("prev_"))
    last["months_since_accounts"] = (T - last["closing"]).dt.days / 30.44
    last["missing_latest"] = (last["months_since_accounts"] > 21).astype(int)  # yearly accounts not seen
    gap = (last["closing"] - last["prev_closing"]).dt.days
    ok = gap.between(300, 430) & (last["prev_chiffre_d_affaires"] > 0)
    last["sales_growth"] = np.where(ok, last["chiffre_d_affaires"] / last["prev_chiffre_d_affaires"] - 1, np.nan)
    last["has_previous"] = ok.astype(int)
    return last.reset_index()


def main() -> None:
    r = load_ratios().sort_values(["siren", "closing"]).reset_index(drop=True)
    ops, end = load_openings()
    ops = ops.sort_values("date")
    s = pd.read_csv(PROC / "sirene.csv.gz", dtype=str)
    s["ceased_on"] = pd.to_datetime(s["dateDebut"], errors="coerce").where(s["etatAdministratifUniteLegale"] == "C")
    s["created"] = pd.to_datetime(s["dateCreationUniteLegale"], errors="coerce")
    s["sector"] = naf_section(s["activitePrincipaleUniteLegale"].fillna(""))
    cj = s["categorieJuridiqueUniteLegale"].fillna("")
    s["legal_form"] = np.select([cj.str.startswith("57"), cj.str.startswith("54"), cj.str.startswith("55"),
                                 cj.str.startswith("1")], ["SAS", "SARL", "SA", "individual"], "other")
    s = s.set_index("siren")[["ceased_on", "created", "sector", "legal_form"]]

    out = []
    for d in DATES:
        T = pd.Timestamp(d)
        p = latest_accounts(r, T).join(s, on="siren")
        p = p[~(p["ceased_on"] <= T)]
        before = ops[(ops["date"] > T - pd.DateOffset(months=24)) & (ops["date"] <= T)]["siren"]
        p = p[~p["siren"].isin(set(before))]
        after = ops[(ops["date"] > T) & (ops["date"] <= T + pd.DateOffset(months=12))]
        first = after.drop_duplicates("siren").set_index("siren")["procedure"]
        p["default_12m"] = p["siren"].isin(first.index).astype(int)
        p["procedure"] = p["siren"].map(first)
        p["score_date"] = T
        p["complete_window"] = T + pd.DateOffset(months=12) <= end
        p["age_years"] = (T - p["created"]).dt.days / 365.25
        p["log_sales"] = np.log1p(p["chiffre_d_affaires"].clip(lower=0))
        p["no_sales"] = (p["chiffre_d_affaires"].fillna(0) <= 0).astype(int)
        p["net_loss"] = (p["resultat_net"] < 0).astype(int)
        p["negative_ebitda"] = (p["ebe"] < 0).astype(int)
        p["simplified"] = (p["type_bilan"] == "S").astype(int)
        p["confidential"] = p["confidentiality"].str.startswith("Partiellement").astype(int)
        # coverage: share of all company openings in the window that the panel can see
        cov = after["siren"].nunique()
        print(f"{d}: {len(p):,} companies, {p['default_12m'].sum():,} defaults "
              f"({p['default_12m'].mean():.3%}); openings with SIREN in window: {cov:,}", flush=True)
        keep = ["siren", "score_date", "default_12m", "procedure", "complete_window", "sector", "legal_form",
                "age_years", "log_sales", "no_sales", "net_loss", "negative_ebitda", "simplified", "confidential",
                "sales_growth", "has_previous", "chiffre_d_affaires", "months_since_accounts", "missing_latest",
                "filings_4y"] + RATIOS
        out.append(p[keep])
    pd.concat(out).to_csv(PROC / "scoring_panel.csv.gz", index=False)


if __name__ == "__main__":
    main()
