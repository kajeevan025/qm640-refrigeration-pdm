Data Analytics Capstone

Predictive Maintenance for Supermarket Refrigeration Systems: Detecting Faults Early to
Reduce Food Spoilage and Downtime through Machine Learning

Interim Report

Jeevan K A

Walsh College

QM640: Data Analytics Capstone

Mentor: Vikas S

3rd Term

July 28, 2026

---

**GitHub Repository:** https://github.com/kajeevan025/qm640-refrigeration-pdm — all data-acquisition code, cleaning pipeline, notebooks, figures, and this report are version-controlled here (see Appendix C for reproduction steps).

## Introduction

### Background and Context

Refrigeration is the operational backbone of modern food retail. In a typical supermarket,
the refrigeration system is the single largest consumer of electricity, accounting for an
estimated 40 to 60 percent of total store electricity use and roughly 2 to 3 percent of all
energy consumed by commercial buildings in the United States (Sun et al., 2021). Beyond its
energy footprint, refrigeration directly preserves perishable inventory. When a refrigeration
unit degrades or fails, the consequences are immediate and costly: temperature excursions
accelerate spoilage of chilled and frozen goods, food that can no longer be sold safely must
be discarded, and emergency technician dispatch incurs premium repair charges. The Food and
Agriculture Organization of the United Nations estimates that approximately 14 percent of the
world's food is lost between harvest and retail (FAO, 2019), and a meaningful share of
retail-stage loss is attributable to cold-chain and in-store equipment failures.

The stakeholders affected by refrigeration reliability form a clear operational chain: store
associates who triage alarms and rising case temperatures, field technicians who diagnose and
repair equipment (often after failure), facility and maintenance managers who own the
trade-off between preventive servicing and reactive firefighting, and customers who
experience the downstream effects through product availability and quality. The efficiency of
this chain hinges on one question: can a fault be detected early enough for a technician to
intervene before goods are lost?

Machine learning has become the dominant analytical engine for fault detection and
diagnostics (FDD). Systematic reviews consistently identify ensemble tree methods,
particularly Random Forests and gradient-boosting variants, as robust performers across
heterogeneous sensor data (Carvalho et al., 2019; Jardine et al., 2006). Two gaps persist for
supermarket refrigeration specifically: published work rarely translates detections into a
business-impact estimate, and practitioners require interpretable outputs rather than opaque
scores (Lundberg & Lee, 2017). This project addresses both gaps using entirely public data.

### Problem Statement

Supermarket refrigeration maintenance today is predominantly reactive or calendar-based,
meaning faults are frequently detected only after case temperatures have already risen and
perishable inventory has already begun to spoil. This late detection triggers a cascade of
avoidable costs — discarded product, emergency after-hours repair premiums, extended
equipment downtime, and wasted energy from degraded units running inefficiently. While
machine-learning FDD is established in principle, there is a gap in openly reproducible work
that (a) detects and diagnoses refrigeration faults from operating conditions using
interpretable models, (b) provides early, label-free anomaly warnings suitable for a store
setting, and (c) explicitly links model performance to the financial impact of spoilage and
downtime avoided. This project addresses that gap.

### Purpose of the Study

The purpose of this study is to design, build, and evaluate an interpretable fault-detection
and predictive-maintenance framework for supermarket refrigeration using publicly available
sensor data. The study is simultaneously predictive, classificatory, explanatory, and
prescriptive: it detects and classifies whether — and which — refrigeration fault is present
from operating conditions, explains which conditions drive that risk using
model-interpretability techniques, detects anomalous readings as early-warning signals without
relying on fault labels, and quantifies the estimated spoilage and downtime cost avoided by
shifting from reactive to predictive maintenance. The intended outcome is a validated
analytical blueprint that a retail facility team could adopt as an early-warning decision aid.

### Scope, Research Questions, and Hypotheses

The scope of this study is a publicly reproducible fault-detection and
predictive-maintenance analysis for supermarket refrigeration systems. All data, code, and
results are drawn from and published to open sources; no proprietary or employer-internal
data is used, and no Kaggle data is used, in compliance with the course data policy. The
study is organized around four research questions, each paired with an explicit hypothesis:

- **RQ1** — Which refrigeration operating conditions (compressor suction/discharge
  pressure and temperature, evaporator superheat, compressor power, condenser fan power, and
  evaporator air-temperature difference) are most strongly associated with the presence of a
  fault? **H1:** Evaporator superheat, suction pressure, and evaporator air-temperature
  difference are significantly associated with fault presence.
- **RQ2** — Can a machine-learning classifier detect and diagnose refrigeration faults
  accurately, and do gradient-boosting models (XGBoost, LightGBM) outperform a
  logistic-regression baseline? **H2:** Gradient-boosting classifiers achieve a
  significantly higher F1-score and ROC-AUC than a logistic-regression baseline.
- **RQ3** — Can anomalous sensor readings be detected without fault labels to serve as an
  early-warning signal before a temperature excursion becomes a spoilage event? **H3:**
  Isolation-Forest anomaly scores are significantly higher during fault intervals than
  during baseline operation.
- **RQ4** — What is the estimated financial impact — spoilage, energy, and downtime cost
  avoided — of a predictive-maintenance policy compared to a reactive baseline? **H4:** A
  predictive-maintenance policy produces a positive net cost saving relative to a reactive
  baseline across a realistic range of spoilage- and repair-cost parameters.

---

## Interim Project Status (Progress Snapshot)

**Completed:**

- Synopsis approved; problem statement, purpose, scope, and all four research
  questions/hypotheses finalized
- ORNL dataset acquired programmatically via the figshare API; all 11 raw CSVs downloaded
  and verified
- Two rounds of real data-quality issues found and fixed: a duplicate CSV header
  (`BaselineTestB.csv`) and DAQ open-circuit sentinel values across 11 columns
