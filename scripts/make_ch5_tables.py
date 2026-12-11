#!/usr/bin/env python
"""Render the carbon chapter's LaTeX tables (tables/ch5_carbon_*.tex) from the processed outputs of run_chapter5.py."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd  # noqa: E402

from src.paths import PROCESSED, ROOT  # noqa: E402

OUT = ROOT / "tables"


def esc(s):
    return str(s).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_\allowbreak{}").replace("#", r"\#").replace("/", r"/\allowbreak{}")


def write(name, lines):
    (OUT / f"{name}.tex").write_text("\n".join(lines)); print("  table", name)


def tab(cols, header, rows, name):
    write(name, [r"\begin{tabular}{" + cols + "}", r"\toprule", header + r" \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])


def rng(lo, hi, fmt="{:.1f}"):
    if fmt == "{:.1f}" and max(abs(lo), abs(hi)) < 1:
        fmt = "{:.2f}"
    return fmt.format(lo) if abs(lo - hi) < 1e-9 else fmt.format(lo) + "--" + fmt.format(hi)


def main() -> int:
    fac = pd.read_csv(PROCESSED / "ch5_carbon_intensities.csv")
    rows, last = [], None
    for r in fac.itertuples():
        if r.group != last:
            rows.append(r"\multicolumn{4}{l}{\textit{" + esc(r.group) + r"}} \\"); last = r.group
        rows.append(f"{esc(r.factor)} & {r.g_per_kwh:.0f} & {esc(r.basis)} & {esc(r.source)} \\\\")
    write("ch5_carbon_intensities", [r"\begin{tabular}{p{4.2cm}rp{6.4cm}p{4.6cm}}", r"\toprule", r"Factor & g CO$_2$/kWh & Basis & Source \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])

    ex = pd.read_csv(PROCESSED / "ch5_carbon_existing.csv")
    fname = {"caiso_2023": "CAISO accounting, 2023", "egrid_ca": "eGRID 2023 California", "caiso_2025": "CAISO accounting, 2025", "caiso_flat_2025": "flat load in CAISO, 2025", "egrid_ca_gas": "California gas plants (bound)", "guidi_ciso": "CISO rate of the study (eGRID rev2)"}
    rows = [f"{esc(r.item)} & {rng(r.energy_twh_low, r.energy_twh_high)} & {esc(fname[r.factor_key])} & {r.g_per_kwh:.0f} & {rng(r.co2_mt_low, r.co2_mt_high, '{:.2f}')} & {rng(r.share_of_reference_pct_low, r.share_of_reference_pct_high)} & {esc(r.reference)} ({r.reference_mt:.1f}~Mt) \\\\" for r in ex.itertuples()]
    write("ch5_carbon_existing", [r"\begin{tabular}{p{4.3cm}rp{3.4cm}rrrp{3.6cm}}", r"\toprule", r"Existing data center energy & TWh & Emission factor & g/kWh & Mt CO$_2$ & Share (\%) & of \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])

    ca = pd.read_csv(PROCESSED / "ch5_carbon_cases.csv")
    rows, last = [], None
    for r in ca.itertuples():
        if r.block != last:
            rows.append(r"\multicolumn{4}{l}{\textit{" + esc({"counting rule": r"Data center energy of the counting rules of Table~\ref{tab:ch4cases}", "Monte Carlo": "Data center energy over the 10,000 draws", "energy gap": "The energy gap itself, if met by gas"}[r.block]) + r"}} \\"); last = r.block
        acc = "--" if r.block == "energy gap" else f"{r.co2_mt_accounting_2025:.1f}"
        rows.append(f"{esc(r.case)} & {r.energy_twh:.1f} & {acc} & {r.co2_mt_gas_bound:.1f} \\\\")
    fac_i = fac.set_index("key").g_per_kwh
    write("ch5_carbon_cases", [r"\begin{tabular}{p{7.2cm}rrr}", r"\toprule", r"Case & Energy 2030 & \multicolumn{2}{c}{CO$_2$ (Mt a year)} \\", rf" & (TWh) & at {fac_i['caiso_2025']:.0f} g/kWh & at {fac_i['egrid_ca_gas']:.0f} g/kWh \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])

    sup = pd.read_csv(PROCESSED / "ch5_carbon_supply.csv")
    rows = [f"{esc(r.case)} & {r.gas_twh:.1f} & {'--' if pd.isna(r.other_thermal_twh) else f'{r.other_thermal_twh:.1f}'} & {r.total_twh:.1f} & {r.gas_co2_mt:.1f} & {r.g_per_kwh_of_generation:.0f} \\\\" for r in sup.itertuples()]
    write("ch5_carbon_supply", [r"\begin{tabular}{p{6.6cm}rrrrr}", r"\toprule", r"Case & Gas & Other thermal & In-state generation & CO$_2$ & Intensity of generation \\", r" & (TWh) & (TWh) & (TWh) & (Mt) & (g CO$_2$/kWh) \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])

    tr = pd.read_csv(PROCESSED / "ch5_carbon_trajectory.csv")
    rows = [f"{esc(r.scenario)} & {int(r.year)} & {rng(r.dc_total_low_twh, r.dc_total_high_twh)} & {rng(r.co2_mt_low_accounting_2025, r.co2_mt_high_accounting_2025)} & {rng(r.co2_mt_low_gas_bound, r.co2_mt_high_gas_bound)} \\\\" for r in tr.itertuples()]
    write("ch5_carbon_trajectory", [r"\begin{tabular}{lrrrr}", r"\toprule", r"CED 2025 scenario & Year & Data center energy & \multicolumn{2}{c}{CO$_2$ (Mt a year)} \\", rf" & & (TWh) & at {fac_i['caiso_2025']:.0f} g/kWh & at {fac_i['egrid_ca_gas']:.0f} g/kWh \\", r"\midrule", *rows, r"\bottomrule", r"\end{tabular}"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
