"""RQ2: supervised fault classification.

- Logistic regression baseline
- XGBoost and LightGBM models
- Run-aware train/val/test split (split by `source_run`, never by random rows)
- Class-imbalance handling (class weights or resampling)
- SHAP values on the best model
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit


def run_aware_split(df: pd.DataFrame, group_col: str = "source_run", test_size: float = 0.2, random_state: int = 42):
    """Split by `group_col` so an entire run is either train or test, never split across both."""
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_idx, test_idx = next(splitter.split(df, groups=df[group_col]))
    return df.iloc[train_idx].copy(), df.iloc[test_idx].copy()


def fit_logistic_baseline(X_train: pd.DataFrame, y_train: pd.Series) -> LogisticRegression:
    """Fit a class-weighted logistic regression baseline classifier."""
    model = LogisticRegression(class_weight="balanced", max_iter=1000)
    model.fit(X_train, y_train)
    return model


def fit_xgboost(X_train: pd.DataFrame, y_train: pd.Series):
    """Fit an XGBoost classifier."""
    from xgboost import XGBClassifier

    model = XGBClassifier(eval_metric="mlogloss")
    model.fit(X_train, y_train)
    return model


def fit_lightgbm(X_train: pd.DataFrame, y_train: pd.Series):
    """Fit a LightGBM classifier."""
    from lightgbm import LGBMClassifier

    model = LGBMClassifier(class_weight="balanced")
    model.fit(X_train, y_train)
    return model


def shap_values_for_model(model, X: pd.DataFrame):
    """Compute SHAP values for a fitted tree-based model."""
    import shap

    explainer = shap.TreeExplainer(model)
    return explainer.shap_values(X)
