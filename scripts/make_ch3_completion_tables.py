"""Completion by years since the January planned list, and the outcome of the lists after the estimation cutoff.

Writes
  data/processed/ch3_completion_by_years_since_vintage.csv   (from ch3_vintage_outcomes.csv)
  data/processed/ch3_vintage_outcomes_2023_2025.csv          (same procedure as ch3_supply.eia860m_vintage_outcomes, lists 2023-2025)
  tables/ch3_completion_by_years.tex, tables/ch3_young_vintages.tex
"""
from __future__ import annotations
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import ch3_supply as s  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "tables"
REF = pd.Timestamp("2025-12-31")
MAXK = 8


def r0(x: float) -> str:
    """Half-up rounding to an integer string (avoids banker's rounding on .5 values)."""
    return str(int(Decimal(str(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)))


def completion_by_years() -> pd.DataFrame:
    d = pd.read_csv(PROCESSED / "ch3_vintage_outcomes.csv", parse_dates=["vintage_date", "actual_date"], low_memory=False)
    d["years_to_cod"] = (d["actual_date"] - d["vintage_date"]).dt.days / 365.25
    rows = []
    for v, g in d.groupby(d["vintage_date"].dt.year):
        tot = g["mw"].sum(); obs = (REF - pd.Timestamp(f"{v}-01-15")).days / 365.25
        r = {"vintage": int(v), "planned_mw": round(tot), "years_observed": round(obs, 1)}
        for k in range(1, MAXK + 1):
            r[f"pct_mw_operating_within_{k}y"] = round(100 * g.loc[g["completed"] & (g["years_to_cod"] <= k), "mw"].sum() / tot, 1) if k <= round(obs) else np.nan
        r["pct_mw_completed"] = round(100 * g.loc[g["completed"], "mw"].sum() / tot, 1)
        r["pct_mw_cancelled_or_dropped"] = round(100 * g.loc[g["outcome"].isin(["cancelled", "dropped from survey"]), "mw"].sum() / tot, 1)
        r["pct_mw_still_planned"] = round(100 * g.loc[g["outcome"] == "still planned", "mw"].sum() / tot, 1)
        rows.append(r)
    out = pd.DataFrame(rows)
    c = d[d["completed"]].copy()
    bins = [-1, 1, 2, 3, 4, 5, 6, 99]; labels = ["<=1", "1-2", "2-3", "3-4", "4-5", "5-6", ">6"]
    c["bin"] = pd.cut(c["years_to_cod"], bins=bins, labels=labels)
    share = (100 * c.groupby("bin", observed=False)["mw"].sum() / c["mw"].sum()).round(1)
    meta = {"share_completed_mw_by_years_from_list": share.to_dict(),
            "median_years_list_to_cod_unit": round(float(c["years_to_cod"].median()), 2),
            "mean_years_list_to_cod_mw_weighted": round(float(np.average(c["years_to_cod"], weights=c["mw"])), 2),
            "p90_years_list_to_cod_unit": round(float(c["years_to_cod"].quantile(0.9)), 2),
            "median_planned_lead_years_at_list": round(float(d["lead_years"].median()), 2),
            "p75_planned_lead_years_at_list": round(float(d["lead_years"].quantile(0.75)), 2)}
    old = d[d["vintage_date"].dt.year <= 2020]; tot = old["mw"].sum()
    meta["lists_2016_2020_pct_completed"] = round(100 * old.loc[old["completed"], "mw"].sum() / tot, 1)
    meta["lists_2016_2020_pct_cancelled_or_dropped"] = round(100 * old.loc[old["outcome"].isin(["cancelled", "dropped from survey"]), "mw"].sum() / tot, 1)
    meta["lists_2016_2020_pct_still_planned"] = round(100 * old.loc[old["outcome"] == "still planned", "mw"].sum() / tot, 1)
    # Timing of completion restricted to the lists observed six years or more (2016-2020), so that the
    # observation window does not truncate the distribution: the 2021 and 2022 lists can only have
    # completions within their four to five years of observation, which inflates the pooled shares.
    oc = old[old["completed"]]; octot = oc["mw"].sum()
    meta["lists_2016_2020_cum_share_completed_mw_within_k_years"] = {
        str(k): round(100 * oc.loc[oc["years_to_cod"] <= k, "mw"].sum() / octot, 1) for k in range(1, 7)}
    meta["lists_2016_2020_median_years_list_to_cod_unit"] = round(float(oc["years_to_cod"].median()), 2)
    meta["lists_2016_2020_mean_years_list_to_cod_mw_weighted"] = round(float(np.average(oc["years_to_cod"], weights=oc["mw"])), 2)
    meta["lists_2016_2020_p90_years_list_to_cod_unit"] = round(float(oc["years_to_cod"].quantile(0.9)), 2)
    return out, meta


def young_vintages() -> pd.DataFrame:
    d = s.eia860m_vintage_outcomes(vintages=range(2023, 2026))
    d["vintage"] = pd.to_datetime(d["vintage_date"]).dt.year
    rows = []
    for v, g in d.groupby("vintage"):
        tot = g["mw"].sum()
        rows.append({"vintage": int(v), "units": int(len(g)), "planned_mw": round(tot),
                     "pct_mw_completed": round(100 * g.loc[g["completed"], "mw"].sum() / tot, 1),
                     "pct_mw_cancelled_or_dropped": round(100 * g.loc[g["outcome"].isin(["cancelled", "dropped from survey"]), "mw"].sum() / tot, 1),
                     "pct_mw_still_planned": round(100 * g.loc[g["outcome"] == "still planned", "mw"].sum() / tot, 1)})
    return pd.DataFrame(rows)


def write(name: str, body: str) -> None:
    (TABLES / f"{name}.tex").write_text(body)


def main() -> int:
    by_years, meta = completion_by_years()
    by_years.to_csv(PROCESSED / "ch3_completion_by_years_since_vintage.csv", index=False)
    pd.Series(meta).to_json(PROCESSED / "ch3_completion_by_years_summary.json", indent=2)
    cols = [f"pct_mw_operating_within_{k}y" for k in range(1, MAXK + 1)]
    rows = []
    for r in by_years.itertuples():
        cells = [("" if pd.isna(getattr(r, c)) else r0(getattr(r, c))) for c in cols]
        rows.append(f"January {r.vintage} & {r.planned_mw:,.0f} & " + " & ".join(cells) + f" & {r0(r.pct_mw_completed)} & {r0(r.pct_mw_cancelled_or_dropped)} & {r0(r.pct_mw_still_planned)} \\\\")
    write("ch3_completion_by_years", "\n".join([r"\begin{tabular}{lrrrrrrrrrrrr}", r"\toprule",
          r"List & Planned MW & \multicolumn{8}{c}{Share of planned MW operating within $k$ years of the list (\%)} & \multicolumn{3}{c}{Outcome at December 2025 (\% of MW)} \\",
          r" & & 1 & 2 & 3 & 4 & 5 & 6 & 7 & 8 & completed & cancelled & still planned \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"]))
    young = young_vintages()
    young.to_csv(PROCESSED / "ch3_vintage_outcomes_2023_2025.csv", index=False)
    rows = [f"January {r.vintage} & {r.units} & {r.planned_mw:,.0f} & {r0(r.pct_mw_completed)} & {r0(r.pct_mw_cancelled_or_dropped)} & {r0(r.pct_mw_still_planned)} \\\\" for r in young.itertuples()]
    write("ch3_young_vintages", "\n".join([r"\begin{tabular}{lrrrrr}", r"\toprule",
          r"List & Units & Planned MW & Completed (\% MW) & Cancelled or dropped (\% MW) & Still planned (\% MW) \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"]))
    print(by_years.to_string(index=False)); print(meta); print(young.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
