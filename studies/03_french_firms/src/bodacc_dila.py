"""Study 03: BODACC insolvency notices from the DILA bulk archive.

The BODACC portal's export API rate-limits anonymous users (HTTP 429), so this
script uses the official bulk files published by the DILA instead:
    https://echanges.dila.gouv.fr/OPENDATA/BODACC/
  FluxHistorique/2018/ ... 2021/     folders of daily files
  FluxHistorique/2022.tar.gz ...     one archive per year
  FluxAnneeCourante/                 daily files of the current year
Only insolvency notices are needed (files whose name contains "PCL",
procédures collectives). Yearly archives cannot be filtered before download.

Usage (from the repo root):
    uv run python studies/03_french_firms/src/bodacc_dila.py download --years 2018-2026
    uv run python studies/03_french_firms/src/bodacc_dila.py inspect
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from download import UA, DownloadError, fetch  # noqa: E402

BASE = "https://echanges.dila.gouv.fr/OPENDATA/BODACC/"
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "fr" / "bodacc_dila"


def listing(url: str, retries: int = 3) -> list[str]:
    """File and folder names from an Apache-style directory index (slow for big folders)."""
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r:
                html = r.read().decode("utf-8", "replace")
            break
        except Exception as e:
            print(f"  listing {url}: attempt {attempt} failed ({e})")
            if attempt == retries:
                raise DownloadError(f"could not list {url}; open it in a browser to check it is online")
            time.sleep(30 * attempt)
    names = re.findall(r'href="([^"?/][^"?]*)"', html)
    return [n for n in names if not n.startswith(("http", "/", "mailto"))]


def download(years: list[int]) -> None:
    hist = listing(BASE + "FluxHistorique/")
    # yearly archives first (fast, reliable), then the daily-file folders
    years = sorted(years, key=lambda y: f"{y}.tar.gz" not in hist)
    failed = []
    for y in years:
        print(f"{y}")
        try:
            download_year(y, hist)
        except DownloadError as e:
            print(f"  FAILED {y}: {e}")
            failed.append(y)
    if failed:
        raise DownloadError(f"years not downloaded: {failed}")


def download_year(y: int, hist: list[str]) -> None:
    if f"{y}.tar.gz" in hist:  # one archive for the whole year
        fetch(BASE + f"FluxHistorique/{y}.tar.gz", OUT / f"{y}.tar.gz")
        return
    folder = f"FluxHistorique/{y}/" if f"{y}/" in hist else "FluxAnneeCourante/"
    files = listing(BASE + folder)
    pcl = [f for f in files if "PCL" in f.upper()]
    if folder == "FluxAnneeCourante/":
        pcl = [f for f in pcl if str(y) in f]
    picked = pcl or [f for f in files if not f.endswith("/")]
    print(f"  {folder}: {len(files)} files, {len(pcl)} insolvency (PCL) files, downloading {len(picked)}")
    for f in picked:
        fetch(BASE + folder + f, OUT / str(y) / f)
        time.sleep(0.2)


def walk(fileobj, name: str, depth: int = 0):
    """Yield (path, bytes) of XML files, opening nested tar / tar.gz / .taz archives."""
    try:
        tf = tarfile.open(fileobj=fileobj, mode="r:*")
    except tarfile.TarError:
        return
    with tf:
        for m in tf:
            if not m.isfile():
                continue
            data = tf.extractfile(m).read()
            low = m.name.lower()
            if low.endswith(".xml"):
                yield f"{name}/{m.name}", data
            elif low.endswith((".tar", ".gz", ".tgz", ".taz")) and depth < 3:
                yield from walk(io.BytesIO(data), f"{name}/{m.name}", depth + 1)


def inspect(max_archives: int = 4) -> None:
    """Write the archive structure and one insolvency XML sample to inspect.txt."""
    archives = [f for f in sorted(OUT.rglob("*")) if f.is_file() and f.name != "inspect.txt"]
    OUT.mkdir(parents=True, exist_ok=True)
    report, sample = [f"{len(archives)} downloaded files"], None
    for arch in archives[:max_archives]:
        names, n = [], 0
        with open(arch, "rb") as f:
            for path, data in walk(f, arch.name):
                n += 1
                if len(names) < 3:
                    names.append(f"  {path} ({len(data):,} bytes)")
                if sample is None and "PCL" in path.upper():
                    sample = f"SAMPLE {path}\n" + data[:4000].decode("utf-8", "replace")
        report += [f"{arch.relative_to(OUT)}: {n} XML files"] + names
    if sample:
        report.append(sample)
    text = "\n".join(report)
    (OUT / "inspect.txt").write_text(text)
    print(text)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["download", "inspect"])
    p.add_argument("--years", default="2018-2026")
    a = p.parse_args()
    y0, y1 = map(int, a.years.split("-"))
    if a.action == "download":
        try:
            download(list(range(y0, y1 + 1)))
        except DownloadError as e:
            sys.exit(f"FAILED: {e}\nRe-run later: finished files are skipped.")
    else:
        inspect()


if __name__ == "__main__":
    main()