- Cleaning pipeline (`src/data_loader.py`) implemented and unit-tested; cleaned dataset
  (838,909 rows x 158 columns) assembled and saved
- Feature engineering implemented: `lt_air_temp_diff`, `mt_air_temp_diff`, `fault_binary`
- Preliminary EDA figures generated (record count, temperature distribution)
- Preliminary binary fault-detection baseline run across 4 models (Logistic Regression,
  Random Forest, XGBoost, LightGBM) on a genuinely held-out fault-type test set
- Project environment fully configured, including resolving the `libomp` dependency
  required by `xgboost`/`lightgbm`

**In Progress:**

- RQ1 full statistical analysis (correlation matrix, multivariable logistic regression,
  VIF, chi-square subsystem test)
- Feature-set expansion beyond the 8 preliminary predictors; time-block cross-validation
  design (see Interim Limitations)

**Pending:**

- RQ2 full 7-class fault diagnosis with hyperparameter tuning and SHAP interpretation
- RQ3 unsupervised anomaly detection (Isolation Forest / Local Outlier Factor)
- RQ4 cost-impact model and sensitivity analysis
- Final report consolidation and decision-support dashboard recommendation

---

## Literature Survey

### Literature Review Approach

Sources were identified through targeted searches on Google Scholar, IEEE Xplore,
ScienceDirect, and Nature's *Scientific Data*, using combinations of the keywords
*predictive maintenance*, *fault detection and diagnostics*, *refrigeration*,
*supermarket*, *gradient boosting*, *isolation forest*, *SHAP / model interpretability*,
and *food loss and waste*. Inclusion criteria favored (a) peer-reviewed venues, (b)
foundational algorithm papers that this project directly implements (Random Forest,
XGBoost, LightGBM, Isolation Forest, SHAP), and (c) domain-specific FDD or food-loss
sources, prioritizing work from the last decade unless a source was foundational
regardless of age (e.g., Breiman, 2001). Twelve sources met these criteria and are
summarized in Table 1.

The literature underpinning this study clusters into four themes: (1) maintenance
paradigms and the case for predictive maintenance, (2) machine-learning algorithms for
fault detection and diagnostics, (3) model interpretability, and (4) food-loss economics
for the cost model. Across all four, two gaps recur — detections are rarely translated
into a business-impact estimate, and practitioner-facing interpretability is often an
afterthought — which this study is designed to address directly.

*Table 1. Literature Survey Sources*

| # | Author/Year | Domain | Dataset | Method(s) | Findings | RQ Linkage |
|---|---|---|---|---|---|---|
| 1 | Breiman (2001) | Statistical learning | N/A (algorithmic) | Bagged decision-tree ensemble | Introduced Random Forests with built-in feature-importance estimation | RQ1, RQ2 |
| 2 | Carvalho et al. (2019) | Predictive maintenance, review | Survey of 100+ published PdM studies | Systematic literature review | Ensemble trees (RF, gradient boosting) are the most robust FDD performers across industries | RQ2 |
| 3 | Chen & Guestrin (2016) | Gradient boosting | N/A (benchmarked on public ML datasets) | XGBoost (regularized gradient-boosted trees) | Scalable, regularized boosting outperforms earlier boosting implementations | RQ2 |
| 4 | FAO (2019) | Food loss/waste economics | Global food loss and waste survey data | Descriptive statistics, valuation | ~14% of food is lost between harvest and retail; supplies loss-valuation benchmarks | RQ4 |
| 5 | Granderson et al. (2020) | Building/HVAC FDD | LBNL Building Fault Detection dataset | Dataset publication + benchmarking | Openly licensed, labeled building-fault dataset for FDD algorithm testing | RQ2, RQ3 (robustness check) |
| 6 | Jardine, Lin, & Banjevic (2006) | Machinery diagnostics/prognostics | N/A (review) | Literature review | Frames the reactive/preventive/predictive maintenance evolution and CBM techniques | RQ4 (framing) |
| 7 | Katipamula & Brambley (2005) | Building-system FDD | N/A (review) | Taxonomy/review | Establishes FDD method taxonomy and terminology for building/HVAC systems | RQ1 (framing) |
| 8 | Ke et al. (2017) | Gradient boosting | N/A (benchmarked on public ML datasets) | LightGBM (histogram-based, leaf-wise boosting) | Faster training with comparable/better accuracy than prior GBDT implementations | RQ2 |
| 9 | Liu, Ting, & Zhou (2008) | Unsupervised anomaly detection | N/A (benchmarked on public anomaly datasets) | Isolation Forest | Tree-based isolation is an efficient, label-free anomaly-scoring method | RQ3 |
| 10 | Lundberg & Lee (2017) | Model interpretability | N/A (algorithmic) | SHAP (Shapley additive explanations) | Unified, game-theoretic framework for explaining any model's predictions | RQ2 |
| 11 | Sun et al. (2021) | Refrigeration FDD | ORNL transcritical CO2 supermarket refrigeration rig (this study's primary dataset) | Experimental fault injection + dataset publication | Describes the test rig, 6 imposed faults, and energy-use context this study builds on | RQ1-RQ4 (primary data source) |
| 12 | Susto et al. (2015) | Predictive maintenance | Semiconductor manufacturing sensor data | Multiple-classifier comparison (SVM ensemble) | Comparing multiple classifiers improves PdM prediction over any single classifier | RQ2 |

**Maintenance paradigms.** Jardine et al. (2006) and Katipamula & Brambley (2005) together
trace the evolution from reactive to preventive to predictive maintenance and supply the
FDD terminology used throughout this report. They ground the Introduction's argument that
predictive maintenance — sensor-driven, not calendar-driven — is the appropriate paradigm
for refrigeration, where the cost of a missed fault (spoilage) is high and asymmetric.

**Machine-learning algorithms for FDD.** Breiman (2001), Chen & Guestrin (2016), and Ke et
al. (2017) supply the three tree-based algorithm families (Random Forest, XGBoost,
LightGBM) compared in RQ2, while Carvalho et al.'s (2019) review and Susto et al.'s (2015)
multi-classifier study justify comparing several algorithms rather than committing to one a
priori. Liu et al. (2008) supplies the unsupervised counterpart (Isolation Forest) used for
RQ3's label-free anomaly detection.

**Model interpretability.** Lundberg & Lee (2017) directly addresses the "opaque score" gap
named in the Introduction — SHAP is the planned interpretability layer for whichever RQ2
classifier performs best, so facility managers get an actionable "why," not just a
probability.

**Food-loss economics and generalizability.** FAO (2019) supplies the spoilage-valuation
parameters for RQ4's cost model, while Granderson et al.'s (2020) LBNL dataset is retained
as an external robustness check — applying the RQ2 pipeline to a second, independent FDD
dataset, time permitting, would test whether findings generalize beyond this single CO2 rig
(see Interim Limitations).

---

## Research Design and Methodology

### 4.1 Choice of Models with Justification

**Model 1 — Logistic Regression (baseline).** Chosen as the interpretable statistical
baseline for both RQ1 (Wald tests, odds ratios) and RQ2 (performance benchmark).
*Justification:* coefficients are directly interpretable as log-odds, addressing the
practitioner-facing interpretability gap named in the Introduction, and it is the reference
point against which H2 tests gradient boosting.

**Model 2 — Random Forest.** Chosen as an interpretable, feature-importance-yielding
ensemble well suited to the many correlated numeric sensor channels in this dataset
(Breiman, 2001). *Justification:* robust to multicollinearity and requires minimal tuning,
making it a strong sanity-check ensemble alongside the boosting models.

**Model 3 — XGBoost.** Chosen as the primary gradient-boosting candidate per the FDD
literature (Chen & Guestrin, 2016; Carvalho et al., 2019). *Justification:* regularized
boosting typically achieves the strongest raw predictive performance on structured/tabular
sensor data, directly testing H2.

**Model 4 — LightGBM.** Chosen as a second, faster gradient-boosting implementation (Ke et
al., 2017). *Justification:* histogram-based leaf-wise growth scales well to the 838,909-row
dataset and cross-checks XGBoost, guarding against a result that is an artifact of one
specific boosting implementation rather than boosting in general.

**RQ3 (unsupervised).** Isolation Forest, with a Local Outlier Factor comparison (Liu et
al., 2008), is trained exclusively on fault-free baseline rows and evaluated against known
fault intervals, using the silhouette score and elbow-method logic adapted to anomaly-score
thresholding rather than clustering directly.

### 4.2 Statistical Methods in Research Design

Descriptive statistics (central tendency, dispersion, and distribution visualization) ground
the exploratory phase already underway (see Preliminary Exploratory Findings below).
Inferential statistics — hypothesis testing with p-values and 95% confidence intervals —
support RQ1's driver analysis. Multivariable logistic regression (simple predictor and
multi-predictor forms), with Wald tests, odds ratios, and variance-inflation-factor (VIF)
multicollinearity checks, is the primary RQ1 tool; AIC/BIC support model comparison. Model
evaluation for RQ2/RQ3 uses accuracy, precision, recall, F1-score, and ROC-AUC (formulas in
the Evaluation Metrics section below), and for RQ4 the primary metric is Net Cost Saving.
Statistical significance tests (Mann-Whitney U for RQ3, chi-squared for the
fault-type-versus-subsystem association in RQ1) round out the design.

