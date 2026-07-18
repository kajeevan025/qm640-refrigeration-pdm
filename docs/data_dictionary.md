# Data Dictionary

Full column-by-column description of the ORNL Supermarket Refrigeration FDD Dataset (12 CSVs: 6 fault
types × paired baseline runs).

> TODO: expand this table once the raw CSVs have been inspected in `notebooks/00_download_and_inspect.ipynb`.
> Replace the placeholder rows below with the actual columns present in the dataset.

| Column | Description | Units | Type | Notes |
|---|---|---|---|---|
| `timestamp` | Sample time | datetime | datetime | Sampling interval TBD |
| `source_run` | Identifier for which of the 12 CSVs a row came from | — | categorical | Added by `src/data_loader.py` |
| `fault_label` | Ground-truth fault type (Normal or one of 6 fault types) | — | categorical | Added by `src/data_loader.py` |
| ... | ... | ... | ... | Fill in remaining sensor columns (temperatures, pressures, etc.) |
