"""RQ3: unsupervised anomaly detection for early fault warning.

- Isolation Forest trained only on fault-free baseline data
- Local Outlier Factor as a comparison
- Mann-Whitney U test: are fault-interval anomaly scores significantly higher?
- Lead-time calculation: how far before the true fault does the anomaly flag fire?
"""

import pandas as pd
from scipy.stats import mannwhitneyu
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor


def fit_isolation_forest(baseline_df: pd.DataFrame, feature_cols: list[str], random_state: int = 42) -> IsolationForest:
    """Fit an Isolation Forest on fault-free baseline data only."""
    model = IsolationForest(random_state=random_state)
    model.fit(baseline_df[feature_cols])
    return model


def local_outlier_scores(df: pd.DataFrame, feature_cols: list[str], n_neighbors: int = 20):
    """Fit/predict Local Outlier Factor scores for comparison against Isolation Forest."""
    lof = LocalOutlierFactor(n_neighbors=n_neighbors, novelty=False)
    labels = lof.fit_predict(df[feature_cols])
    return labels, lof.negative_outlier_factor_


def compare_fault_vs_normal_scores(fault_scores, normal_scores):
    """Mann-Whitney U test comparing anomaly scores during fault intervals vs. normal operation."""
    statistic, p_value = mannwhitneyu(fault_scores, normal_scores, alternative="greater")
    return {"statistic": statistic, "p_value": p_value}


def lead_time_seconds(flag_timestamp, true_fault_timestamp) -> float:
    """Seconds between the anomaly flag firing and the true, labeled fault onset."""
    return (true_fault_timestamp - flag_timestamp).total_seconds()
