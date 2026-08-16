Data Analytics Capstone

Predictive Maintenance for Supermarket Refrigeration Systems: Detecting Faults Early to
Reduce Food Spoilage and Downtime through Machine Learning

Synopsis

Jeevan K A

Walsh College

QM640: Data Analytics Capstone

Mentor: Vikas S

3rd Term

July 28, 2026

---

**GitHub Repository:** https://github.com/kajeevan025/qm640-refrigeration-pdm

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
al. (2017) supply the three tree-based algorithm families (Random Forest, XGBoost, LightGBM)
compared in RQ2, while Carvalho et al.'s (2019) review and Susto et al.'s (2015)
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
dataset, time permitting, would test whether findings generalize beyond this single CO2 rig.

---

## Research Design and Methodology

### 3.1 Choice of Models with Justification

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
al., 2017). *Justification:* histogram-based leaf-wise growth scales well to the large
dataset and cross-checks XGBoost, guarding against a result that is an artifact of one
specific boosting implementation rather than boosting in general.

**RQ3 (unsupervised).** Isolation Forest, with a Local Outlier Factor comparison (Liu et
al., 2008), is trained exclusively on fault-free baseline rows and evaluated against known
fault intervals, using the silhouette score and elbow-method logic adapted to anomaly-score
thresholding rather than clustering directly.

### 3.2 Statistical Methods in Research Design

Descriptive statistics (central tendency, dispersion, and distribution visualization) ground
the exploratory phase. Inferential statistics — hypothesis testing with p-values and 95%
confidence intervals — support RQ1's driver analysis. Multivariable logistic regression
(simple predictor and multi-predictor forms), with Wald tests, odds ratios, and
variance-inflation-factor (VIF) multicollinearity checks, is the primary RQ1 tool; AIC/BIC
support model comparison. Model evaluation for RQ2/RQ3 uses accuracy, precision, recall,
F1-score, and ROC-AUC, and for RQ4 the primary metric is Net Cost Saving. Statistical
significance tests (Mann-Whitney U for RQ3, chi-squared for the
fault-type-versus-subsystem association in RQ1) round out the design.

### 3.3 Research Framework Design

The end-to-end pipeline runs: raw CSV ingestion -> cleaning and labeling
(`src/data_loader.py`) -> feature engineering (`src/features.py`) -> RQ1 statistical modeling
(`src/stats_models.py`) -> RQ2 supervised classification (`src/classifiers.py`) -> RQ3
unsupervised anomaly detection (`src/anomaly.py`) -> RQ4 cost modeling (`src/cost_model.py`)
-> shared evaluation utilities (`src/evaluation.py`). Each stage is implemented as an
importable module and exercised from a paired notebook (`notebooks/00`-`04`), keeping the
pipeline auditable and reproducible rather than notebook-only. Experiment design for RQ2
uses run-grouped train/validation/test splits (holding out entire CSV runs, not random rows)
so that autocorrelated timestamps from the same run never leak across splits.

### 3.4 Data Collection and Preparation

The ORNL Supermarket Refrigeration FDD dataset (Sun et al., 2021) will be retrieved
programmatically via the figshare API (`https://api.figshare.com/v2/articles/13232627`,
DOI 10.6084/m9.figshare.13232627, CC BY 4.0). The figshare record contains 11 data CSVs
(5 fault-free baseline runs and 6 imposed-fault runs) plus one reference plotting script.
All acquisition, cleaning, and labeling steps are scripted in `src/data_loader.py` and
documented in `notebooks/00_download_and_inspect.ipynb` so that the entire pipeline can be
reproduced from a fresh clone of the repository.

Cleaning will address expected data-quality issues such as timestamp parsing, duplicate or
misaligned headers, always-empty placeholder columns, DAQ open-circuit sentinel values, and
fault labeling derived from filenames. Feature engineering will add derived variables
including evaporator air-temperature differentials, a binary fault indicator, and, where
useful, rolling statistics and missing-value indicator flags. The final cleaned dataset is
expected to contain approximately 838,000 rows and 158 columns.

---

## Data Description

### Data Source(s) and Access

Sun, J., Im, P., Bae, Y., Munk, J., Kuruganti, T., & Fricke, B. (2021). Dataset of low
global warming potential refrigerant refrigeration system for fault detection and
diagnostics. *Scientific Data, 8*, 144. https://doi.org/10.1038/s41597-021-00927-6 (data:
https://doi.org/10.6084/m9.figshare.13232627, licensed CC BY 4.0, U.S. Government work).

### Dataset Overview

- **Records:** approximately 838,909 rows, after cleaning, across 11 combined raw files
- **Variables:** approximately 158 columns (156 sensor/derived numeric channels + `source_run` +
  `fault_label`), reduced from 185 raw columns per file
- **Time period:** July 13, 2019 - November 9, 2019, across 11 discrete test runs, each
  approximately 24 hours except `Fault2_IceAccumulation` (~7-8 hours)
- **Unit of analysis:** one sensor reading (row), logged at a 1-3 second interval; all
  validation splits are grouped by `source_run` (test run), not by individual row
