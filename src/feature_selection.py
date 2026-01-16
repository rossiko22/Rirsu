from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.feature_selection import VarianceThreshold, mutual_info_regression


def variance_filter(
    features: pd.DataFrame, threshold: float
) -> Tuple[pd.DataFrame, List[str]]:
    selector = VarianceThreshold(threshold=threshold)
    selector.fit(features)
    kept_mask = selector.get_support()
    kept_cols = features.columns[kept_mask].tolist()
    dropped = [col for col in features.columns if col not in kept_cols]
    return features[kept_cols], dropped


def correlation_filter(features: pd.DataFrame, threshold: float) -> Tuple[List[str], List[str]]:
    corr = features.corr().abs()
    upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
    to_drop = [column for column in upper.columns if any(upper[column] > threshold)]
    kept = [col for col in features.columns if col not in to_drop]
    return kept, to_drop


def mutual_info_filter(
    features: pd.DataFrame, target: pd.Series, top_k: int
) -> Tuple[List[str], List[str]]:
    if features.empty:
        return [], []
    k = min(top_k, features.shape[1])
    scores = mutual_info_regression(features, target, random_state=42)
    score_series = pd.Series(scores, index=features.columns)
    top_features = score_series.sort_values(ascending=False).head(k).index.tolist()
    dropped = [col for col in features.columns if col not in top_features]
    return top_features, dropped


def select_features(
    train_df: pd.DataFrame,
    feature_cols: List[str],
    target_col: str,
    variance_threshold: float,
    correlation_threshold: float,
    mi_top_k: int,
) -> Tuple[List[str], Dict[str, object]]:
    if not feature_cols:
        raise ValueError("No candidate features provided for selection")
    feature_cols_unique = list(dict.fromkeys(feature_cols))
    cols = feature_cols_unique + ([] if target_col in feature_cols_unique else [target_col])
    data = train_df[cols].dropna()
    x = data[feature_cols_unique]
    y = data[target_col]

    x_var, dropped_var = variance_filter(x, variance_threshold)
    kept_after_corr, dropped_corr = correlation_filter(x_var, correlation_threshold)
    x_corr = x_var[kept_after_corr]

    kept_after_mi, dropped_mi = mutual_info_filter(x_corr, y, mi_top_k)
    selection_info = {
        "dropped_by_variance": dropped_var,
        "dropped_by_correlation": dropped_corr,
        "dropped_by_mi": dropped_mi,
        "kept": kept_after_mi,
    }
    return kept_after_mi, selection_info
