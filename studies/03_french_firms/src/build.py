"""Study 03: one row per company and set of annual accounts, with the target.

Target: insolvency proceedings (opening of safeguard, receivership or
liquidation, published in the BODACC) between 6 and 18 months after the
closing date of the accounts. Accounts are filed and published several months
after closing, so the first 6 months are left out: a lender could not have
used these accounts before then.

Exclusions:
- accounts of companies already in proceedings: an opening judgment in the
  24 months before the window starts;
- consolidated group accounts (dropped in prepare.py).

Features come only from the accounts and from stable SIRENE fields (sector,
creation date, legal form). SIRENE size band and status are NOT used: they are
current values and may reflect the insolvency itself (information from the future).

Input : data/processed/fr/ratios_by_year/*.csv.gz (or ratios.csv.gz), sirene.csv.gz, bodacc_pcl.csv.gz
Output: data/processed/fr/panel.csv.gz

Usage: uv run python studies/03_french_firms/src/build.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PROC = ROOT / "data" / "processed" / "fr"
GAP, WINDOW, LOOKBACK = 6, 12, 24  # months
BODACC_END = None  # set from the data: last publication date

RATIOS = ["taux_d_endettement", "ratio_de_liquidite", "ratio_de_vetuste", "autonomie_financiere",
          "poids_bfr_exploitation_sur_ca_jours", "couverture_des_interets", "caf_sur_ca",
          "capacite_de_remboursement", "marge_ebe", "resultat_courant_avant_impots_sur_ca",
          "rotation_des_stocks_jours", "credit_clients_jours", "credit_fournisseurs_jours"]

# NAF rev.2 division (2 digits) -> section letter
SECTIONS = [(1, 3, "A"), (5, 9, "B"), (10, 33, "C"), (35, 35, "D"), (36, 39, "E"), (41, 43, "F"),
            (45, 47, "G"), (49, 53, "H"), (55, 56, "I"), (58, 63, "J"), (64, 66, "K"), (68, 68, "L"),
            (69, 75, "M"), (77, 82, "N"), (84, 84, "O"), (85, 85, "P"), (86, 88, "Q"), (90, 93, "R"),
            (94, 96, "S"), (97, 98, "T"), (99, 99, "U")]


def naf_section(code: pd.Series) -> pd.Series:
    div = pd.to_numeric(code.str[:2], errors="coerce")
    out = pd.Series("unknown", index=code.index)
    for lo, hi, letter in SECTIONS:
        out[div.between(lo, hi)] = letter
    return out


def load_ratios() -> pd.DataFrame:
    files = sorted((PROC / "ratios_by_year").glob("ratios_*.csv.gz")) or [PROC / "ratios.csv.gz"]
    cols = ["siren", "date_cloture_exercice", "chiffre_d_affaires", "ebe", "resultat_net", "type_bilan",
            "confidentiality"] + RATIOS
    num = {c: "float32" for c in RATIOS + ["chiffre_d_affaires", "ebe", "resultat_net"]}
    r = pd.concat([pd.read_csv(f, usecols=cols, dtype={"siren": str, **num}) for f in files], ignore_index=True)
    r["siren"] = r["siren"].str.zfill(9)
    r["closing"] = pd.to_datetime(r["date_cloture_exercice"], errors="coerce")
    r = r.dropna(subset=["closing"])
    # several filings for the same closing date: keep the full balance sheet (C) if present
    r = r.sort_values(["siren", "closing", "type_bilan"]).drop_duplicates(["siren", "closing"], keep="first")
    return r


def load_openings() -> tuple[pd.DataFrame, pd.Timestamp]:
    b = pd.read_csv(PROC / "bodacc_pcl.csv.gz", dtype=str)
    end = pd.to_datetime(b["date_parution"]).max()
    b = b[(b["famille"] == "Jugement d'ouverture") & (b["type_annonce"] == "creation") & b["siren"].notna()]
    b["date"] = pd.to_datetime(b["date_jugement"], errors="coerce").fillna(pd.to_datetime(b["date_parution"]))
    b["procedure"] = np.select(
        [b["nature"].str.contains("liquidation", case=False), b["nature"].str.contains("redressement", case=False),
         b["nature"].str.contains("sauvegarde", case=False)], ["liquidation", "redressement", "sauvegarde"], "autre")
    return b[["siren", "date", "procedure"]].drop_duplicates(), end


def add_target(r: pd.DataFrame, ops: pd.DataFrame, end: pd.Timestamp) -> pd.DataFrame:
    """Next opening after the window start (merge_asof keeps memory low on 6.6M rows)."""
    r["w_start"] = r["closing"] + pd.DateOffset(months=GAP)
    r["w_end"] = r["w_start"] + pd.DateOffset(months=WINDOW)
    r["lb_start"] = r["w_start"] - pd.DateOffset(months=LOOKBACK)
    r = r.sort_values("w_start").reset_index(drop=True)
    ops = ops.sort_values("date")
    nxt = pd.merge_asof(r[["w_start", "siren"]], ops.rename(columns={"date": "next_open"}),
                        left_on="w_start", right_on="next_open", by="siren",
                        direction="forward", allow_exact_matches=False)
    prv = pd.merge_asof(r[["w_start", "siren"]], ops[["siren", "date"]].rename(columns={"date": "prev_open"}),
                        left_on="w_start", right_on="prev_open", by="siren", direction="backward")
    r["default_12m"] = (nxt["next_open"] <= r["w_end"]).astype(int)
    r["procedure"] = nxt["procedure"].where(r["default_12m"] == 1)
    r["already_in_proceedings"] = (prv["prev_open"] > r["lb_start"]).fillna(False)
    r["complete_window"] = r["w_end"] <= end
    return r


def add_features(r: pd.DataFrame, s: pd.DataFrame) -> pd.DataFrame:
    s = s[["siren", "dateCreationUniteLegale", "activitePrincipaleUniteLegale", "categorieJuridiqueUniteLegale"]]
    r = r.merge(s, on="siren", how="left")
    r["age_years"] = (r["closing"] - pd.to_datetime(r["dateCreationUniteLegale"], errors="coerce")).dt.days / 365.25
    r["sector"] = naf_section(r["activitePrincipaleUniteLegale"].fillna(""))
    cj = r["categorieJuridiqueUniteLegale"].fillna("")
    r["legal_form"] = np.select([cj.str.startswith("57"), cj.str.startswith("54"), cj.str.startswith("55"),
                                 cj.str.startswith("1")], ["SAS", "SARL", "SA", "individual"], "other")
    r["log_sales"] = np.log1p(r["chiffre_d_affaires"].clip(lower=0))
    r["no_sales"] = (r["chiffre_d_affaires"].fillna(0) <= 0).astype(int)
    r["net_loss"] = (r["resultat_net"] < 0).astype(int)
    r["negative_ebitda"] = (r["ebe"] < 0).astype(int)
    r["simplified"] = (r["type_bilan"] == "S").astype(int)
    r["confidential"] = r["confidentiality"].str.startswith("Partiellement").astype(int)
    # sales growth vs previous accounts of the same company (10 to 14 months earlier)
    r = r.sort_values(["siren", "closing"])
    prev = r.groupby("siren")[["closing", "chiffre_d_affaires"]].shift(1)
    gap = (r["closing"] - prev["closing"]).dt.days
    ok = gap.between(300, 430) & (prev["chiffre_d_affaires"] > 0)
    r["sales_growth"] = np.where(ok, r["chiffre_d_affaires"] / prev["chiffre_d_affaires"] - 1, np.nan)
    r["has_previous"] = ok.astype(int)
    return r


def main() -> None:
    r = load_ratios()
    ops, end = load_openings()
    print(f"accounts: {len(r):,}; opening judgments: {len(ops):,}; BODACC data until {end.date()}")
    r = add_target(r, ops, end)
    s = pd.read_csv(PROC / "sirene.csv.gz", dtype=str)
    r = add_features(r, s)
    r["cohort"] = r["closing"].dt.year
    keep = ["siren", "closing", "cohort", "default_12m", "procedure", "already_in_proceedings", "complete_window",
            "sector", "legal_form", "age_years", "log_sales", "no_sales", "net_loss", "negative_ebitda",
            "simplified", "confidential", "sales_growth", "has_previous", "chiffre_d_affaires"] + RATIOS
    r[keep].to_csv(PROC / "panel.csv.gz", index=False)
    use = r[~r["already_in_proceedings"] & r["complete_window"]]
    print(use.groupby("cohort").agg(accounts=("default_12m", "size"), defaults=("default_12m", "sum"),
                                    rate=("default_12m", "mean")).round(4))


if __name__ == "__main__":
    main()
