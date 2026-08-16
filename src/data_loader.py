"""Load and concatenate the 11 ORNL supermarket refrigeration FDD CSVs.

Responsibilities:
- Read all 11 ORNL CSVs (5 fault-free baseline runs + 6 imposed-fault runs)
- Add a `source_run` identifier column
- Concatenate into one long-format DataFrame
- Construct the `fault_label` column (Normal vs. 6 fault types)
- Return a clean, typed DataFrame ready for feature engineering

Notes on real data quirks discovered during inspection (see
notebooks/00_download_and_inspect.ipynb and docs/data_dictionary.md):
- BaselineTestB.csv has a duplicate header bug: the column that should read
  `T-MT_BPHX_C02_EXIT` is instead a second copy of `T-LT_BPHX_C02_EXIT`, which
  pandas silently renames to `T-LT_BPHX_C02_EXIT.1` on read. `_fix_duplicate_header`
  corrects this so the column aligns with the other 10 runs.
- 21 columns (e.g. EER, EERA, EnergyBalance, Tsetpt, RHsetpt) are 100% empty in
  every run — they are unused placeholders in ORNL's logging template, not
  missing sensor readings, and are dropped by `load_raw_csvs`.
- 11 numeric columns contain DAQ "open-circuit" sentinel values in the
  -9,000 to -101,000 range (a floating/disconnected thermocouple artifact),
  clearly outside any physically plausible pressure/temperature/flow reading
  for this system. `_replace_sentinels` converts anything below
  `SENTINEL_THRESHOLD` to NaN; 7 of the 11 columns (all spare channels plus
  the two BPHX flow meters) turn out to be 100% sentinel and are dropped as a
  result, leaving 4 columns (e.g. `T-GC-Out`, `T-BP-EEVin`) with genuine
  partial missingness that downstream models must handle explicitly.
"""

from pathlib import Path

import pandas as pd

RAW_DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

# Columns confirmed 100% empty (NaN) across all 11 raw files on inspection.
ALWAYS_EMPTY_COLUMNS = [
    "AirHRet", "AirHSup", "CapaAirside", "CapaRefrside", "EER", "EERA",
    "EnergyBalance", "RHsetpt", "RefHLiq", "RefHSct", "SubClComCond",
    "SubcoolCond1", "SubcoolCond2", "SuncoolLiq", "SupHEvap1", "SupHEvap2",
    "Tsetpt", "TstatCondExit", "TstatDisc", "TstatSubClExit", "TstatSuc",
]

# Below this, a reading is a DAQ open-circuit artifact, not a real physical
# value, for every affected channel in this dataset (valid readings bottom
# out around -8,985 to -8,999; sentinel readings top out around -9,001 to
# -101,156 — a clean, wide gap).
SENTINEL_THRESHOLD = -9000

# source_run (CSV filename stem) -> fault_label
FAULT_LABEL_MAP = {
    "BaselineTestA": "Normal",
    "BaselineTestB": "Normal",
    "BaselineTestC": "Normal",
    "BaselineTestD": "Normal",
    "BaselineTestE": "Normal",
    "Fault1_DisplayCaseDoorOpen": "DisplayCaseDoorOpen",
    "Fault2_IceAccumulation": "IceAccumulation",
    "Fault3_EvapValveFailure": "EvapValveFailure",
    "Fault4_MTEvapFanFailure": "MTEvapFanFailure",
    "Fault5_CondAPBlock": "CondAPBlock",
    "Fault6_MTEvapAPBlock": "MTEvapAPBlock",
}


def _fix_duplicate_header(df: pd.DataFrame) -> pd.DataFrame:
    """Rename the mis-parsed duplicate `T-LT_BPHX_C02_EXIT.1` column back to
    `T-MT_BPHX_C02_EXIT` (BaselineTestB.csv only)."""
    if "T-LT_BPHX_C02_EXIT.1" in df.columns:
        df = df.rename(columns={"T-LT_BPHX_C02_EXIT.1": "T-MT_BPHX_C02_EXIT"})
    return df


def _replace_sentinels(df: pd.DataFrame) -> pd.DataFrame:
    """Replace DAQ open-circuit sentinel readings (< SENTINEL_THRESHOLD) with NaN
    across all numeric columns."""
    numeric_cols = df.select_dtypes("number").columns
    df[numeric_cols] = df[numeric_cols].mask(df[numeric_cols] < SENTINEL_THRESHOLD)
    return df


def load_raw_csvs(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Read every CSV in `raw_dir`, tag each with a `source_run`, and concatenate.

    Parameters
    ----------
    raw_dir:
        Directory containing the raw ORNL CSV files.

    Returns
    -------
    pandas.DataFrame
        Long-format DataFrame with one row per sample across all runs, parsed
        timestamps, always-empty placeholder columns dropped, and an
        `Unnamed: 161` spacer column (present in the source spreadsheets) removed.
    """
    csv_paths = sorted(raw_dir.glob("*.csv"))
    if not csv_paths:
        raise FileNotFoundError(
            f"No CSV files found in {raw_dir}. Download the ORNL dataset first."
        )

    frames = []
    for path in csv_paths:
        df = pd.read_csv(path)
        df = _fix_duplicate_header(df)
        df["Timestamp"] = pd.to_datetime(df["Timestamp"])
        df["source_run"] = path.stem
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    drop_cols = [c for c in ALWAYS_EMPTY_COLUMNS if c in combined.columns]
    drop_cols += [c for c in combined.columns if c.startswith("Unnamed:")]
    combined = combined.drop(columns=drop_cols)

    combined = _replace_sentinels(combined)
    fully_sentinel_cols = [c for c in combined.columns if combined[c].isna().all()]
    combined = combined.drop(columns=fully_sentinel_cols)

    return combined


def build_fault_label(df: pd.DataFrame) -> pd.DataFrame:
    """Derive the `fault_label` column from `source_run` via `FAULT_LABEL_MAP`."""
    df = df.copy()
    df["fault_label"] = df["source_run"].map(FAULT_LABEL_MAP)
    return df


def load_dataset(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Convenience wrapper: load raw CSVs and attach fault labels."""
    df = load_raw_csvs(raw_dir)
    return build_fault_label(df)
