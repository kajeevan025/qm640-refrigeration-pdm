# QM640 — Predictive Maintenance for Supermarket Refrigeration

Predictive maintenance and fault detection for supermarket refrigeration systems — QM640 Capstone project.

## Problem Statement

Supermarket refrigeration systems are prone to faults (e.g., condenser fouling, refrigerant leaks, compressor
valve leakage) that cause energy waste, food spoilage, and unplanned downtime. This project investigates
whether operating-condition sensor data can be used to detect, classify, and anticipate these faults early
enough to make predictive maintenance economically worthwhile compared to reactive maintenance.

## Research Questions

- **RQ1** — Which operating conditions are statistically associated with fault presence?
- **RQ2** — Can supervised classifiers reliably distinguish fault types from normal operation?
- **RQ3** — Can unsupervised anomaly detection flag faults earlier than they are currently caught?
- **RQ4** — Does predictive maintenance produce a net cost saving over reactive maintenance?

## Dataset

ORNL Supermarket Refrigeration FDD (Fault Detection & Diagnosis) Dataset — Sun et al., 2021.
DOI: [10.6084/m9.figshare.13232627](https://doi.org/10.6084/m9.figshare.13232627), licensed CC BY 4.0.

Raw CSVs are not committed to this repository (see `.gitignore`); download them into `data/raw/` before
running the notebooks.

## How to Reproduce

```bash
pip install -r requirements.txt
```

Then run the notebooks in `notebooks/` in order, `00` through `04`.

## Repository Structure

```
qm640-refrigeration-pdm/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── data/
│   ├── raw/                  # untouched ORNL CSVs (do NOT edit by hand)
│   ├── processed/            # cleaned/merged parquet or csv files
│   └── external/
│       └── fao_food_loss/    # FAO benchmark tables for RQ4
├── notebooks/
│   ├── 00_download_and_inspect.ipynb
│   ├── 01_eda_and_rq1_stats.ipynb
│   ├── 02_rq2_classification.ipynb
│   ├── 03_rq3_anomaly_detection.ipynb
│   └── 04_rq4_cost_model.ipynb
├── src/
│   ├── data_loader.py
│   ├── features.py
│   ├── stats_models.py
│   ├── classifiers.py
│   ├── anomaly.py
│   ├── cost_model.py
│   └── evaluation.py
├── reports/
│   ├── figures/
│   └── QM640_Synopsis_Jeevan_KA_refrigeration.pdf
├── results/
│   ├── model_metrics.csv
│   └── cost_savings_summary.csv
├── docs/
│   └── data_dictionary.md
└── tests/
    └── test_data_loader.py
```

## License

Code in this repository is licensed under the MIT License (see `LICENSE`). The underlying dataset remains
under ORNL's CC BY 4.0 license — see the citation above.
