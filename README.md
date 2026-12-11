# California data center consumption gap

Code and data for the M.S. project report *Mapping the Consumption Gap: Planned Data Center Capacity
versus Electricity Supply in California* (Sebastian Oldman, UC Santa Cruz, 2026). It rebuilds every
figure and table of the report from public data frozen on September 26, 2026.

## Run

Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

`run_all.py` downloads the raw files on first use (1.15 GB, 8,769 files), checks each one against
`SHA256SUMS`, and writes `data/processed/`, `figures/` and `tables/`. It takes about ten minutes. To run
one chapter, use `make ch1`, `make ch2`, `make ch3`, `make ch4` or `make ch5`, in that order. The notebooks also need
`pip install jupyterlab`.

## Layout

| Path | Contents |
|---|---|
| `src/` | analysis functions, one module per chapter |
| `scripts/` | one runner and one table writer per chapter |
| `notebooks/` | the tables and figures of each chapter, in order |
| `data/raw/manifest.csv` | every raw file: source URL, access date, SHA-256 |
| `SHA256SUMS` | the raw files the code reads, checked before each run |
| `data/processed/` | results as CSV, JSON and Parquet |
| `figures/`, `tables/` | the report's figures and LaTeX tables |
| `docs/DATA_NOTES.md` | limits of the data; sources of numbers quoted only in the text |

The code's chapters 1 to 5 are the report's chapters 2 to 6; chapter 5 (carbon emissions) reads the outputs of chapters 1, 3 and 4 and the eGRID workbook.

## Data

The raw files are not in git. They are the asset `raw-data-2026-09-26.zip` of the release
`data-freeze-2026-09-26` and unpack into `data/raw/`. They are published by EIA, EPA, CAISO, the
California Energy Commission, the Census Bureau, BLS, PJM, Silicon Valley Power, Statistics Finland, EK,
Epoch AI, CBRE, and Kollar and Grady (Zenodo); the manifest gives the URL of each.
Two inputs in `data/processed/` were transcribed by hand from CEC documents:
`cec_data_center_tiers_transcription.csv` and `cec_data_center_forecast_parameters.csv`.

## Reproducibility

Random steps use fixed seeds. With the pinned packages a rerun writes the same files as the ones in this
repository, so `git status` stays clean.
