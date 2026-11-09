import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
TABLES = ROOT / "tables"
MANIFEST = RAW / "manifest.csv"

# figure PDFs carry the data-freeze date instead of the run time, so reruns give identical files
os.environ.setdefault("SOURCE_DATE_EPOCH", "1790380800")

for _p in (PROCESSED, FIGURES, TABLES):
    _p.mkdir(parents=True, exist_ok=True)
