"""Feature engineering for the refrigeration FDD dataset (air-temp diff, superheat, etc.)."""

import pandas as pd


def add_air_temp_diff(df: pd.DataFrame, supply_col: str, return_col: str) -> pd.DataFrame:
    """Add the supply/return air temperature differential as a new column."""
    df = df.copy()
    df["air_temp_diff"] = df[return_col] - df[supply_col]
    return df


def add_superheat(df: pd.DataFrame, suction_temp_col: str, sat_temp_col: str) -> pd.DataFrame:
    """Add compressor suction superheat as a new column."""
    df = df.copy()
    df["superheat"] = df[suction_temp_col] - df[sat_temp_col]
    return df
