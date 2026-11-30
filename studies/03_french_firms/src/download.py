"""Study 03: download the open data on French companies.

Three public sources, no account needed:
  ratios   Financial ratios per company and closing date, computed by the French
           administration (DGE, "Signaux faibles" project) from the annual accounts
           filed at the INPI. data.economie.gouv.fr, dataset ratios_inpi_bce.
  bodacc   Insolvency proceedings (procédures collectives: safeguard, receivership,
           liquidation) published in the BODACC. bodacc-datadila.opendatasoft.com,
           dataset annonces-commerciales, one file per year.
  sirene   INSEE company register (legal units): sector, creation date, size band,
           legal form, status. data.gouv.fr, "Base Sirene", StockUniteLegale.

Files go to data/raw/fr/ (excluded from git). After each download the script
prints the columns and first rows, so we can check the structure before modelling.

Usage (from the repo root):
    uv run python studies/03_french_firms/src/download.py ratios
    uv run python studies/03_french_firms/src/download.py bodacc --years 2018-2026
    uv run python studies/03_french_firms/src/download.py sirene
    uv run python studies/03_french_firms/src/download.py all
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "fr"
UA = {"User-Agent": "decision-lab study 03 (research, github.com/max1m3c/decision-lab)"}

RATIOS_BASE = "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/ratios_inpi_bce/exports/"
BODACC_BASE = "https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/exports/csv"
SIRENE_DATASET = "https://www.data.gouv.fr/api/1/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/"


class DownloadError(Exception):
    pass


def fetch(url: str, dest: Path, retries: int = 5) -> Path:
    """Stream a URL to disk. On HTTP 429 (rate limit) wait as asked by the server, or longer each time."""
    import urllib.error

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        print(f"  {dest.name}: already downloaded, skipped")
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
                done, t0 = 0, time.time()
                while chunk := r.read(1 << 20):
                    f.write(chunk)
                    done += len(chunk)
                    print(f"\r  {dest.name}: {done / 1e6:,.1f} MB ({time.time() - t0:,.0f}s)", end="", flush=True)
            print()
            tmp.rename(dest)
            return dest
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After") or 0) or 60 * attempt
            print(f"\n  attempt {attempt}: HTTP {e.code}, waiting {wait}s")
            time.sleep(wait)
        except Exception as e:  # network hiccup
            print(f"\n  attempt {attempt} failed: {e}")
            time.sleep(10 * attempt)
    raise DownloadError(f"{url}\n  -> download it by hand in a browser and save it as {dest}")


def peek(path: Path) -> None:
    """Print columns, a few rows and the row count (cheap for parquet)."""
    import pandas as pd

    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        meta = pq.ParquetFile(path)
        print(f"  rows: {meta.metadata.num_rows:,}")
        df = next(meta.iter_batches(batch_size=5)).to_pandas()
    else:
        df = pd.read_csv(path, sep=";", nrows=5, dtype=str)
        with open(path, "rb") as f:
            print(f"  rows: {sum(1 for _ in f) - 1:,}")
    print(f"  columns ({len(df.columns)}): {list(df.columns)}")
    with pd.option_context("display.max_columns", 50, "display.width", 200, "display.max_colwidth", 60):
        print(df.head(3).T)


def get_ratios() -> None:
    print("Financial ratios (INPI accounts, DGE/BCE)")
    for fmt in ("parquet", "csv"):
        dest = RAW / f"ratios_inpi_bce.{fmt}"
        url = RATIOS_BASE + fmt + ("?delimiter=%3B" if fmt == "csv" else "")
        if fmt == "csv" and (RAW / "ratios_inpi_bce.parquet").exists():
            return
        try:
            fetch(url, dest, retries=2)
            peek(dest)
            return
        except DownloadError:
            print(f"  {fmt} export not available, trying the next format")
    raise DownloadError("ratios: open data.economie.gouv.fr, dataset ratios_inpi_bce, Export, save in data/raw/fr/")


def get_bodacc(years: list[int]) -> None:
    print("BODACC insolvency proceedings (procédures collectives)")
    for y in years:
        where = f'familleavis="collective" AND dateparution>=date\'{y}-01-01\' AND dateparution<date\'{y + 1}-01-01\''
        url = BODACC_BASE + "?" + urllib.parse.urlencode({"where": where, "delimiter": ";"})
        dest = RAW / "bodacc" / f"bodacc_collectives_{y}.csv"
        fetch(url, dest)
        time.sleep(20)  # stay under the portal's rate limit for anonymous users
    peek(RAW / "bodacc" / f"bodacc_collectives_{years[-1]}.csv")


def get_sirene() -> None:
    print("SIRENE legal units (INSEE)")
    with urllib.request.urlopen(urllib.request.Request(SIRENE_DATASET, headers=UA), timeout=60) as r:
        meta = json.load(r)
    res = [x for x in meta["resources"] if "UniteLegale" in x["title"] and "Historique" not in x["title"]]
    pick = next((x for x in res if x["format"].lower() == "parquet"), None) or next(
        (x for x in res if x["format"].lower() in ("zip", "csv")), None)
    if pick is None:
        raise DownloadError("StockUniteLegale not found on data.gouv.fr; download it by hand into data/raw/fr/")
    print(f"  resource: {pick['title']} ({pick['format']})")
    dest = RAW / ("StockUniteLegale.parquet" if pick["format"].lower() == "parquet" else Path(pick["url"]).name)
    fetch(pick["url"], dest)
    if dest.suffix == ".parquet":
        peek(dest)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("source", choices=["ratios", "bodacc", "sirene", "all"])
    p.add_argument("--years", default="2018-2026", help="BODACC years, e.g. 2018-2026")
    a = p.parse_args()
    y0, y1 = map(int, a.years.split("-"))
    years = list(range(y0, y1 + 1))
    steps = {"ratios": get_ratios, "bodacc": lambda: get_bodacc(years), "sirene": get_sirene}
    failed = []
    for name, step in steps.items():  # one failure does not stop the others
        if a.source in (name, "all"):
            try:
                step()
            except DownloadError as e:
                print(f"  FAILED: {e}")
                failed.append(name)
    if failed:
        sys.exit(f"Not downloaded: {', '.join(failed)}. Re-run later: finished files are skipped.")


if __name__ == "__main__":
    main()
