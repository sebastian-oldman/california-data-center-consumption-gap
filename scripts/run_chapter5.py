#!/usr/bin/env python
"""Chapter 5 of the code (report chapter 6): carbon emissions of data center electricity. Writes data/processed/ch5_carbon_* and
figures/fig5_*. Runs in seconds from the outputs of chapters 1, 3 and 4 and the eGRID 2023 workbook."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import ch5_carbon as c5  # noqa: E402
from src.paths import FIGURES, PROCESSED  # noqa: E402
from src.provenance import stamp  # noqa: E402

plt.rcParams.update({"figure.dpi": 130, "savefig.dpi": 200, "font.size": 9, "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False, "axes.spines.right": False})
BOX = dict(boxstyle="round,pad=0.3", fc="white", ec="grey", lw=0.5)
COL = {"CAISO accounting": "#2c7bb6", "eGRID 2023 total output": "#7fb3d5", "Gas and marginal bounds": "#5f6b73", "Yardsticks": "#fdae61"}


def save(fig, name):
    stamp(fig, name)
    fig.savefig(FIGURES / f"{name}.png", bbox_inches="tight"); fig.savefig(FIGURES / f"{name}.pdf", bbox_inches="tight"); plt.close(fig); print("  figure", name)


def main() -> int:
    print("1. Emission factors")
    eg = c5.egrid_rates(); eg.to_csv(PROCESSED / "ch5_carbon_egrid2023.csv", index=False)
    fac = c5.intensity_table(eg); fac.to_csv(PROCESSED / "ch5_carbon_intensities.csv", index=False)
    ex = c5.existing_emissions(fac, eg); ex.to_csv(PROCESSED / "ch5_carbon_existing.csv", index=False)
    cases = c5.case_emissions(fac); cases.to_csv(PROCESSED / "ch5_carbon_cases.csv", index=False)
    sup = c5.supply_emissions(fac, eg); sup.to_csv(PROCESSED / "ch5_carbon_supply.csv", index=False)
    traj = c5.trajectory_emissions(fac); traj.to_csv(PROCESSED / "ch5_carbon_trajectory.csv", index=False)
    ann = pd.read_csv(PROCESSED / "ch1_carbon_intensity_annual.csv", index_col=0)
    f_acc, f_gas = c5._f(fac, "caiso_2025"), c5._f(fac, "egrid_ca_gas")
    key = {"factor_accounting_2025_g_per_kwh": f_acc, "factor_gas_bound_g_per_kwh": f_gas, "caiso_co2_2025_mt": float(ann.loc[2025, "co2_Mt"]),
           "egrid_2023_california_co2_mt": float(eg.set_index("area").loc["California", "co2_mt"]), "guidi": c5.GUIDI,
           "mc_median_dc_co2_mt": {k: float(cases[cases.case == "Monte Carlo data center energy, median"][k].iloc[0]) for k in ("co2_mt_accounting_2025", "co2_mt_gas_bound")},
           "gap_median_co2_mt_gas_bound": float(cases[cases.case == "Energy gap, median"].co2_mt_gas_bound.iloc[0])}
    (PROCESSED / "ch5_carbon_key_numbers.json").write_text(json.dumps(key, indent=1))

    # ------------------------------------------------------------ figure 1: the factors, and CAISO's accounting emissions by year
    print("2. Figures")
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    f = fac.iloc[::-1].reset_index(drop=True)
    ax.barh(np.arange(len(f)), f.g_per_kwh, color=[COL[g] for g in f.group])
    ax.set_yticks(np.arange(len(f))); ax.set_yticklabels(f.factor, fontsize=7.4)
    for i, v in enumerate(f.g_per_kwh):
        ax.text(v + 4, i, f"{v:.0f}", va="center", fontsize=6.8)
    ax.set_xlabel("g CO2 per kWh (= t per GWh)"); ax.set_xlim(0, max(f.g_per_kwh) * 1.12); ax.grid(axis="y", alpha=0)
    ax.set_title("Emission factors applied in this chapter and the yardsticks", fontsize=9)
    for g, c in COL.items():
        ax.bar(0, 0, color=c, label=g)
    ax.legend(fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=4, frameon=False)
    ax = axes[1]
    yrs = ann.index.astype(int)
    ax.bar(yrs, ann.co2_Mt, color="#bdbdbd", label="CAISO accounting CO2 (Mt, left axis)")
    for y, v in zip(yrs, ann.co2_Mt):
        ax.text(y, v + 0.6, f"{v:.1f}", ha="center", fontsize=6.6)
    ax.set_ylabel("Mt CO2"); ax.set_ylim(0, 75); ax.set_xticks(yrs); ax.set_xticklabels(yrs, fontsize=7.5)
    ax2 = ax.twinx(); ax2.plot(yrs, ann.energy_weighted_g_per_kWh, color="#2c7bb6", marker="o", lw=1.5, label="accounting intensity (g/kWh, right axis)")
    for y, v in zip(yrs, ann.energy_weighted_g_per_kWh):
        ax2.text(y, v + 6, f"{v:.0f}", ha="center", fontsize=6.6, color="#2c7bb6")
    ax2.set_ylim(0, 320); ax2.set_ylabel("g CO2 per kWh"); ax2.grid(False); ax2.spines["top"].set_visible(False)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax.legend(h1 + h2, l1 + l2, fontsize=6.5, loc="upper right")
    ax.set_title("CAISO's accounting CO2 and intensity, 2019 to 2025", fontsize=9)
    save(fig, "fig5_01_carbon_factors")

    # ------------------------------------------------------------ figure 2: emissions of the 2030 data center energy by case
    pick = [("CEC central (Planning forecast, published)", "CEC central (Planning)"), ("ERCOT-calibrated stock-flow", "ERCOT-calibrated"),
            ("Monte Carlo data center energy, median", "Monte Carlo median (5th to 95th)"), ("PJM-style: firm only (signed agreements)", "PJM-style firm only"),
            ("CEC high (Local Reliability, published)", "CEC high (Local Reliability)"), ("Upper bound at CEC utilization", "Upper bound at CEC utilization"),
            ("Upper bound: every MW builds, flat load", "Upper bound, every MW flat")]
    d = cases.set_index("case").loc[[p[0] for p in pick]]
    lo = cases.set_index("case").loc["Monte Carlo data center energy, 5th percentile"]; hi = cases.set_index("case").loc["Monte Carlo data center energy, 95th percentile"]
    fig, ax = plt.subplots(figsize=(12.5, 4.6)); y = np.arange(len(d)); h = 0.38
    ax.barh(y + h / 2, d.co2_mt_accounting_2025, h, color="#2c7bb6", label=f"at the 2025 CAISO accounting factor, {f_acc:.0f} g/kWh")
    ax.barh(y - h / 2, d.co2_mt_gas_bound, h, color="#5f6b73", label=f"if served by gas at eGRID's California gas rate, {f_gas:.0f} g/kWh")
    i = [p[0] for p in pick].index("Monte Carlo data center energy, median")
    ax.errorbar([d.co2_mt_accounting_2025.iloc[i]], [i + h / 2], xerr=[[d.co2_mt_accounting_2025.iloc[i] - lo.co2_mt_accounting_2025], [hi.co2_mt_accounting_2025 - d.co2_mt_accounting_2025.iloc[i]]], fmt="none", ecolor="black", capsize=3, lw=1)
    ax.errorbar([d.co2_mt_gas_bound.iloc[i]], [i - h / 2], xerr=[[d.co2_mt_gas_bound.iloc[i] - lo.co2_mt_gas_bound], [hi.co2_mt_gas_bound - d.co2_mt_gas_bound.iloc[i]]], fmt="none", ecolor="black", capsize=3, lw=1)
    for yy, (a, b, e) in enumerate(zip(d.co2_mt_accounting_2025, d.co2_mt_gas_bound, d.energy_twh)):
        xa, xb = (hi.co2_mt_accounting_2025, hi.co2_mt_gas_bound) if yy == i else (a, b)   # labels clear of the whiskers on the Monte Carlo row
        ax.text(xa + 0.6, yy + h / 2, f"{a:.1f}", va="center", fontsize=6.8); ax.text(xb + 0.6, yy - h / 2, f"{b:.1f}", va="center", fontsize=6.8)
        ax.text(-0.8, yy, f"{e:.1f} TWh", va="center", ha="right", fontsize=6.6, color="0.35")
    ax.set_yticks(y); ax.set_yticklabels([p[1] for p in pick], fontsize=7.6); ax.tick_params(axis="y", pad=48)
    caiso25 = key["caiso_co2_2025_mt"]
    ax.axvline(c5.GUIDI["co2_mt_central"], color="#fdae61", lw=1.2, ls="--"); ax.text(c5.GUIDI["co2_mt_central"] + 0.5, 2.55, f"the 403 largest US data centers,\nMay 2024 to April 2025: {c5.GUIDI['co2_mt_central']} Mt", fontsize=6.6, color="#b35806", va="center")
    ax.axvline(caiso25, color="#d7191c", lw=1.2, ls="--"); ax.text(caiso25 + 0.5, 0.9, f"all CAISO demand, 2025: {caiso25:.1f} Mt", fontsize=6.6, color="#d7191c", va="bottom")
    ax.set_xlabel("Mt CO2 a year from the data center energy of the case, 2030"); ax.set_xlim(0, max(d.co2_mt_gas_bound) * 1.1); ax.grid(axis="y", alpha=0)
    ax.set_title("Carbon of the 2030 data center energy under each counting rule, at two emission factors", fontsize=9); ax.legend(fontsize=7, loc="lower right")
    save(fig, "fig5_02_carbon_of_cases")
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
