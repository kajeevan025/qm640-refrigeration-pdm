"""Shared evaluation metrics used consistently across RQ2 and RQ3."""

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def accuracy(y_true, y_pred) -> float:
    return accuracy_score(y_true, y_pred)


def precision(y_true, y_pred, average: str = "weighted") -> float:
    return precision_score(y_true, y_pred, average=average, zero_division=0)


def recall(y_true, y_pred, average: str = "weighted") -> float:
    return recall_score(y_true, y_pred, average=average, zero_division=0)


def f1(y_true, y_pred, average: str = "weighted") -> float:
    return f1_score(y_true, y_pred, average=average, zero_division=0)


def roc_auc(y_true, y_score, average: str = "weighted", multi_class: str = "ovr") -> float:
    return roc_auc_score(y_true, y_score, average=average, multi_class=multi_class)