### 4.3 Research Framework Design

The end-to-end pipeline runs: raw CSV ingestion -> cleaning and labeling
(`src/data_loader.py`) -> feature engineering (`src/features.py`) -> RQ1 statistical modeling
(`src/stats_models.py`) -> RQ2 supervised classification (`src/classifiers.py`) -> RQ3
unsupervised anomaly detection (`src/anomaly.py`) -> RQ4 cost modeling (`src/cost_model.py`)
-> shared evaluation utilities (`src/evaluation.py`). Each stage is implemented as an
importable module and exercised from a paired notebook (`notebooks/00`-`04`), keeping the
pipeline auditable and reproducible rather than notebook-only. Experiment design for RQ2
uses run-grouped train/validation/test splits (holding out entire CSV runs, not random rows)
so that autocorrelated timestamps from the same run never leak across splits.

### 4.4 Data Collection and Preparation — Progress to Date

This section reports genuine progress completed since the synopsis, replacing planned steps
with what was actually done; the resulting dataset's records, variables, and access paths
are detailed in the Data Description section that follows.

**Data acquisition.** The ORNL Supermarket Refrigeration FDD dataset (Sun et al., 2021) was
retrieved programmatically via the figshare API
(`https://api.figshare.com/v2/articles/13232627`, DOI 10.6084/m9.figshare.13232627, CC BY
4.0) rather than through manual browser downloads, so that data acquisition is scripted,
versioned, and re-runnable — minimizing redundant manual steps and the risk of silently
using a stale or partially-downloaded copy. This corrected an assumption carried from the
synopsis: the figshare record actually contains **11 data CSVs** (5 fault-free baseline
runs, `BaselineTestA`-`E`, and 6 imposed-fault runs), plus one reference plotting script
(`DataProcess.py`, not analysis data), rather than "12 CSVs of six paired baseline/fault
runs."

**Data quality issues found and corrected.** Direct inspection in
`notebooks/00_download_and_inspect.ipynb` surfaced two rounds of concrete data-quality
problems that would otherwise have silently degraded accuracy — a duplicate CSV header in
`BaselineTestB.csv` and DAQ open-circuit sentinel values across 11 columns — both detailed
in the Data Cleaning Log below. Environment setup was also completed: a project virtual
environment (`.venv`, Python 3.14) with `pandas`, `numpy`, `scikit-learn`, `scipy`,
`statsmodels`, `shap`, `matplotlib`, `seaborn`, `xgboost`, and `lightgbm` all installed and
verified (the latter two required installing the `libomp` OpenMP runtime via Homebrew, now
resolved).

