"""Dataset helper.

Uses the Breast Cancer Wisconsin dataset that ships with scikit-learn,
so nothing has to be downloaded. Task: predict whether a tumour is
malignant (0) or benign (1) from 30 numeric features.
"""
import re

import pandas as pd
from sklearn.datasets import load_breast_cancer


def clean_name(name: str) -> str:
    """'mean radius' -> 'mean_radius' (safe SQL column name)."""
    return re.sub(r"[^0-9a-zA-Z]+", "_", name).strip("_").lower()


def load_dataset() -> tuple[pd.DataFrame, pd.Series]:
    raw = load_breast_cancer(as_frame=True)
    X = raw.data.rename(columns=clean_name)
    y = raw.target.rename("target")
    return X, y


def feature_columns() -> list[str]:
    X, _ = load_dataset()
    return list(X.columns)
