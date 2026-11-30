"""Study 03: turn the DILA BODACC insolvency files (PCL) into one table.

One row per notice: publication date, SIREN, company or individual, department,
court, judgment family, judgment nature and date. Rectifications and
cancellations are kept with their type so they can be handled later.

Input : data/raw/fr/bodacc_dila/ (from bodacc_dila.py)
Output: data/processed/fr/bodacc_pcl.csv.gz

Usage: uv run python studies/03_french_firms/src/parse_bodacc.py
"""
from __future__ import annotations

import csv
import gzip
import io
import re
import sys
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw" / "fr" / "bodacc_dila"
OUT = ROOT / "data" / "processed" / "fr" / "bodacc_pcl.csv.gz"
COLS = ["parution", "date_parution", "type_annonce", "siren", "personne", "departement", "tribunal",
        "famille", "nature", "date_jugement", "numero_annonce"]


def text(el, path: str) -> str:
    x = el.find(path)
    return (x.text or "").strip() if x is not None and x.text else ""


def parse_xml(data: bytes):
    root = ET.fromstring(data)
    parution, date_parution = text(root, "parution"), text(root, "dateParution")
    for a in root.iter("annonce"):
        ta = a.find("typeAnnonce")
        type_annonce = ta[0].tag if ta is not None and len(ta) else ""
        rcs = re.sub(r"\D", "", text(a, "numeroImmatriculation/numeroIdentificationRCS"))
        personne = "morale" if a.find("personneMorale") is not None else (
            "physique" if a.find("personnePhysique") is not None else "")
        yield [parution, date_parution, type_annonce, rcs if len(rcs) == 9 else "", personne,
               text(a, "numeroDepartement"), text(a, "tribunal"), text(a, "jugement/famille"),
               text(a, "jugement/nature"), text(a, "jugement/date"), text(a, "numeroAnnonce")]


def pcl_files():
    """Yield (name, xml bytes) for every PCL file, daily .taz or inside yearly tar.gz."""
    def from_taz(blob: bytes, name: str):
        """A .taz is normally a tar.gz holding one XML; a few are plain gzip, XML or empty."""
        try:
            with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as t:
                for m in t:
                    if m.isfile() and m.name.lower().endswith(".xml"):
                        yield name, t.extractfile(m).read()
            return
        except tarfile.TarError:
            pass
        if blob[:2] == b"\x1f\x8b":
            blob = gzip.decompress(blob)
        if blob.lstrip()[:1] == b"<":
            yield name, blob
        else:
            print(f"  skipped unreadable file {name} ({len(blob)} bytes)", file=sys.stderr)

    for f in sorted(RAW.rglob("*")):
        if f.is_file() and f.name.upper().startswith("PCL") and f.suffix == ".taz":
            yield from from_taz(f.read_bytes(), f.name)
        elif f.is_file() and f.name.endswith(".tar.gz"):
            with tarfile.open(f, mode="r|*") as t:  # streaming; 2024.tar.gz is in fact an uncompressed tar
                for m in t:
                    base = m.name.rsplit("/", 1)[-1]
                    if m.isfile() and base.upper().startswith("PCL") and base.endswith(".taz"):
                        yield from from_taz(t.extractfile(m).read(), base)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    n_files = n_rows = n_err = 0
    with gzip.open(OUT, "wt", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(COLS)
        for name, data in pcl_files():
            n_files += 1
            try:
                for row in parse_xml(data):
                    w.writerow(row)
                    n_rows += 1
            except ET.ParseError as e:
                n_err += 1
                print(f"  parse error in {name}: {e}", file=sys.stderr)
            if n_files % 200 == 0:
                print(f"  {n_files} files, {n_rows:,} notices", flush=True)
    print(f"done: {n_files} files, {n_rows:,} notices, {n_err} files with errors -> {OUT}")


if __name__ == "__main__":
    main()
