"""Download the public macro-financial series used by the sector insolvency model.

Each series is saved as data/raw/macro/<name>.csv with two columns: date (first day of
the month) and value. Series that fail to download are reported and skipped; the model
uses whatever is present.

Why these series (see the study README for the references):
- business climate (INSEE): demand conditions faced by firms; Jacobson, Lindé and
  Roszbach (2013) find that firm-level models need such aggregate factors for the level of risk.
- 3-month Euribor and French 10-year yield (OECD via FRED): funding costs. Duffie, Saita and
  Wang (2007) find interest rates among the significant drivers of default intensities.
- France-Germany 10-year spread: sovereign stress, passed on to bank lending rates.
- unemployment (OECD via FRED): household demand and the business cycle (Bonfim, 2009).
- EU natural gas price (IMF via FRED): the 2021-2022 energy shock (Banque de France, 2023).
- VIX (CBOE via FRED): market stress and risk appetite, a proxy for the equity-market
  factor of Duffie et al. (2007) and the bond premium of Gilchrist and Zakrajšek (2012).

FRED's website may cut scripted downloads; with a free FRED API key in .env (FRED_API_KEY=...)
the script uses the official API instead.

Usage: uv run python studies/03_french_firms/src/macro_download.py
"""
from __future__ import annotations

import io
import json
import os
import ssl
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "macro"
START = "2016-01-01"

FRED = {
    "unemployment_fr": "LRHUTTTTFRM156S",
    "gas_price_eu": "PNGASEUUSDM",
    "yield_10y_fr": "IRLTLT01FRM156N",
    "yield_10y_de": "IRLTLT01DEM156N",
    "euribor_3m": "IR3TIB01EZM156N",
    "vix": "VIXCLS",
}
INSEE = {"business_climate_fr": "001565530"}
# optional, not used by default: cost of new bank loans to French companies (ECB MIR)
ECB = {"loan_rate_nfc_fr": ("MIR", "M.FR.B.A2I.AM.R.A.2240.EUR.N")}


def get(url: str) -> bytes:
    """Python first; if it times out or cannot check certificates (common with Python on macOS),
    fall back to the system curl, which uses the operating system's certificates."""
    try:
        ctx = None
        try:
            import certifi
            ctx = ssl.create_default_context(cafile=certifi.where())
        except ImportError:
            pass
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 (decision-lab research, public data)", "Accept": "*/*"})
        with urlopen(req, timeout=120, context=ctx) as r:
            return r.read()
    except Exception:
        out = subprocess.run(["curl", "-sSL", "--http1.1", "--retry", "2", "--max-time", "180", "-A", "Mozilla/5.0", url],
                             capture_output=True, check=True)
        return out.stdout


def fred_key() -> str | None:
    """Free key from https://fred.stlouisfed.org/docs/api/api_key.html, stored as FRED_API_KEY
    in the environment or in the repository's .env file (excluded from git)."""
    if os.environ.get("FRED_API_KEY"):
        return os.environ["FRED_API_KEY"]
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith("FRED_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"')
    return None


def fred(sid: str) -> pd.DataFrame:
    key = fred_key()
    if key:  # official API: stable, not affected by the website's anti-bot protection
        url = (f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={key}"
               f"&file_type=json&observation_start={START}&frequency=m&aggregation_method=avg")
        obs = json.loads(get(url))["observations"]
        return pd.DataFrame({"date": [o["date"] for o in obs], "value": [o["value"] for o in obs]})
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={START}&fq=Monthly&fam=avg"
    d = pd.read_csv(io.BytesIO(get(url)))
    d.columns = ["date", "value"]
    return d


def insee(idbank: str) -> pd.DataFrame:
    for url in (f"https://api.insee.fr/series/BDM/data/SERIES_BDM/{idbank}?startPeriod=2016-01",
                f"https://www.bdm.insee.fr/series/sdmx/data/SERIES_BDM/{idbank}?startPeriod=2016-01"):
        try:
            root = ET.fromstring(get(url))
            rows = [(o.get("TIME_PERIOD"), o.get("OBS_VALUE")) for o in root.iter() if o.tag.endswith("Obs")]
            if rows:
                d = pd.DataFrame(rows, columns=["date", "value"])
                d["date"] = d["date"] + "-01"
                return d
        except Exception as e:  # try the next address
            last = e
    raise RuntimeError(f"INSEE {idbank}: {last}")


def ecb(flow: str, key: str) -> pd.DataFrame:
    url = f"https://data-api.ecb.europa.eu/service/data/{flow}/{key}?format=csvdata&startPeriod=2016-01&detail=dataonly"
    d = pd.read_csv(io.BytesIO(get(url)))[["TIME_PERIOD", "OBS_VALUE"]]
    d.columns = ["date", "value"]
    d["date"] = d["date"] + "-01"
    return d


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(n, lambda s=s: fred(s)) for n, s in FRED.items()]
    jobs += [(n, lambda s=s: insee(s)) for n, s in INSEE.items()]
    jobs += [(n, lambda f=f, k=k: ecb(f, k)) for n, (f, k) in ECB.items()]
    for name, fetch in jobs:
        try:
            d = fetch()
            d["value"] = pd.to_numeric(d["value"], errors="coerce")
            d = d.dropna().sort_values("date")
            d.to_csv(OUT / f"{name}.csv", index=False)
            print(f"{name:22s} {d['date'].iloc[0]} -> {d['date'].iloc[-1]}  ({len(d)} months)")
        except Exception as e:
            print(f"{name:22s} FAILED ({type(e).__name__}); existing file kept")


if __name__ == "__main__":
    main()
