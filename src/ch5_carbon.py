"""Chapter 5 of the code (report chapter 6): carbon emissions of data center electricity. Emission factors for California from the
CAISO CO2 accounting (chapter 1 outputs) and from EPA eGRID 2023 (raw workbook) are applied to the existing data center load
(chapter 1), the 2030 demand cases and Monte Carlo draws (chapter 4), the 2030 supply cases (chapter 3) and the forecast
trajectory (chapter 4). The national yardsticks are typed in from the cited study and its public data exports."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.ch1_baseline import raw_path
from src.paths import PROCESSED

SHORT_TON_T = 0.90718474            # metric tons per short ton: eGRID reports emissions in short tons and rates in lb/MWh
LB_MWH_TO_G_KWH = 0.45359237

# Guidi et al. (2026), Nature Sustainability, doi 10.1038/s41893-026-01985-7 (bib key guidi2026): 403 US hyperscale data centers,
# May 2024 to April 2025, central facility-load scenario u = 0.58, location-based total-output attribution by balancing authority
# with eGRID2023 rev2. Abstract: 68 to 99 TWh and 21 to 31 Mt across scenarios; central 82 TWh (1.8 percent of US electricity) and
# 25.7 Mt; 54 percent fossil; 314 g/kWh against a US total-output average of 348. The California and CISO values are the study's
# public exports (github.com/gianguidi/hyperscale-emissions, tag v0.3.1-round3-final, public/data_state_level.csv and
# public/data_BA_level.csv; bib key guidi2026repo).
GUIDI = {"facilities": 403, "twh_central": 82.0, "twh_low": 68.0, "twh_high": 99.0, "co2_mt_central": 25.7, "co2_mt_low": 21.0,
         "co2_mt_high": 31.0, "share_us_electricity_pct": 1.8, "fossil_share_pct": 54.0, "ci_hdc_g_per_kwh": 314.0,
         "ci_us_g_per_kwh": 348.0, "ca_facilities": 3, "ca_twh": 0.52, "ca_co2_mt": 0.087, "ci_ciso_g_per_kwh": 167.5}
FINLAND_G_PER_KWH = 29.0            # Fingrid consumption factor, January to June 2026, as shown by Manner (2026); chapter 1 Table


def egrid_rates() -> pd.DataFrame:
    """eGRID 2023 (rev1) CO2 output rates and annual totals for the United States, California, the CAMX subregion and CISO."""
    x = pd.ExcelFile(raw_path("epa_egrid2023_rev1"))
    spec = [("United States", "US23", None, None, "US"), ("California", "ST23", "PSTATABB", "CA", "ST"),
            ("CAMX subregion", "SRL23", "SUBRGN", "CAMX", "SR"), ("CISO balancing authority", "BA23", "BACODE", "CISO", "BA")]
    rows = []
    for name, sheet, col, val, p in spec:
        df = x.parse(sheet, header=1)
        r = df[df[col] == val].iloc[0] if col else df.iloc[0]
        rows.append({"area": name, "net_generation_twh": float(r[f"{p}NGENAN"]) / 1e6, "gas_generation_twh": float(r[f"{p}GENAGS"]) / 1e6,
                     "co2_short_tons": float(r[f"{p}CO2AN"]), "co2_mt": float(r[f"{p}CO2AN"]) * SHORT_TON_T / 1e6,
                     "total_output_g_per_kwh": float(r[f"{p}CO2RTA"]) * LB_MWH_TO_G_KWH, "combustion_g_per_kwh": float(r[f"{p}CO2CRT"]) * LB_MWH_TO_G_KWH,
                     "gas_g_per_kwh": float(r[f"{p}GCO2RT"]) * LB_MWH_TO_G_KWH, "nonbaseload_g_per_kwh": float(r[f"{p}NBCO2"]) * LB_MWH_TO_G_KWH})
    return pd.DataFrame(rows)


def intensity_table(eg: pd.DataFrame) -> pd.DataFrame:
    """The emission factors used in the chapter and the yardsticks they are compared with, in g CO2 per kWh."""
    a = pd.read_csv(PROCESSED / "ch1_carbon_intensity_annual.csv", index_col=0)
    em = pd.read_csv(PROCESSED / "ch4_emissions_flat_vs_flexible.csv")
    flat25 = float(em[(em.year == 2025) & (em.strategy == "flat")].t_per_gwh.iloc[0])
    e = eg.set_index("area")
    rows = [
        ("CAISO accounting", "caiso_2019", "CAISO demand, 2019", a.loc[2019, "energy_weighted_g_per_kWh"], "CO2 of the sources serving CAISO demand, imports at CAISO's default factor, net of exports; energy-weighted", "caiso_outlook co2 and demand daily files; ch1_carbon_intensity_annual.csv"),
        ("CAISO accounting", "caiso_2023", "CAISO demand, 2023", a.loc[2023, "energy_weighted_g_per_kWh"], "as above", "as above"),
        ("CAISO accounting", "caiso_2025", "CAISO demand, 2025", a.loc[2025, "energy_weighted_g_per_kWh"], "as above; the factor applied to the 2030 cases", "as above"),
        ("CAISO accounting", "caiso_flat_2025", "A flat load in CAISO, 2025", flat25, "mean of the hourly accounting intensities of 2025 (chapter 4 emissions table)", "ch4_emissions_flat_vs_flexible.csv"),
        ("eGRID 2023 total output", "egrid_ciso", "CISO balancing authority", e.loc["CISO balancing authority", "total_output_g_per_kwh"], "CO2 of the plants inside the area over their net generation; no imports", "epa_egrid2023_rev1, sheet BA23"),
        ("eGRID 2023 total output", "egrid_ca", "California", e.loc["California", "total_output_g_per_kwh"], "as above", "epa_egrid2023_rev1, sheet ST23"),
        ("eGRID 2023 total output", "egrid_camx", "CAMX subregion", e.loc["CAMX subregion", "total_output_g_per_kwh"], "as above", "epa_egrid2023_rev1, sheet SRL23"),
        ("eGRID 2023 total output", "egrid_us", "United States", e.loc["United States", "total_output_g_per_kwh"], "as above", "epa_egrid2023_rev1, sheet US23"),
        ("Gas and marginal bounds", "egrid_ca_gas", "California natural gas plants", e.loc["California", "gas_g_per_kwh"], "CO2 of gas plants over their generation; the bound applied to the 2030 cases and the supply cases", "epa_egrid2023_rev1, sheet ST23"),
        ("Gas and marginal bounds", "egrid_ca_nonbaseload", "California non-baseload plants", e.loc["California", "nonbaseload_g_per_kwh"], "eGRID's rate for the plants that follow load", "epa_egrid2023_rev1, sheet ST23"),
        ("Gas and marginal bounds", "caiso_gas_2025", "Gas in CAISO's accounting, 2025", a.loc[2025, "implied_gas_kg_per_MWh"], "CAISO's gas CO2 over its gas generation", "caiso_outlook co2 and fuelsource; ch1_carbon_intensity_annual.csv"),
        ("Yardsticks", "guidi_ciso", "CISO in the hyperscale study", GUIDI["ci_ciso_g_per_kwh"], "eGRID2023 rev2 total-output rate used by Guidi et al. (2026)", "guidi2026repo, public/data_BA_level.csv"),
        ("Yardsticks", "guidi_hdc", "The 403 largest US data centers", GUIDI["ci_hdc_g_per_kwh"], "electricity-weighted total-output intensity of the balancing authorities serving them", "guidi2026, abstract"),
        ("Yardsticks", "guidi_us", "United States in the hyperscale study", GUIDI["ci_us_g_per_kwh"], "eGRID2023 rev2 total-output average", "guidi2026, abstract"),
        ("Yardsticks", "finland_2026", "Finland, January to June 2026", FINLAND_G_PER_KWH, "Fingrid consumption factor as shown by Manner (2026)", "manner2026; chapter 1 Finnish benchmarks"),
    ]
    return pd.DataFrame(rows, columns=["group", "key", "factor", "g_per_kwh", "basis", "source"])


def _f(fac: pd.DataFrame, key: str) -> float:
    return float(fac.set_index("key").loc[key, "g_per_kwh"])


def existing_emissions(fac: pd.DataFrame, eg: pd.DataFrame) -> pd.DataFrame:
    """Emissions of today's data center electricity: the statewide 2023 estimate and the CEC's 1,000 MW converted, under the
    factor of the matching year, under eGRID's California rate and under the gas bound; the hyperscale study's California row."""
    dc = pd.read_csv(PROCESSED / "ch1_dc_load_estimates.csv").set_index("group")
    a = dc.loc["A. Statewide estimate"]; b = dc.loc["B. Assumed conversion"]
    caiso25 = float(pd.read_csv(PROCESSED / "ch1_carbon_intensity_annual.csv", index_col=0).loc[2025, "co2_Mt"])
    ca23 = float(eg.set_index("area").loc["California", "co2_mt"])
    rows = []

    def add(item, year, lo, hi, fkey, ref_mt, ref):
        f = _f(fac, fkey)
        rows.append({"item": item, "year": year, "energy_twh_low": lo, "energy_twh_high": hi, "factor_key": fkey, "g_per_kwh": f,
                     "co2_mt_low": lo * f / 1000, "co2_mt_high": hi * f / 1000, "reference_mt": ref_mt, "reference": ref,
                     "share_of_reference_pct_low": 100 * lo * f / 1000 / ref_mt, "share_of_reference_pct_high": 100 * hi * f / 1000 / ref_mt})
    add("EPRI statewide estimate, 2023", 2023, a.low_TWh, a.high_TWh, "caiso_2023", float(pd.read_csv(PROCESSED / "ch1_carbon_intensity_annual.csv", index_col=0).loc[2023, "co2_Mt"]), "CAISO accounting CO2, 2023")
    add("EPRI statewide estimate, 2023", 2023, a.low_TWh, a.high_TWh, "egrid_ca", ca23, "eGRID 2023 California CO2")
    add("CEC 1,000 MW at a 0.80 to 0.95 load factor", 2025, b.low_TWh, b.high_TWh, "caiso_2025", caiso25, "CAISO accounting CO2, 2025")
    add("CEC 1,000 MW at a 0.80 to 0.95 load factor", 2025, b.low_TWh, b.high_TWh, "caiso_flat_2025", caiso25, "CAISO accounting CO2, 2025")
    add("CEC 1,000 MW at a 0.80 to 0.95 load factor", 2025, b.low_TWh, b.high_TWh, "egrid_ca_gas", caiso25, "CAISO accounting CO2, 2025")
    rows.append({"item": f"Hyperscale study, {GUIDI['ca_facilities']} California facilities (May 2024 to April 2025)", "year": 2025, "energy_twh_low": GUIDI["ca_twh"], "energy_twh_high": GUIDI["ca_twh"],
                 "factor_key": "guidi_ciso", "g_per_kwh": GUIDI["ci_ciso_g_per_kwh"], "co2_mt_low": GUIDI["ca_co2_mt"], "co2_mt_high": GUIDI["ca_co2_mt"], "reference_mt": GUIDI["co2_mt_central"],
                 "reference": "the study's 403 facilities", "share_of_reference_pct_low": 100 * GUIDI["ca_co2_mt"] / GUIDI["co2_mt_central"], "share_of_reference_pct_high": 100 * GUIDI["ca_co2_mt"] / GUIDI["co2_mt_central"]})
    return pd.DataFrame(rows)


def case_emissions(fac: pd.DataFrame) -> pd.DataFrame:
    """Emissions of the 2030 data center energy of each counting rule, of the Monte Carlo draws and of the energy gap itself,
    at the 2025 accounting factor and at the gas bound."""
    f_acc, f_gas = _f(fac, "caiso_2025"), _f(fac, "egrid_ca_gas")
    cases = pd.read_csv(PROCESSED / "ch4_demand_cases_2030.csv")
    mc = pd.read_parquet(PROCESSED / "ch4_mc_draws.parquet")
    rows = [{"block": "counting rule", "case": r.case, "energy_twh": r.dc_energy_twh_2030} for r in cases.itertuples()]
    for lab, q in (("Monte Carlo data center energy, 5th percentile", 5), ("Monte Carlo data center energy, median", 50), ("Monte Carlo data center energy, 95th percentile", 95)):
        rows.append({"block": "Monte Carlo", "case": lab, "energy_twh": float(np.percentile(mc.dc_energy_twh, q))})
    for lab, q in (("Energy gap, 5th percentile", 5), ("Energy gap, median", 50), ("Energy gap, 95th percentile", 95)):
        rows.append({"block": "energy gap", "case": lab, "energy_twh": float(np.percentile(mc.gap_energy_twh, q))})
    ub = pd.read_csv(PROCESSED / "ch4_mc_summary.csv"); ub = ub[(ub.metric == "gap_energy_twh") & ub.iepr_case.str.contains("upper", case=False)]
    if len(ub):
        rows.append({"block": "energy gap", "case": "Energy gap, upper bound (low)", "energy_twh": float(ub.p05.iloc[0])})
        rows.append({"block": "energy gap", "case": "Energy gap, upper bound (high)", "energy_twh": float(ub.p95.iloc[0])})
    d = pd.DataFrame(rows)
    d["co2_mt_accounting_2025"] = d.energy_twh * f_acc / 1000
    d["co2_mt_gas_bound"] = d.energy_twh * f_gas / 1000
    return d


def supply_emissions(fac: pd.DataFrame, eg: pd.DataFrame) -> pd.DataFrame:
    """CO2 of in-state gas generation in 2025 and in the three 2030 supply cases at eGRID's California gas rate, with the
    implied intensity of in-state generation; eGRID 2023 as the check row."""
    f_gas = _f(fac, "egrid_ca_gas")
    pp = pd.read_csv(PROCESSED / "ch3_production_projection.csv")
    rows = []
    for col, g in pp.groupby("column", sort=False):
        gas = float(g[g.resource == "Natural gas"].twh.iloc[0]); other = float(g[g.resource == "Other thermal"].twh.sum()); tot = float(g.twh.sum())
        rows.append({"case": col, "gas_twh": gas, "other_thermal_twh": other, "total_twh": tot, "gas_co2_mt": gas * f_gas / 1000, "g_per_kwh_of_generation": gas * f_gas / tot})
    ca = eg.set_index("area").loc["California"]
    rows.append({"case": "2023 check: eGRID's gas generation at the same rate", "gas_twh": ca.gas_generation_twh, "other_thermal_twh": np.nan, "total_twh": ca.net_generation_twh,
                 "gas_co2_mt": ca.gas_generation_twh * f_gas / 1000, "g_per_kwh_of_generation": ca.gas_generation_twh * f_gas / ca.net_generation_twh})
    rows.append({"case": "2023 check: eGRID's CO2 of all California plants", "gas_twh": ca.gas_generation_twh, "other_thermal_twh": np.nan, "total_twh": ca.net_generation_twh,
                 "gas_co2_mt": ca.co2_mt, "g_per_kwh_of_generation": ca.total_output_g_per_kwh})
    return pd.DataFrame(rows)


def trajectory_emissions(fac: pd.DataFrame) -> pd.DataFrame:
    """Data center energy of the CED 2025 Planning and Local Reliability trajectories (existing use plus the forecast additions)
    in 2025, 2030, 2035 and 2040, at the 2025 accounting factor held constant and at the gas bound."""
    f_acc, f_gas = _f(fac, "caiso_2025"), _f(fac, "egrid_ca_gas")
    sh = pd.read_csv(PROCESSED / "ch4_dc_share_trajectory.csv")
    sh = sh[sh.series.str.startswith("CED 2025") & sh.year.isin([2025, 2030, 2035, 2040])].copy()
    sh["scenario"] = sh.series.str.extract(r"CED 2025 (.*?):")[0]
    out = sh[["scenario", "year", "dc_total_low_twh", "dc_total_mid_twh", "dc_total_high_twh"]].copy()
    for k, f in (("accounting_2025", f_acc), ("gas_bound", f_gas)):
        out[f"co2_mt_low_{k}"] = out.dc_total_low_twh * f / 1000; out[f"co2_mt_high_{k}"] = out.dc_total_high_twh * f / 1000
    return out.reset_index(drop=True)
