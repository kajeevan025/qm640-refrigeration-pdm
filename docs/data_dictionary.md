# Data Dictionary

Full column-by-column description of the ORNL Supermarket Refrigeration FDD Dataset
(Sun et al., 2021), inspected in `notebooks/00_download_and_inspect.ipynb` and loaded by
`src/data_loader.py`. Downloaded 2026-07-28 via the figshare API
(`https://api.figshare.com/v2/articles/13232627`), DOI 10.6084/m9.figshare.13232627,
licensed CC BY 4.0.

## Files

The figshare record contains 12 files: 11 data CSVs and one reference plotting script
(`DataProcess.py`, not analysis data — saved to `data/raw/scripts/` for provenance only).
This corrects the synopsis's initial assumption of "12 CSVs, six faults each paired with
its own baseline" — the real layout is **5 fault-free baseline runs** (`BaselineTestA`–`E`)
and **6 imposed-fault runs**, not a strict 1:1 pairing.

| File | Rows | Fault label assigned | Approx. duration |
|---|---:|---|---|
| BaselineTestA.csv | 81,204 | Normal | ~24 h |
| BaselineTestB.csv | 81,341 | Normal | ~24 h |
| BaselineTestC.csv | 81,274 | Normal | ~24 h |
| BaselineTestD.csv | 81,363 | Normal | ~24 h |
| BaselineTestE.csv | 81,249 | Normal | ~24 h |
| Fault1_DisplayCaseDoorOpen.csv | 81,234 | DisplayCaseDoorOpen | ~24 h |
| Fault2_IceAccumulation.csv | 26,395 | IceAccumulation | ~7-8 h (shorter test) |
| Fault3_EvapValveFailure.csv | 81,280 | EvapValveFailure | ~24 h |
| Fault4_MTEvapFanFailure.csv | 81,238 | MTEvapFanFailure | ~24 h |
| Fault5_CondAPBlock.csv | 81,094 | CondAPBlock | ~24 h |
| Fault6_MTEvapAPBlock.csv | 81,237 | MTEvapAPBlock | ~24 h |
| **Total** | **838,909** | 7 classes (1 normal + 6 fault) | Jul 13 – Nov 9, 2019 |

## Structure and cleaning applied

- Each raw file has **185 columns**: `Timestamp` + 184 numeric sensor/derived channels.
- **21 columns are 100% empty in every run** (confirmed by inspecting all 11 files) —
  unused placeholders in ORNL's logging template (`EER`, `EERA`, `EnergyBalance`,
  `Tsetpt`, `RHsetpt`, `TstatSuc`, `TstatCondExit`, `TstatDisc`, `TstatSubClExit`,
  `CapaAirside`, `CapaRefrside`, `AirHRet`, `AirHSup`, `RefHSct`, `RefHLiq`,
  `SubClComCond`, `SubcoolCond1`, `SubcoolCond2`, `SuncoolLiq`, `SupHEvap1`, `SupHEvap2`).
  These are dropped by `load_raw_csvs`.
- One spacer column (`Unnamed: 161`, blank in the source spreadsheet) is also dropped.
- **Data quality issue found and fixed:** `BaselineTestB.csv` has a duplicate CSV
  header — the column meant to read `T-MT_BPHX_C02_EXIT` is a second, misnamed copy of
  `T-LT_BPHX_C02_EXIT`, which pandas silently renames to `T-LT_BPHX_C02_EXIT.1` on read.
  `src/data_loader._fix_duplicate_header` renames it back so the column aligns with the
  other 10 runs.
- **DAQ sentinel/open-circuit values found and fixed:** 11 numeric columns contain
  physically impossible readings between -9,001 and -101,156 (e.g. a "temperature" of
  -98,590°F) — an open-circuit/disconnected-thermocouple artifact, not a real value.
  `src/data_loader._replace_sentinels` converts anything below `SENTINEL_THRESHOLD`
  (-9,000) to NaN. 7 of those 11 columns (3 spare channels, both BPHX flow meters, and 2
  more spare/EEV channels) turn out to be 100% sentinel and are dropped entirely; 4
  columns retain genuine partial missingness afterward (see below).