- **Target variable(s):** `fault_label` (7-class: Normal + 6 fault types) for the full
  diagnosis task; `fault_binary` (derived: Normal vs. any fault) for the binary detection task

Table 2 gives the expected row count contributed by each of the seven classes.

*Table 2. Expected Fault-Label Distribution Across the Combined Dataset*

| fault_label | Expected Rows |
|---|---:|
| Normal | ~406,000 |
| EvapValveFailure | ~81,000 |
| MTEvapFanFailure | ~81,000 |
| MTEvapAPBlock | ~81,000 |
| DisplayCaseDoorOpen | ~81,000 |
| CondAPBlock | ~81,000 |
| IceAccumulation | ~26,000 (shorter ~7-8 hour test run) |

### GitHub Data Availability Statement

- **Raw data:** `data/raw/` — not committed (gitignored per the course policy on
  redistributing third-party data); reproducibly downloaded via the figshare API
- **Processed data:** `data/processed/combined_dataset.parquet`,
  `data/processed/features_dataset.parquet` — not committed (gitignored, regenerated by
  `notebooks/00` and `notebooks/02`)
- **Code:** `src/`, `notebooks/`, `tests/` — fully version-controlled
- **Repository:** https://github.com/kajeevan025/qm640-refrigeration-pdm

---

## Data Dictionary

The full, column-by-column data dictionary will live in `docs/data_dictionary.md`; Table 3
summarizes the structure using representative variables.

*Table 3. Data Dictionary — Representative Variables*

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

## Evaluation Metrics

Table 4 defines the metrics that will be used for RQ2/RQ3 classification evaluation and the
RQ4 cost metric.

*Table 4. Evaluation Metrics*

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
comparison.

---

## Expected Outcomes and Contribution

This study is expected to produce four concrete outcomes, one aligned with each research
question:

1. **RQ1 — A ranked set of operating conditions associated with fault presence.**
   Multivariable logistic regression with Wald tests and odds ratios is expected to confirm
   that evaporator superheat, suction pressure, and evaporator air-temperature difference
   are significant fault drivers, providing facility managers with a short list of sensors
   to watch most closely.

2. **RQ2 — A validated, interpretable classifier for fault detection and diagnosis.**
   Gradient-boosting models are expected to outperform the logistic-regression baseline on
   F1-score and ROC-AUC; SHAP explanations will identify which sensor readings most strongly
   push each prediction toward a particular fault type.

3. **RQ3 — A label-free early-warning anomaly detector.**
   Isolation Forest trained on fault-free baseline data is expected to assign significantly
   higher anomaly scores to records from fault intervals, creating a lead-time signal that
   can flag degrading equipment before a temperature excursion occurs.

4. **RQ4 — A financial estimate of predictive-maintenance value.**
   A cost-impact model is expected to show positive net savings from predictive maintenance
   relative to reactive maintenance across plausible ranges of spoilage value, repair
   premiums, and downtime cost.

Together, these outcomes form a reproducible, open-data blueprint for supermarket
refrigeration predictive maintenance. The primary contribution is translating fault
detection into both interpretable explanations and business-impact estimates, bridging the
gap between academic FDD methods and practitioner decision-making.

---

## Recommendation and Application

The primary target users of this work are retail facility and refrigeration-maintenance
managers, who would use the fault-detection model and cost analysis to shift servicing from
a reactive to a predictive schedule and to justify that shift financially. Field technicians
are a second user group: the anomaly early-warning signal and the SHAP-based driver
explanations help them prioritize which units to inspect first and what to look for. Store
associates benefit indirectly through an early-warning dashboard that surfaces at-risk cases
before an alarm becomes a spoilage event. The recommended application is a lightweight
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

### Appendix A — Reproducibility

- **Repository:** https://github.com/kajeevan025/qm640-refrigeration-pdm
- Clone the repository, then create the environment: `python3 -m venv .venv`,
  `source .venv/bin/activate`, `pip install -r requirements.txt`
- macOS only: `brew install libomp` (required for `xgboost`/`lightgbm`)
- Download the raw data by running `notebooks/00_download_and_inspect.ipynb` (uses the
  figshare API — no manual download needed)
- Run notebooks in order, `00` through `04`

### Appendix B — Repository Directory Structure

```
qm640-refrigeration-pdm/
├── LICENSE
├── README.md
├── requirements.txt
├── data/
│   ├── external/
│   ├── processed/
│   └── raw/
├── docs/
│   ├── data_dictionary.md
│   └── QM640_Synopsis_Jeevan_KA_refrigeration.md
├── notebooks/
│   ├── 00_download_and_inspect.ipynb
│   ├── 01_eda_and_rq1_stats.ipynb
│   ├── 02_rq2_classification.ipynb
│   ├── 03_rq3_anomaly_detection.ipynb
│   └── 04_rq4_cost_model.ipynb
├── reports/
│   └── figures/
├── results/
├── src/
│   ├── __init__.py
│   ├── anomaly.py
│   ├── classifiers.py
│   ├── cost_model.py
│   ├── data_loader.py
│   ├── evaluation.py
│   ├── features.py
│   └── stats_models.py
└── tests/
    └── test_data_loader.py
```