**Revised note on effective sample size.** The synopsis anticipated "tens of thousands" of
independent operating segments; the real data contains exactly **11 distinct runs** (5
normal, 6 fault). At the row level, 838,909 observations comfortably exceed every
per-question minimum from the sample-size calculation (Table 2). However, because run-aware
validation (splitting by run, not by row, to respect autocorrelation) can only produce as
many independent folds as there are runs, 11 runs is a real constraint for RQ2/RQ3
cross-validation design — discussed further in Interim Limitations below.

*Table 2. Sample Size Calculation (carried forward from synopsis, unchanged)*

| Research Question | Method Used | Key Parameters | Minimum Sample Size (N) |
|---|---|---|---:|
| RQ1 | Green's rule (regression) | k = 8 predictors; N >= 50 + 8k | 114 |
| RQ2 | Confidence interval (proportion) | Z = 1.96, p = 0.50, e = 0.05 | 384 |
| RQ3 | Confidence interval (proportion) | Z = 1.96, p = 0.10, e = 0.03 | 384 |
| RQ4 | Power of test (correlation) | r = 0.30, alpha = 0.05, power = 0.80 | 84 |

The binding minimum (384) is exceeded by the 838,909-row dataset at the row level; the
revised effective-sample-size note above governs the run-level validation design.

---

## Data Description

### Data Source(s) and Access

Sun, J., Im, P., Bae, Y., Munk, J., Kuruganti, T., & Fricke, B. (2021). Dataset of low
global warming potential refrigerant refrigeration system for fault detection and
diagnostics. *Scientific Data, 8*, 144. https://doi.org/10.1038/s41597-021-00927-6 (data:
https://doi.org/10.6084/m9.figshare.13232627, licensed CC BY 4.0, U.S. Government work).

### Dataset Overview

- **Records:** 838,909 rows, after cleaning, across 11 combined raw files
- **Variables:** 158 columns (156 sensor/derived numeric channels + `source_run` +
  `fault_label`), reduced from 185 raw columns per file (see Data Cleaning Log)
- **Time period:** July 13, 2019 - November 9, 2019, across 11 discrete test runs, each
  approximately 24 hours except `Fault2_IceAccumulation` (~7-8 hours)
- **Unit of analysis:** one sensor reading (row), logged at a 1-3 second interval; all
  validation splits are grouped by `source_run` (test run), not by individual row
- **Target variable(s):** `fault_label` (7-class: Normal + 6 fault types) for the full
  diagnosis task; `fault_binary` (derived: Normal vs. any fault) for the binary detection
  task used in the Preliminary Model Performance results below

Table 3 gives the row count contributed by each of the seven classes.

*Table 3. Fault-Label Distribution Across the Combined Dataset*

| fault_label | Rows |
|---|---:|
| Normal | 406,431 |
| EvapValveFailure | 81,280 |
| MTEvapFanFailure | 81,238 |
| MTEvapAPBlock | 81,237 |
| DisplayCaseDoorOpen | 81,234 |
| CondAPBlock | 81,094 |
| IceAccumulation | 26,395 (shorter ~7-8 hour test run) |

Figure 4 shows six representative rows sampled directly from the cleaned, combined dataset,
spanning two different runs and both a normal and a faulted condition.

*Figure 4. Preview of the combined, cleaned dataset (reports/figures/fig4_dataset_preview.png)*

### GitHub Data Availability Statement

- **Raw data:** `data/raw/` — not committed (gitignored per the course policy on
  redistributing third-party data); reproducibly downloaded via the figshare API (Appendix C)
- **Processed data:** `data/processed/combined_dataset.parquet`,
  `data/processed/features_dataset.parquet` — not committed (gitignored, regenerated by
  `notebooks/00` and `notebooks/02`)
- **Code:** `src/`, `notebooks/`, `tests/` — fully version-controlled
- **Repository:** https://github.com/kajeevan025/qm640-refrigeration-pdm
- The complete repository directory structure is shown in Appendix B (Figure 5).

---

## Data Dictionary

The full, column-by-column data dictionary lives in `docs/data_dictionary.md` and Appendix A
below; Table 4 summarizes the structure using representative variables.

*Table 4. Data Dictionary — Representative Variables*

| Variable (representative) | Type | Description |
|---|---|---|
| `Timestamp` | Datetime | Sample time; 1-3 second logging interval |
| `source_run` | Categorical | Filename stem of the originating CSV (added by `src/data_loader.py`) |
| `fault_label` | Categorical | Normal or one of 6 fault types, mapped from `source_run` |
| `W_MT-COMP1/2/3`, `W_LT-COMP1/2` | Numeric | Compressor power draw, MT/LT circuits, per unit (W) |
| `W-CONDENSOR` | Numeric | Condenser (gas cooler) fan power draw (W) |
| `M-MTcooler`, `M-LTcooler`, `M-CompRack` | Numeric | Refrigerant mass flow rate, MT/LT circuits and rack |
| `P-MTcase-SUC`, `P-LTcase-SUC` | Numeric | Compressor suction pressure, MT/LT circuits |
| `P-MTcase-LIQ`, `P-LTcase-LIQ` | Numeric | Liquid-line pressure, MT/LT circuits |
| `P-GC-IN`, `P-FlashTank` | Numeric | Gas-cooler inlet pressure; flash-tank pressure (transcritical CO2 cycle) |
| `T-MT-COMP1-SUC` ... `T-LT-COMP2-DIS` | Numeric | Compressor suction/discharge refrigerant temperature, per unit |
| `T-GC-In`, `T-GC-Out`, `T-GC-Fan1/2-In/Out` | Numeric | Gas-cooler (condenser) air-side inlet/outlet temperatures |
| `T-LTcase-Sup`, `T-LTcase-Ret` | Numeric | LT display-case supply/return air temperature — key spoilage-risk indicators |
| `T-MTCase-Sup`, `T-MTCase-Ret` | Numeric | MT display-case supply/return air temperature |
| `T-LTcase-Suc`, `T-MTCase-Suc` | Numeric | Evaporator suction-line temperature, LT/MT circuits |
| `T-101` ... `T-516` | Numeric | 80-sensor product/shelf temperature array (5 zones x 16 positions) inside the display cases |
| `T-LT_BPHX_*`, `T-MT_BPHX_*` | Numeric | Brazed-plate heat exchanger (secondary loop) inlet/outlet temperatures |
| `SupHCompSuc`, `SupHCompDisc` | Numeric | Compressor suction/discharge superheat (ORNL-calculated) |

