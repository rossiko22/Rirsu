from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd


def add_time_features(df: pd.DataFrame, datetime_col: str) -> pd.DataFrame:
    df = df.copy()
    dt = df[datetime_col]
    df["hour"] = dt.dt.hour
    df["day"] = dt.dt.day
    df["weekday"] = dt.dt.weekday
    df["month"] = dt.dt.month

    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
    df["month_sin"] = np.sin(2 * np.pi * df["month"] / 12)
    df["month_cos"] = np.cos(2 * np.pi * df["month"] / 12)
    return df


def add_lag_features(df: pd.DataFrame, target_col: str, lags: List[int]) -> pd.DataFrame:
    df = df.copy()
    for lag in lags:
        df[f"{target_col}_lag{lag}"] = df[target_col].shift(lag)
    return df


def add_rolling_features(
    df: pd.DataFrame, target_col: str, windows: List[int]
) -> pd.DataFrame:
    df = df.copy()
    shifted = df[target_col].shift(1)
    for window in windows:
        df[f"{target_col}_roll_mean{window}"] = shifted.rolling(window=window).mean()
        df[f"{target_col}_roll_std{window}"] = shifted.rolling(window=window).std()
    return df


def engineer_features(
    df: pd.DataFrame,
    datetime_col: str,
    target_col: str,
    lags: List[int],
    roll_windows: List[int],
) -> pd.DataFrame:
    df = add_time_features(df, datetime_col)
    df = add_lag_features(df, target_col, lags)
    df = add_rolling_features(df, target_col, roll_windows)
    return df


def fill_engineered_nans(df: pd.DataFrame, datetime_col: str) -> pd.DataFrame:
    df = df.copy()
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        df[numeric_cols] = df[numeric_cols].ffill()
        df[numeric_cols] = df[numeric_cols].fillna(0.0)
    return df
