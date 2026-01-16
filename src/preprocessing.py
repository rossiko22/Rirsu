from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.preprocessing import PowerTransformer


def detect_datetime_column(df: pd.DataFrame) -> str:
    candidates = []
    for col in df.columns:
        if any(key in col.lower() for key in ["time", "date", "datetime", "timestamp"]):
            candidates.append(col)
    if not candidates:
        raise ValueError("No datetime column candidate found")

    best_col = None
    best_ratio = -1.0
    for col in candidates:
        parsed = pd.to_datetime(df[col], errors="coerce")
        ratio = parsed.notna().mean()
        if ratio > best_ratio:
            best_ratio = ratio
            best_col = col

    if best_col is None or best_ratio <= 0:
        raise ValueError("Failed to parse any datetime column")
    return best_col


def find_target_column(df: pd.DataFrame, target_name: str = "pm10") -> str:
    matches = [col for col in df.columns if col.lower() == target_name.lower()]
    if not matches:
        raise ValueError("Target column pm10 not found")
    return matches[0]


def parse_and_sort_datetime(df: pd.DataFrame, datetime_col: str) -> pd.DataFrame:
    df = df.copy()
    df[datetime_col] = pd.to_datetime(df[datetime_col], errors="coerce")
    df = df.dropna(subset=[datetime_col])
    df = df.sort_values(datetime_col).reset_index(drop=True)
    return df


def report_missingness(df: pd.DataFrame) -> Dict[str, float]:
    return (df.isna().mean() * 100).round(2).to_dict()


def impute_missing_values(
    df: pd.DataFrame, datetime_col: str
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    non_numeric_cols = [c for c in df.columns if c not in numeric_cols and c != datetime_col]

    df = df.set_index(datetime_col)
    if numeric_cols:
        df[numeric_cols] = df[numeric_cols].interpolate(method="time", limit_direction="both")
        df[numeric_cols] = df[numeric_cols].ffill().bfill()

    if non_numeric_cols:
        df = df.drop(columns=non_numeric_cols)

    df = df.reset_index()
    imputation_config = {
        "numeric_columns": numeric_cols,
        "dropped_non_numeric_columns": non_numeric_cols,
        "methods": {
            "numeric": "time_interpolation_then_ffill_bfill",
            "non_numeric": "dropped",
        },
    }
    return df, imputation_config


def apply_skew_corrections(
    train_df: pd.DataFrame,
    full_df: pd.DataFrame,
    skew_threshold: float,
    exclude_cols: List[str] | None = None,
) -> Tuple[pd.DataFrame, Dict[str, Dict[str, object]], Dict[str, PowerTransformer]]:
    exclude_cols = exclude_cols or []
    numeric_cols = [
        c for c in train_df.select_dtypes(include=[np.number]).columns if c not in exclude_cols
    ]

    transforms: Dict[str, Dict[str, object]] = {}
    transformers: Dict[str, PowerTransformer] = {}
    corrected = full_df.copy()

    for col in numeric_cols:
        series = train_df[col].dropna()
        if series.empty:
            continue
        skew = series.skew()
        if np.isnan(skew) or abs(skew) <= skew_threshold:
            continue

        min_val = series.min()
        if min_val > 0:
            corrected[col] = np.log1p(corrected[col])
            transforms[col] = {"method": "log1p"}
        else:
            transformer = PowerTransformer(method="yeo-johnson", standardize=False)
            transformer.fit(train_df[[col]])
            corrected[col] = transformer.transform(full_df[[col]])
            transforms[col] = {"method": "yeo-johnson"}
            transformers[col] = transformer

    return corrected, transforms, transformers