---

## Data Cleaning Log

Every cleaning step below was discovered through direct inspection of the raw files (not
assumed) and is implemented in `src/data_loader.py`, exercised in
`notebooks/00_download_and_inspect.ipynb`. Table 5 documents each step in the order it was
discovered and applied.

*Table 5. Data Cleaning Log*

| Step | Issue Found (and how it was detected) | Resolution | Scope |
|---|---|---|---|
| 1. Timestamp parsing | `Timestamp` read as a plain string by pandas | Parsed to `datetime64` on load | All 838,909 rows |
| 2. Duplicate header | `BaselineTestB.csv`'s `T-MT_BPHX_C02_EXIT` column is a second, misnamed copy of `T-LT_BPHX_C02_EXIT`, silently renamed `T-LT_BPHX_C02_EXIT.1` by pandas (found via column-set diff across all 11 files) | `_fix_duplicate_header()` renames it back so the column aligns with the other 10 runs | 1 file (81,341 rows) |
| 3. Always-empty columns | 21 of 185 columns are 100% NaN in every file — unused placeholders in ORNL's logging template (found via `isna().all()` per file, intersected across files) | Dropped from the combined dataset | 21 columns x all rows |
| 4. Blank spacer column | `Unnamed: 161`, blank in the source spreadsheet | Dropped (name-pattern match) | 1 column |
| 5. DAQ sentinel/open-circuit values | 11 columns contain physically impossible readings from -9,001 to -101,156 (e.g. a "temperature" of -98,590°F) — a floating/disconnected-thermocouple artifact (found via a range scan for values < -9,000 across all numeric columns) | Replaced with NaN via `_replace_sentinels()` | 11 columns; 456,629+ cells before the next step |
| 6. Fully-sentinel columns | 7 of the 11 sentinel-affected columns (3 spare channels, 2 flow meters, and 2 more spare/EEV channels) become 100% NaN once sentinels are removed — they were never connected in this experimental rig | Dropped | 7 columns |
| 7. Genuine partial missingness | 4 columns retain real gaps after sentinel cleaning: `T-GC-Out` (41.2%), `T-BP-EEVin` (9.9%), `T-GC-Fan1-In` (3.3%), `T-LTcase-EEVout` (<0.01%) | Left as NaN; not imputed yet — imputation strategy is planned for the RQ2/RQ3 phase (see Interim Limitations) | 4 columns; 456,629 cells |
| 8. Fault labeling | Raw files carry no fault column — only the filename indicates the operating condition | `FAULT_LABEL_MAP` maps `source_run` -> `fault_label` (`Normal` or one of 6 fault names) | All 838,909 rows |

Net effect: 185 raw columns -> 156 retained sensor/timestamp columns (21 always-empty + 1
spacer + 7 fully-sentinel dropped = 29 columns removed), plus `source_run` and
`fault_label` added by the loader = **158 total columns** in the combined dataset, with
838,909 rows and 0 duplicate/misaligned columns remaining.

---

## Feature Engineering

Table 6 lists the engineered features used in this interim phase, plus those planned for
the next phase.

*Table 6. Feature Engineering*

| Feature | Derivation (Source Columns) | Rationale | Status |
|---|---|---|---|
| `lt_air_temp_diff` | `T-LTcase-Ret` - `T-LTcase-Sup` | Evaporator air-temperature differential — one of RQ1's named predictors and a direct proxy for cooling-coil performance | Implemented (`src/features.py: add_air_temp_diff`) |
| `mt_air_temp_diff` | `T-MTCase-Ret` - `T-MTCase-Sup` | Same rationale, medium-temperature circuit | Implemented |
| `fault_binary` | 0 if `fault_label == "Normal"` else 1 | Binary target for RQ2's fault-detection task, distinct from the 7-class diagnosis task | Implemented |
| `superheat` (generic) | Suction temperature - saturation temperature, via `add_superheat()` | Classic refrigeration-cycle health indicator; ORNL already provides a directly-measured superheat (`SupHCompSuc`), so this derived version serves as a cross-check once a CO2 saturation pressure-temperature lookup is added | Implemented as a reusable function, not yet applied |
| Time-block / hour-of-run index | Sequential position within each `source_run`, chunked (e.g., hourly) | Needed to create quasi-independent folds for run-aware cross-validation given only 11 raw runs | Planned (`notebooks/02`) |
| Rolling mean / rate-of-change | Rolling-window statistics per `source_run` on key pressure/temperature channels | Captures ramping behavior before a fault fully develops, directly supporting RQ3's early-warning objective | Planned (`notebooks/03`) |
| Missing-value indicator flags | Boolean flag for `T-GC-Out`, `T-BP-EEVin`, `T-GC-Fan1-In` | Preserves the "sensor was disconnected" signal itself as a feature, rather than only imputing it away | Planned |

The two implemented air-temperature-differential features and the binary fault target were
used directly in the Preliminary Model Performance results below.

---

## Preliminary Exploratory Findings

Two exploratory results from the cleaned dataset are reported here as evidence that data
preparation supports the planned analysis, not as final RQ1 conclusions (full logistic
regression and hypothesis testing remain scheduled for the next phase; see Findings by
Research Question).

