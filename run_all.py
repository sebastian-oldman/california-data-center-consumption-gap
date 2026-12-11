#!/usr/bin/env python
"""Rebuild every output of the report from the raw files: data/processed/, figures/ and tables/."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOURLY_CACHES = ["ciso_hourly_2019_2025", "caiso_co2_intensity_hourly", "caiso_co2_intensity_hourly_2026",
                 "caiso_fuelmix_hourly", "caiso_fuelmix_hourly_2026", "caiso_dam_lmp_hourly",
                 "ciso_interchange_gross_2025_2026"]
STEPS = [
    "get_raw_data.py",                 # download the raw files if they are absent, then check their SHA-256
    "run_chapter1.py", "make_ch1_tables.py",
    "assemble_cbre_series.py", "run_chapter2.py", "make_ch2_tables.py",
    "run_chapter3.py", "make_ch3_tables.py", "make_ch3_completion_tables.py",
    "run_chapter4.py", "make_ch4_tables.py",
    "run_chapter5.py", "make_ch5_tables.py",
    "make_provenance_appendix.py", "make_assumption_register.py",
]

for name in HOURLY_CACHES:             # chapter 1 reuses these if present; remove them to rebuild from the raw files
    (ROOT / "data" / "processed" / f"{name}.parquet").unlink(missing_ok=True)
for step in STEPS:
    print(f"\n== {step}", flush=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / step)], cwd=ROOT, check=True)
print("\nDone. Outputs are in data/processed/, figures/ and tables/.")
