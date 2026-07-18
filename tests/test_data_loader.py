"""Tests for src/data_loader.py."""

import pandas as pd
import pytest

from src.data_loader import build_fault_label, load_raw_csvs


def test_load_raw_csvs_raises_when_empty(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_raw_csvs(tmp_path)


def test_build_fault_label_extracts_prefix():
    df = pd.DataFrame({"source_run": ["condenser_fouling_01", "normal_02"]})
    result = build_fault_label(df)
    assert list(result["fault_label"]) == ["condenser_fouling", "normal"]