**Finding 1 — record volume by condition.** Figure 1 shows the row count contributed by each
of the seven classes (Normal plus six fault types) after cleaning. Six of seven classes
contribute a comparable ~81,000 rows; `IceAccumulation` is notably shorter (~26,400 rows),
which will require attention (e.g., class-weighting or targeted oversampling) in the RQ2
modeling phase.

*Figure 1. Record count by operating condition (reports/figures/fig1_fault_label_counts.png)*

**Finding 2 — temperature separation under a real fault.** Comparing low-temperature (LT)
display-case supply air temperature between `Normal` and the `DisplayCaseDoorOpen` fault
(Figure 2) shows the fault condition produces a materially heavier right tail — supply air
temperatures extending up to ~55-60°F that are essentially absent during normal operation.
Averaged across all six fault types combined versus normal operation, LT case supply air
temperature rises by roughly 5.1°F and LT case return air temperature by roughly 2.8°F,
while LT suction-line temperature rises by roughly 3.8°F — a direction and magnitude
consistent with H1's expectation that evaporator/case temperature variables carry fault
signal, and encouraging for both the RQ1 logistic regression and the RQ3 anomaly detector.

*Figure 2. LT case supply air temperature, Normal vs. DisplayCaseDoorOpen fault
(reports/figures/fig2_lt_supply_temp_normal_vs_fault.png)*

Table 7 consolidates both findings into a scannable insight summary.

*Table 7. EDA Insight Summary*

| Figure/Finding | What It Shows | Key Insight | Why It Matters | Decision / Next Step |
|---|---|---|---|---|
| Figure 1 | Row count per operating condition (7 classes) | 6 of 7 classes have ~81,000 rows each; `IceAccumulation` has only ~26,400 | Class-imbalance risk for the 7-class RQ2 diagnosis task | Apply class-weighting or oversampling when building the full diagnosis model |
| Figure 2 | LT case supply-air temperature distribution, Normal vs. DisplayCaseDoorOpen | Fault condition adds a heavy right tail (up to ~55-60°F) essentially absent in Normal operation | Confirms case air temperature is a strong, visible fault signal reaching the product zone | Prioritize case air-temperature features (and their engineered differentials) in RQ1/RQ2 |
| Aggregate (all 6 faults vs. Normal) | Mean shift in LT/MT case and suction temperatures | LT supply +5.1°F, LT return +2.8°F, LT suction +3.8°F on average under fault | Direction/magnitude consistent with H1's named predictors | Proceed with the planned RQ1 logistic regression using these variables |

---

## Evaluation Metrics

Table 8 defines the metrics used for RQ2/RQ3 classification evaluation and the RQ4 cost
metric.

*Table 8. Evaluation Metrics*

| Metric | Formula | Interpretation |
|---|---|---|
| Accuracy | (TP + TN) / (TP + TN + FP + FN) | Overall proportion of rows correctly classified |
| Precision | TP / (TP + FP) | Of predicted faults, the proportion that are real faults |
| Recall (Sensitivity) | TP / (TP + FN) | Of real faults, the proportion correctly caught — prioritized here since a missed fault (FN) risks spoilage |
| F1-score | 2 x (Precision x Recall) / (Precision + Recall) | Harmonic mean balancing precision and recall |
| ROC-AUC | Area under the true-positive-rate vs. false-positive-rate curve | Threshold-independent measure of ranking quality |
| Net Cost Saving (RQ4) | Reactive-policy cost - Predictive-policy cost | Primary business-impact metric; positive means predictive maintenance pays off |

Because false negatives (missed faults leading to spoilage) are the costliest error, Recall
and F1 are prioritized over raw Accuracy, and ROC-AUC is used for threshold-independent
comparison. Worked example: for TP=30, FN=4, FP=12, TN=300 -> Precision = 30/42 = 0.714,
Recall = 30/34 = 0.882, F1 = 2(0.714)(0.882)/(0.714+0.882) = 0.789.

---

## Preliminary Model Performance

A preliminary **binary fault-detection** baseline (Normal vs. any of the 6 faults) was run
end-to-end in `notebooks/02_rq2_classification.ipynb` to validate the modeling pipeline
ahead of the full RQ2 analysis. Eight features were used: `P-LTcase-SUC`, `P-MTcase-SUC`,
`SupHCompSuc`, `W_LT-COMP1`, `W_MT-COMP1`, `W-CONDENSOR`, `lt_air_temp_diff`, and
`mt_air_temp_diff` (matching the k=8 predictors used in the RQ1 sample-size calculation).
The test set was two baseline runs (`BaselineTestD`, `BaselineTestE`) plus two fault runs
(`Fault5_CondAPBlock`, `Fault6_MTEvapAPBlock`) — critically, **neither fault type in the
test set appears anywhere in training**, so this measures whether a model can recognize a
fault mechanism it has never seen, not just a new day of a familiar one.

*Table 9. Preliminary Model Performance (binary fault detection, held-out fault-type test)*

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.684 | 0.643 | 0.827 | 0.724 | 0.733 |
| Random Forest | 0.638 | 0.619 | 0.717 | 0.665 | 0.675 |
| XGBoost | 0.618 | 0.613 | 0.640 | 0.626 | 0.690 |
| LightGBM | 0.622 | 0.617 | 0.642 | 0.629 | 0.695 |

*Figure 3. Preliminary model comparison (F1/ROC-AUC) and Random Forest feature importance
(reports/figures/fig3_prelim_model_comparison.png)*

