"""Load and concatenate the 12 ORNL supermarket refrigeration FDD CSVs.

Responsibilities:
- Read all 12 ORNL CSVs (6 fault types x paired baseline runs)
- Add a `source_run` identifier column
- Concatenate into one long-format DataFrame
- Construct the `fault_label` column (Normal vs. 6 fault types)
- Return a clean, typed DataFrame ready for feature engineering
"""

from pathlib import Path

import pandas as pd

RAW_DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


def load_raw_csvs(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Read every CSV in `raw_dir`, tag each with a `source_run`, and concatenate.

    Parameters
    ----------
    raw_dir:
        Directory containing the raw ORNL CSV files.

    Returns
    -------
    pandas.DataFrame
        Long-format DataFrame with one row per sample across all runs.
    """
    csv_paths = sorted(raw_dir.glob("*.csv"))
    if not csv_paths:
        raise FileNotFoundError(
            f"No CSV files found in {raw_dir}. Download the ORNL dataset first."
        )

    frames = []
    for path in csv_paths:
        df = pd.read_csv(path)
        df["source_run"] = path.stem
        frames.append(df)

    return pd.concat(frames, ignore_index=True)


def build_fault_label(df: pd.DataFrame) -> pd.DataFrame:
    """Derive the `fault_label` column from `source_run` naming conventions.

    This is a placeholder — update the mapping once the raw filenames are known.
    """
    df = df.copy()
    df["fault_label"] = df["source_run"].str.extract(r"([A-Za-z_]+)_\d+")[0]
    return df


def load_dataset(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    """Convenience wrapper: load raw CSVs and attach fault labels."""
    df = load_raw_csvs(raw_dir)
    return build_fault_label(df)
