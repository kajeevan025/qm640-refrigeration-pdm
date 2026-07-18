"""RQ1: statistical association between operating conditions and fault presence.

- Point-biserial/Pearson correlation of each operating condition vs. fault presence
- Multivariable logistic regression with Wald tests + odds ratios
- VIF check for multicollinearity
- Chi-square test: fault type vs. affected subsystem
"""

import pandas as pd
import statsmodels.api as sm
from scipy.stats import chi2_contingency, pointbiserialr
from statsmodels.stats.outliers_influence import variance_inflation_factor


def correlation_with_fault(df: pd.DataFrame, feature_cols: list[str], fault_col: str) -> pd.DataFrame:
    """Point-biserial correlation of each feature against a binary fault indicator."""
    rows = []
    for col in feature_cols:
        corr, p_value = pointbiserialr(df[fault_col], df[col])
        rows.append({"feature": col, "correlation": corr, "p_value": p_value})
    return pd.DataFrame(rows)


def logistic_regression_wald(df: pd.DataFrame, feature_cols: list[str], fault_col: str):
    """Fit a logistic regression and return the fitted statsmodels result (Wald tests, odds ratios)."""
    X = sm.add_constant(df[feature_cols])
    y = df[fault_col]
    model = sm.Logit(y, X).fit(disp=False)
    return model


def compute_vif(df: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
    """Variance Inflation Factor for each feature, to check multicollinearity."""
    X = sm.add_constant(df[feature_cols])
    vif_data = pd.DataFrame({"feature": X.columns})
    vif_data["vif"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]
    return vif_data[vif_data["feature"] != "const"].reset_index(drop=True)


def fault_subsystem_chi_square(df: pd.DataFrame, fault_col: str, subsystem_col: str):
    """Chi-square test of independence between fault type and affected subsystem."""
    contingency = pd.crosstab(df[fault_col], df[subsystem_col])
    chi2, p_value, dof, expected = chi2_contingency(contingency)
    return {"chi2": chi2, "p_value": p_value, "dof": dof, "expected": expected}