**Honest interim read.** As shown in Table 9, Logistic Regression currently leads on F1 and
Recall, and all four models sit in the 0.62-0.73 ROC-AUC range — contrary to H2's
expectation that gradient-boosting models would significantly outperform the
logistic-regression baseline. This is not treated as a rejection of H2: the test design
(generalizing to two entirely unseen fault mechanisms, using only 8 of 158 available
columns, with no hyperparameter tuning) is a deliberately hard and narrow slice of the full
RQ2 plan. Random Forest's feature importances (Figure 3) put `lt_air_temp_diff` (0.394) and
`mt_air_temp_diff` (0.232) far ahead of the compressor-power features, consistent with
Table 7. H2 will be properly tested in the next phase with the full feature set, tuned
hyperparameters, and the 7-class diagnosis task.

---

## Findings by Research Question

Table 10 summarizes the current status, preliminary finding (if any), and next step for
each research question; the subsections that follow give the full methodology and detail
behind each row.

*Table 10. Status Summary by Research Question*

| RQ | Status | Preliminary Finding (if any) | Next Step |
|---|---|---|---|
| RQ1 | Not yet formally tested | Descriptive comparison shows case/suction temperature variables shift in the expected direction under fault (Table 7) | Run the full multivariable logistic regression, Wald tests, odds ratios, VIF, and chi-square subsystem test (`notebooks/01`) |
| RQ2 | Preliminary baseline run | 4-model binary comparison (Table 9); Logistic Regression currently leads, contrary to H2's expectation, on a deliberately hard held-out-fault-type test | Expand to the full feature set, 7-class diagnosis, hyperparameter tuning, and time-block CV (`notebooks/02`) |
| RQ3 | Not yet started | N/A | Train Isolation Forest / LOF on fault-free baseline rows; measure early-warning lead time (`notebooks/03`) |
| RQ4 | Not yet started | N/A | Build the cost-impact model from FAO valuations and confusion-matrix outcomes; run scenario/sensitivity analysis (`notebooks/04`) |

### RQ1 — Operating Conditions Associated with Fault Presence

*Approach:* point-biserial/Pearson correlation and a multivariable logistic regression
quantify the association between each operating condition and fault presence; Wald tests
and odds ratios identify significant drivers; a chi-square test evaluates the
fault-type-versus-affected-subsystem relationship; VIF checks multicollinearity. *Status:*
the descriptive precursor to this analysis is complete (Preliminary Exploratory Findings,
Table 7); the formal regression and hypothesis tests are the immediate next step.

### RQ2 — Supervised Fault Classification

*Approach:* a logistic-regression baseline is compared against XGBoost and LightGBM (plus
Random Forest as an additional ensemble check) for both binary detection and the full
seven-class diagnosis; class imbalance is addressed with class weighting or resampling;
hyperparameters are tuned with run/time-block-grouped cross-validation; SHAP is applied to
the best model. *Status:* the preliminary binary baseline above (Table 9) validates the
pipeline end-to-end; H2 has not yet been formally tested under representative conditions.

### RQ3 — Label-Free Early-Warning Anomaly Detection

*Approach:* Isolation Forest and Local Outlier Factor produce anomaly scores from sensor
features using only fault-free baseline data for training; flagged anomalies are compared
against true fault intervals to measure early-warning lead time; a Mann-Whitney U test
evaluates whether fault-interval records receive significantly higher anomaly scores.
*Status:* not yet started; scheduled for `notebooks/03` next.

### RQ4 — Financial Impact of Predictive vs. Reactive Maintenance

*Approach:* the chosen classifier's confusion-matrix outcomes are mapped to costs using
FAO food-loss valuations and published maintenance/energy benchmarks; scenario and
sensitivity analysis over the uncertain parameters produce a Net Cost Saving range.
*Status:* not yet started; depends on a finalized RQ2 classifier and is scheduled for
`notebooks/04` next.

---

## Interim Limitations

- **Only 11 raw runs exist (5 baseline + 6 fault).** Run-aware cross-validation can only
  produce as many independent folds as there are runs, which is thin for RQ2/RQ3. The
  planned fix is to additionally chunk each run into time blocks (Table 6) to create more
  quasi-independent folds without reverting to random-row splitting.
- **The preliminary model uses only 8 of 158 available columns and default
  hyperparameters.** The Preliminary Model Performance numbers (Table 9) are a pipeline
  validation, not a final RQ2 result, and should not be over-interpreted against H2 yet.
- **The held-out test set requires generalizing to two fault mechanisms
  (`CondAPBlock`, `MTEvapAPBlock`) entirely absent from training** — a harder, more
  realistic bar than a random split would imply, and a likely explanation for the current
  models' modest accuracy (0.62-0.68).
- **`IceAccumulation` is a much shorter run (~26,400 rows vs. ~81,000 for the others).**
  Class-balance handling for the full 7-class diagnosis task is not yet implemented.
- **Four columns retain genuine partial missingness after cleaning** (`T-GC-Out` 41.2%,
  `T-BP-EEVin` 9.9%, `T-GC-Fan1-In` 3.3%, `T-LTcase-EEVout` <0.01%). An imputation strategy
  (or explicit missing-indicator features) is planned but not yet finalized.
- **`xgboost`/`lightgbm` required installing the `libomp` OpenMP runtime via Homebrew**,
  which is now resolved on this machine but is a portability note for anyone else
  reproducing this repository on macOS.
- **RQ4's cost parameters (spoilage value, repair premiums) come from published external
  benchmarks (FAO valuations, maintenance-literature figures), not from this dataset or a
  real store.** The RQ4 cost-impact numbers will carry that external-validity caveat and
  will be presented as a scenario/sensitivity range rather than a single point estimate.
- **Single-site, single-refrigerant experimental dataset.** All data come from one CO2
  transcritical test rig; generalization to other refrigerants or store configurations is
  untested and is named explicitly as a boundary of this study, not implied as solved.

---

## Next Steps

Items already completed are listed in the Interim Project Status (Progress Snapshot) above;
Table 11 lists only what remains.

*Table 11. Next Steps*

