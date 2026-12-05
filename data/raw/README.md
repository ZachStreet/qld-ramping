# Raw data

## post_by_hospital_monthly_2023-2026.csv

Monthly Patient Off-Stretcher Time (POST) and lost minutes per ambulance for Queensland's 26 largest public EDs, January 2023 to September 2026.

- **Source:** Queensland Health, *Our Performance* website (performance.health.qld.gov.au), facility emergency care pages. There is no open-data download for POST, so it was exported from the site's embedded Power BI report with `src/scrape_post_powerbi.js`.
- **Pulled:** 5 December 2026.
- **Shape:** long format, 3,510 rows = 26 hospitals × 45 months × 3 metrics. No missing values.
- **Columns:** `metric, area, year, month, value`
  - `pct30`: % of Code 1 and 2 ambulance patients moved off the stretcher within 30 minutes. Ramping rate = 100 − pct30.
  - `n30`: number of patients moved off the stretcher within 30 minutes.
  - `lostmin`: average lost minutes per ambulance (minutes beyond the 30-minute target).
- **Arrivals:** not exported directly. They can be estimated as `n30 / (pct30 / 100)`, accurate to about ±0.1% because `pct30` is rounded to one decimal place.
- **Names:** `area` uses the report's short names ("Princess Alexandra", "Prince Charles", "Mater") and needs mapping to the ED dataset's full names.

### Checks done

- The arrival-weighted top-26 POST for Apr, May and Jun 2026 (65.6%, 64.6%, 63.5%) matches the site's own top-26 series (65.5%, 64.5%, 63.5%) to within 0.1.
- The quarter's ramping rate works out at 35.4%, against 35.5% in the Queensland Health media release "Ambulance ramping down to six-year low".
- The same calculation for Apr–Jun 2025 gives 42.6%, but that release quotes 44.8% for "the same period last year". **Explained:** 44.8% matches the single month of June 2025 (44.75% here, shown as 44.7%; the gap is rounding in the reconstructed arrivals), not the quarter. The release's Gold Coast claim ("plunged 32.7 percentage points to 16.7 per cent in June") works the same way: Gold Coast University and Robina combined go from 49.4% in June 2025 to 16.7% in June 2026 as single months. See "Checking the media release" in the main README.
- Mount Isa is at or near 100% with 0 lost minutes in many months. That's plausible for a small hospital, not an error.

## ed_quarterly_all_triage_2023-03_to_2026-06.csv

Quarterly ED performance (all triage categories) for the 26 hospitals plus the statewide total (code 99999), March 2023 to June 2026. That's 378 rows, 27 per quarter.

- **Source:** Queensland Health, [Emergency departments – quarterly data](https://www.data.qld.gov.au/dataset/emergency-departments-quarterly-data), the 14 CSV files from Mar 2023 to Jun 2026 (pulled 5 Dec 2026; Sep 2026 not yet published).
- **Extraction:** from each file, the rows with triage = ALL for the 27 codes, keeping attendances, % seen on time, median wait, % admitted, % admitted within 4 hours, and % of ED stays within 4 hours. Codes were read as integers because some files zero-pad them ("00011").
- **Checks:** column sums matched the source files exactly. The 286 hospital-quarters that overlap with the earlier ED project (Mar 2023 – Sep 2025) are identical on every column compared.

## ed_major_eds_from_qld-ed-performance.csv

Quarterly ED performance for the same 26 hospitals, Dec 2020 to Sep 2025, from the qld-ed-performance project (`data/processed/major_eds.csv`).
