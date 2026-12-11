# Data notes

The report refers to this file for two things: the limits of the data, and the source of each number
that appears in the text but on no figure or table. File names are in `data/processed/` unless a path
is given. Manifest ids are rows of `data/raw/manifest.csv`.

## Limits of the data

- **Demand definitions.** EIA-930 demand for CAISO includes battery charging and pumping. CAISO's own
  demand excludes charging. The hourly table keeps both (`demand`, `demand_ex_storage`).
- **EIA-930 artifacts.** Hours in which EIA demand is below 85 percent of CAISO demand plus charging, or
  under 5 GW, are set to missing (`ch1_eia930_flagged_hours.csv`). Annual energy is the mean of valid
  hours times calendar hours.
- **EIA-930 gaps.** CISO interchange is absent from July 2 to November 3, 2024, and hydro for parts of
  2019 and 2020. Both are filled from CAISO's five-minute series with a per-year linear calibration
  (`ch1_eia930_fill_log.csv`).
- **Natural gas.** EIA's CISO gas series is not comparable across December 2023
  (`ch1_gas_series_comparability_monthly.csv`).
- **Prices.** CAISO OASIS serves hourly day-ahead prices from July 2023 onward, so the full price years
  are 2024 and 2025.
- **Imports.** The CEC's statewide net-import series ends in 2024. CAISO net interchange from EIA-930 is
  the proxy for 2025 and 2026.
- **Preliminary 2026 values.** EIA-923 through June 2026 and EIA-860M of July 2026 are preliminary. The
  August 2026 EIA-860M file was not published at the freeze.
- **Existing data center load.** No metered statewide total exists. The report gives four estimates with
  different bases and years (`ch1_dc_load_estimates.csv`).
- **Energization requests.** Tier totals are aggregates reported by the utilities. Only SCE publishes
  projects. The utility rows of the CEC memo's Table 1 sum to 23,278 MW against the published 23,277 MW.
- **Census construction series.** National only, nominal dollars, seasonally adjusted annual rate.
- **ERCOT.** Queue stocks are transcribed from ERCOT decks, newsletters and operational overviews. Each
  value carries its manifest id in `src/ch4_gap.py`.
- **Finland.** Fingrid's emission-factor datasets need an API key, so the two Finnish emission factors
  are quoted from the cited slides.
- **Mirror.** The Duke study is the copy filed in an Illinois Commerce Commission docket
  (`duke_rethinking_load_growth_2025_mirror`).
- **Manifest.** A source fetched twice has two rows. The code uses the latest access date.
- **Carbon chapter (code chapter 5, report chapter 6).** Emission factors are averages: CAISO's accounting
  intensity of demand (imports at the default factor, net of exports) and eGRID 2023 revision 1 total-output
  rates (generation inside the area, no imports). The marginal bound is eGRID's California gas rate; it is a
  bound, not a dispatch model. The 2030 cases are evaluated at the 2025 factor held constant. eGRID reports
  emissions in short tons; `ch5_carbon_egrid2023.csv` and `ch1_egrid_camx_2023.json` convert them to metric
  tons (the CAMX total is 42.9 Mt, not the 47.3 short tons printed before 2026-11-22). The hyperscale study
  (Guidi et al. 2026) used eGRID 2023 revision 2, so its CISO rate is 168 g/kWh against 171 here.

## Numbers that appear only in the text

| Number in the text | Source |
|---|---|
| EPRI 9,331,619 MWh and 3.70 percent (2023) | EPRI, *Powering Intelligence* (2024), state table, pp. 13 and 28; `ch1_dc_load_estimates.csv` |
| SVP sales 4.48 TWh; data center shares 55, 53 and 60 percent; utilization 64 to 67 percent | `ch1_svp_fact_sheets.csv`; SVP Assembly presentation (Jan 2026); SVP data center page; CalMatters (Feb 2025); SVP IRP 2025 |
| Gas series: 0.1 TWh per month match, 0.7 to 1.8 TWh per month after December 2023, 20 and 25 TWh in 2024 and 2025 | `ch1_gas_series_comparability_monthly.csv` |
| Accounting intensity 242 g/kWh (2023); eGRID 198 | `ch1_carbon_intensity_annual.csv`; `ch1_egrid_camx_2023.json` |
| Hourly EIA-930 peak 51,104 MW | `ch1_ciso_annual_summary.csv` |
| PG&E 1.5 GW in final engineering; SCE 80, 200 and 400 MW (Feb 2025); SCE database 3,137 MW cancelled; 5,828 MW (summer 2025) | docket TN 261964 p. 3; TN 261975 p. 3; TN 268459; CEC preliminary deck p. 6; `ch2_tier_vintages.csv` |
| Vintage detail: 5,808 and 963 MW (Dec 2024); 11,668, 1,375, 10,080 MW (summer 2025); workshop-copy labels 1,382 and 2,492 MW; 14,747 and 4,624 MW (Dec 2025); PG&E 3,880 MW | `ch2_tier_vintages.csv`; CEC preliminary deck pp. 6-7; TN 267165 pp. 7-8; CEC memo Table 1; TN 272065 p. 9 |
| IEPR denominators 46,479 and 50,498 MW; 263 and 298 TWh; 12.1 TWh of data center deliveries | `ch2_rq1_denominators.json`; `ch2_ced2025_planning_totals.csv` |
| Energy equivalent 107 TWh, 3.1 times statewide energy growth (3.4 times the peak growth at 67 percent utilization) | `ch2_rq1_table.csv` |
| Census forecast medians and bands | `ch2_census_forecast_arima.csv`; `ch2_census_forecast_ets.csv` |
| Epoch sites and 15.2 GW | `ch2_epoch_timeline.csv` |
| Completion timing: 39, 63, 82 and 87 percent of completed megawatts within one, two, four and five years; planned lead 0.9 and 1.9 years | `ch3_completion_by_years_summary.json` |
| 13 to 19 percent of interconnection requests reaching operation | Berkeley Lab, *Queued Up* (2026 edition) |
| 15,591 MW of applications and inquiries | 6,987 plus 8,604 MW, `ch4_ca_tiers.csv` |
| Hyperscale study: 403 facilities, May 2024 to April 2025; 82 TWh (68 to 99); 25.7 Mt (21 to 31); 1.8 percent of US electricity; 54 percent fossil; 314 and 348 g/kWh; California 3 facilities, 0.52 TWh, 0.087 Mt at 168 g/kWh | Guidi et al. (2026), Nature Sustainability, abstract; the study's public exports `public/data_state_level.csv` and `public/data_BA_level.csv` (GitHub gianguidi/hyperscale-emissions, tag v0.3.1-round3-final); constants in `src/ch5_carbon.py` |
| Bolivia or Denmark; about 0.5 percent of US CO2 | New York Times, 16 November 2026, opening paragraphs (article paywalled; quoted as forwarded) |
| Within 3 percent (168 against 171 g/kWh); within 4 percent (422, 435, 437 g/kWh); a little more than half (171 of 314); less than a tenth (2.3 of 25.7 Mt) | ratios of `ch5_carbon_intensities.csv` and `ch5_carbon_existing.csv` |
| Diablo Canyon's 17.9 TWh served by gas: 7.5 Mt; case C generates 27 TWh less than case B; 4.2 GW of gas retires in case C | 17.885 TWh (`ch3_production_projection.csv`) times 421.7 g/kWh; 230.8 minus 204.1 TWh; 4,158 MW (`ch3_cases_2030.csv`, gas retirements) |