| Priority | Item |
|---|---|
| Next | RQ1: correlation matrix, multivariable logistic regression, Wald/odds-ratio driver ranking, VIF, chi-square subsystem test (`notebooks/01`) |
| Next | RQ2: full feature set, time-block-aware CV, hyperparameter tuning, 7-class diagnosis, SHAP explanations (`notebooks/02`) |
| Next | RQ3: Isolation Forest / LOF trained on baseline-only data, early-warning lead-time analysis, Mann-Whitney U test (`notebooks/03`) |
| Next | RQ4: cost-impact model using FAO valuations and maintenance benchmarks, scenario/sensitivity analysis (`notebooks/04`) |
| Next | Finalize missing-value strategy for the 4 partially-missing columns |
| Next | Consolidate results into the final report, including the decision-support dashboard recommendation |

---

## Recommendation and Application

The primary target users of this work are retail facility and refrigeration-maintenance
managers, who would use the fault-detection model and cost analysis to shift servicing from
a reactive to a predictive schedule and to justify that shift financially. Field technicians
are a second user group: the anomaly early-warning signal and the SHAP-based driver
explanations help them prioritize which units to inspect first and what to look for. Store
associates benefit indirectly through an early-warning dashboard that surfaces at-risk cases
before an alarm becomes a spoilage event. The recommended application remains a lightweight
decision-support dashboard that ingests case and compressor sensor readings, outputs a
calibrated fault-risk score with its top contributing factors, and flags anomalous units for
proactive inspection. Because the entire pipeline is built on open data and published code,
it serves as a transferable, reproducible template that any supermarket or food-retail
operator could deploy on its own refrigeration telemetry.

---

## References

1. Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5-32.
   https://doi.org/10.1023/A:1010933404324
2. Carvalho, T. P., Soares, F. A. A. M. N., Vita, R., Francisco, R. da P., Basto, J. P., &
   Alcalá, S. G. S. (2019). A systematic literature review of machine learning methods
   applied to predictive maintenance. *Computers & Industrial Engineering, 137*, 106024.
   https://doi.org/10.1016/j.cie.2019.106024
3. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings
   of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*,
   785-794. https://doi.org/10.1145/2939672.2939785
4. Food and Agriculture Organization of the United Nations. (2019). *The state of food and
   agriculture 2019: Moving forward on food loss and waste reduction*. FAO.
   https://www.fao.org/3/ca6030en/ca6030en.pdf
5. Granderson, J., Lin, G., Harding, A., Im, P., & Chen, Y. (2020). Building fault detection
   data to aid diagnostic algorithm creation and performance testing. *Scientific Data, 7*,
   65. https://doi.org/10.1038/s41597-020-0398-6
6. Jardine, A. K. S., Lin, D., & Banjevic, D. (2006). A review on machinery diagnostics and
   prognostics implementing condition-based maintenance. *Mechanical Systems and Signal
   Processing, 20*(7), 1483-1510. https://doi.org/10.1016/j.ymssp.2005.09.012
7. Katipamula, S., & Brambley, M. R. (2005). Methods for fault detection, diagnostics, and
   prognostics for building systems — A review, part I. *HVAC&R Research, 11*(1), 3-25.
   https://doi.org/10.1080/10789669.2005.10391123
8. Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017).
   LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural
   Information Processing Systems, 30*, 3146-3154.
9. Liu, F. T., Ting, K. M., & Zhou, Z.-H. (2008). Isolation forest. *2008 Eighth IEEE
   International Conference on Data Mining*, 413-422.
   https://doi.org/10.1109/ICDM.2008.17
10. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model
    predictions. *Advances in Neural Information Processing Systems, 30*, 4765-4774.
11. Sun, J., Im, P., Bae, Y., Munk, J., Kuruganti, T., & Fricke, B. (2021). Dataset of low
    global warming potential refrigerant refrigeration system for fault detection and
    diagnostics. *Scientific Data, 8*, 144. https://doi.org/10.1038/s41597-021-00927-6
12. Susto, G. A., Schirru, A., Pampuri, S., McLoone, S., & Beghi, A. (2015). Machine
    learning for predictive maintenance: A multiple classifier approach. *IEEE Transactions
    on Industrial Informatics, 11*(3), 812-820. https://doi.org/10.1109/TII.2014.2349359

---

## Appendix

### Appendix A — Full Column Categories (Data Dictionary detail)

The complete 158-column list is reproducible from `notebooks/00_download_and_inspect.ipynb`
and documented in `docs/data_dictionary.md`. Column-name conventions:

- `W_` / `W-` prefix -> power draw (compressors, condenser fans), watts
- `P-` prefix -> refrigerant pressure (suction, discharge, liquid line, flash tank)
- `T-` prefix -> temperature (refrigerant lines, air streams, or the 80-sensor case
  product-temperature array, `T-101` through `T-516`)
- `M-` prefix -> refrigerant mass flow rate
- `F-` prefix -> secondary-loop (BPHX) flow rate
- `Sup`/`Sub` prefix -> superheat / subcooling (calculated cycle-health variables)
- `source_run`, `fault_label` -> added by `src/data_loader.py`, not present in the raw files

### Appendix B — Repository Directory Structure

Figure 5 shows the full repository directory tree, captured directly from the project
working directory (referenced from the Data Description section above).

*Figure 5. Repository directory tree (reports/figures/fig5_directory_tree.png)*

### Appendix C — Reproducibility

- **Repository:** https://github.com/kajeevan025/qm640-refrigeration-pdm
- Clone the repository, then create the environment: `python3 -m venv .venv`,
  `source .venv/bin/activate`, `pip install -r requirements.txt`
- macOS only: `brew install libomp` (required for `xgboost`/`lightgbm`)
- Download the raw data by running `notebooks/00_download_and_inspect.ipynb` (uses the
  figshare API — no manual download needed)
- Run notebooks in order, `00` through `04`; `00` and `02` are fully executed as of this
  interim report, `01`/`03`/`04` are scaffolded for the next phase
