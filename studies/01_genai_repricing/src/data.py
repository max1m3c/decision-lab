"""Download and parse Kenneth French Data Library files (public, free).

Source: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
Files are zipped CSVs with a text preamble and several stacked tables.
We keep the first table (value-weighted returns), in percent -> decimal.
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {
    "industries": "49_Industry_Portfolios_daily_CSV.zip",
    "factors": "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",
}
RAW_DIR = Path(__file__).resolve().parents[3] / "data" / "raw"


def download(key: str, force: bool = False) -> Path:
    """Download one file to data/raw/ (cached)."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    dest = RAW_DIR / FILES[key]
    if force or not dest.exists():
        with urlopen(BASE + FILES[key], timeout=60) as r:
            dest.write_bytes(r.read())
    return dest


def parse_french_csv(text: str) -> pd.DataFrame:
    """Parse the first table of a French Data Library CSV.

    The header is the first line starting with ',' ; data rows start with a
    YYYYMMDD date; the table ends at the first line that is not a data row.
    """
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(","))
    header = ["date"] + [c.strip() for c in lines[start].split(",")[1:]]
    rows = []
    for l in lines[start + 1 :]:
        first = l.split(",")[0].strip()
        if not (first.isdigit() and len(first) == 8):
            break
        rows.append([c.strip() for c in l.split(",")])
    df = pd.DataFrame(rows, columns=header)
    df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
    df = df.set_index("date").apply(pd.to_numeric, errors="coerce")
    df = df.replace([-99.99, -999.0], np.nan) / 100.0  # percent -> decimal
    return df


def load(key: str) -> pd.DataFrame:
    path = download(key)
    with zipfile.ZipFile(path) as z:
        name = z.namelist()[0]
        text = io.TextIOWrapper(z.open(name), encoding="latin-1").read()
    return parse_french_csv(text)
