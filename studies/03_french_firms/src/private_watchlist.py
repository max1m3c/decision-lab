"""PRIVATE: print the large companies with the highest projected insolvency risk, with names.

Reads data/private/watchlist_large_companies.csv (written by model_scoring.py) and adds
company names from the SIRENE file. Output stays on this computer (data/private/ is
excluded from git). Do not publish or share it: a model error could harm real companies.

Usage: uv run python studies/03_french_firms/src/private_watchlist.py [N]
"""
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[3]
n = int(sys.argv[1]) if len(sys.argv) > 1 else 25
w = pd.read_csv(ROOT / "data" / "private" / "watchlist_large_companies.csv", dtype={"siren": str})
names = pq.read_table(ROOT / "data" / "raw" / "fr" / "StockUniteLegale.parquet",
                      columns=["siren", "denominationUniteLegale", "sigleUniteLegale", "etatAdministratifUniteLegale"]).to_pandas()
w = w.merge(names[names["siren"].isin(set(w["siren"]))], on="siren", how="left")
ops = pd.read_csv(ROOT / "data" / "processed" / "fr" / "bodacc_pcl.csv.gz", dtype=str,
                  usecols=["siren", "famille", "type_annonce", "date_jugement", "nature"])
ops = ops[(ops["famille"] == "Jugement d'ouverture") & (ops["type_annonce"] == "creation") & (ops["date_jugement"] >= "2026-01-01")]
w = w.merge(ops.drop_duplicates("siren")[["siren", "date_jugement", "nature"]], on="siren", how="left")
w["sales_m_eur"] = (w["chiffre_d_affaires"] / 1e6).round(0)
w["risk_%"] = (w["pd"] * 100).round(1)
w.to_csv(ROOT / "data" / "private" / "watchlist_with_names.csv", index=False)
cols = ["denominationUniteLegale", "siren", "risk_%", "sales_m_eur", "sector", "months_since_accounts",
        "net_loss", "etatAdministratifUniteLegale", "date_jugement", "nature"]
with pd.option_context("display.width", 250, "display.max_colwidth", 45):
    print(w[cols].head(n).to_string(index=False))
print(f"\n{w['date_jugement'].notna().sum()} of the {len(w)} listed companies already had proceedings opened in 2026.")
