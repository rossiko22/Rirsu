from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd


def compute_time_delta_seconds(df: pd.DataFrame, datetime_col: str) -> float:
    timestamps = df[datetime_col].sort_values().values
    if len(timestamps) < 2:
        raise ValueError("Not enough timestamps to compute frequency")
    deltas = (pd.Series(timestamps).diff().dropna().dt.total_seconds()).values
    median_delta = float(np.median(deltas))
    if median_delta <= 0:
        raise ValueError("Non-positive median time delta")
    return median_delta


def choose_window_size(max_rows_week: int) -> int:
    if max_rows_week < 2:
        raise ValueError("Max rows per week too small")
    return min(24, max_rows_week)


def build_sequences(
    features: pd.DataFrame, target: pd.Series, window: int, horizon: int
) -> Tuple[np.ndarray, np.ndarray]:
    if len(features) != len(target):
        raise ValueError("Features and target length mismatch")

    x_list = []
    y_list = []
    max_index = len(features) - window - horizon + 1
    for i in range(max_index):
        x_window = features.iloc[i : i + window].values
        y_value = target.iloc[i + window + horizon - 1]
        x_list.append(x_window)
        y_list.append(y_value)
    return np.array(x_list), np.array(y_list)


def build_window_config(df: pd.DataFrame, datetime_col: str, horizon: int) -> Dict[str, float]:
    time_delta_seconds = compute_time_delta_seconds(df, datetime_col)
    max_rows_week = int((7 * 24 * 3600) / time_delta_seconds)
    window_rows = choose_window_size(max_rows_week)
    return {
        "time_delta_seconds": time_delta_seconds,
        "max_rows_week": max_rows_week,
        "chosen_window_rows": window_rows,
        "horizon": horizon,
    }