- Sampling interval is confirmed **1 second for the large majority of rows**, with
  occasional gaps up to 3 seconds — consistent with the "1–3 second" logging rate
  reported by Sun et al. (2021).
- **158 usable columns remain** after dropping the 21 always-empty columns, the 1 spacer
  column, and the 7 fully-sentinel columns (185 - 21 - 1 - 7 = 156 sensor/timestamp columns,
  plus `source_run` and `fault_label` added by the loader = 158 total). Of those 158, 4
  columns retain genuine missing
  values after sentinel cleaning: `T-GC-Out` (41.2%), `T-BP-EEVin` (9.9%),
  `T-GC-Fan1-In` (3.3%), and `T-LTcase-EEVout` (<0.01%) — a real, not-yet-imputed gap
  documented in the interim report's Interim Limitations section. All other columns are
  fully populated (838,909 of 838,909 rows).

## Representative variables

| Variable (representative) | Type | Description |
|---|---|---|
| `Timestamp` | Datetime | Sample time; parsed to pandas datetime; 1–3 second logging interval. |
| `source_run` | Categorical | Filename stem of the originating CSV (added by `src/data_loader.py`). |
| `fault_label` | Categorical | Normal or one of 6 fault types, mapped from `source_run` (added by `src/data_loader.py`). |
| `W_MT-COMP1`, `W_MT-COMP2`, `W_MT-COMP3` | Numeric | Medium-temperature compressor rack power draw, units 1–3 (W). |
| `W_LT-COMP1`, `W_LT-COMP2` | Numeric | Low-temperature compressor power draw, units 1–2 (W). |
| `W-CONDENSOR` | Numeric | Condenser (gas cooler) fan power draw (W). |
| `M-MTcooler`, `M-LTcooler`, `M-CompRack` | Numeric | Refrigerant mass flow rate — MT circuit, LT circuit, compressor rack. |
| `P-MTcase-SUC`, `P-LTcase-SUC` | Numeric | Compressor suction pressure, MT/LT circuits. |
| `P-MTcase-LIQ`, `P-LTcase-LIQ` | Numeric | Liquid-line pressure, MT/LT circuits. |
| `P-GC-IN`, `P-FlashTank` | Numeric | Gas-cooler inlet pressure; flash-tank pressure (transcritical CO₂ cycle). |
| `T-MT-COMP1-SUC` … `T-LT-COMP2-DIS` | Numeric | Compressor suction/discharge refrigerant temperature, per unit. |
| `T-GC-In`, `T-GC-Out`, `T-GC-Fan1/2-In/Out` | Numeric | Gas-cooler (condenser) air-side inlet/outlet temperatures. |
| `T-LTcase-Sup`, `T-LTcase-Ret` | Numeric | LT display case supply / return air temperature — key spoilage-risk indicators. |
| `T-MTCase-Sup`, `T-MTCase-Ret` | Numeric | MT display case supply / return air temperature. |
| `T-LTcase-Suc`, `T-MTCase-Suc` | Numeric | Evaporator suction-line temperature, LT/MT circuits. |
| `T-101` … `T-516` | Numeric | 80-sensor product/shelf temperature array (5 zones × 16 positions) inside the display cases — the direct proxy for food-safety temperature excursion. |
| `T-LT_BPHX_*`, `T-MT_BPHX_*` | Numeric | Brazed-plate heat exchanger (secondary loop) inlet/outlet temperatures. |
| `F-LT-BPHX`, `F-MT-BPHX` | Numeric | Secondary-loop flow rate, LT/MT circuits. |
| `SupHCompSuc`, `SupHCompDisc` | Numeric | Compressor suction/discharge superheat (calculated). |

Full 158-column list is reproducible from `notebooks/00_download_and_inspect.ipynb`
(`pd.read_csv(path, nrows=0).columns`) — not duplicated here to keep this dictionary
maintainable; the categories above cover every naming pattern present in the data
(`W_`/`W-` = power, `P-` = pressure, `T-` = temperature, `M-` = mass flow, `F-` = flow,
`Sup`/`Sub` = superheat/subcooling).
