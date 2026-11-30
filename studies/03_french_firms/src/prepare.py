"""Study 03: slim copies of the two big parquet files, as compressed CSV.

Keeps only what the model needs, so the rest of the study runs on plain CSV:
  ratios  : company accounts (types C = full, S = simplified; consolidated K
            dropped to avoid counting groups twice), closing years 2016-2025
  sirene  : sector, creation date, size band, legal form, status, for the
            companies present in the ratios file only

Input : data/raw/fr/ratios_inpi_bce.parquet, data/raw/fr/StockUniteLegale.parquet
Output: data/processed/fr/ratios.csv.gz, data/processed/fr/sirene.csv.gz

Usage: uv run python studies/03_french_firms/src/prepare.py
"""
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[3]
RAW, OUT = ROOT / "data" / "raw" / "fr", ROOT / "data" / "processed" / "fr"
SIRENE_COLS = ["siren", "dateCreationUniteLegale", "trancheEffectifsUniteLegale", "categorieEntreprise",
               "etatAdministratifUniteLegale", "dateDebut", "categorieJuridiqueUniteLegale",
               "activitePrincipaleUniteLegale", "nomenclatureActivitePrincipaleUniteLegale",
               "caractereEmployeurUniteLegale"]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    r = pq.read_table(RAW / "ratios_inpi_bce.parquet").to_pandas()
    print(f"ratios: {len(r):,} rows")
    r["date_cloture_exercice"] = pd.to_datetime(r["date_cloture_exercice"], errors="coerce")
    r["year"] = r["date_cloture_exercice"].dt.year
    print(r.groupby(["year", "type_bilan"]).size().unstack(fill_value=0).loc[2014:2026])
    print(r["confidentiality"].value_counts(dropna=False))
    r = r[r["type_bilan"].isin(["C", "S"]) & r["year"].between(2016, 2025)]
    r["siren"] = r["siren"].astype(str).str.zfill(9)
    r.to_csv(OUT / "ratios.csv.gz", index=False)
    print(f"ratios kept: {len(r):,} rows, {r['siren'].nunique():,} companies")

    keep = set(r["siren"])
    s = pq.read_table(RAW / "StockUniteLegale.parquet", columns=SIRENE_COLS).to_pandas()
    s = s[s["siren"].isin(keep)]
    s.to_csv(OUT / "sirene.csv.gz", index=False)
    print(f"sirene kept: {len(s):,} companies")
    for f in ("ratios.csv.gz", "sirene.csv.gz"):
        print(f"  {f}: {(OUT / f).stat().st_size / 1e6:,.0f} MB")


if __name__ == "__main__":
    main()
