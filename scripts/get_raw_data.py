#!/usr/bin/env python
"""Download the frozen raw files if they are absent, then check every file against SHA256SUMS.

SHA256SUMS lists each raw file the pipeline reads with its SHA-256. data/raw/manifest.csv records where
each file came from (URL and access date)."""
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_URL = ("https://github.com/sebastian-oldman/california-data-center-consumption-gap/"
               "releases/download/data-freeze-2026-09-26/raw-data-2026-09-26.zip")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    expected = dict(reversed(line.split("  ", 1)) for line in (ROOT / "SHA256SUMS").read_text().splitlines() if line)
    if any(not (ROOT / p).is_file() for p in expected):
        archive = ROOT / "data" / "raw-data-2026-09-26.zip"
        if not archive.is_file():
            print(f"downloading {ARCHIVE_URL}")
            urllib.request.urlretrieve(ARCHIVE_URL, archive)
        with zipfile.ZipFile(archive) as z:
            z.extractall(ROOT)
    bad = [p for p, digest in expected.items() if not (ROOT / p).is_file() or sha256(ROOT / p) != digest]
    if bad:
        print(f"{len(bad)} of {len(expected)} raw files are missing or differ from SHA256SUMS:")
        print("\n".join(f"  {p}" for p in bad[:20]))
        return 1
    print(f"raw data verified: {len(expected)} files match SHA256SUMS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
