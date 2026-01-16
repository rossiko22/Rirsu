from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from src import config
from src.feature_engineering import engineer_features, fill_engineered_nans
from src.feature_selection import select_features
from src.io_utils import load_csv, load_pickle, save_json, save_pickle, load_json
from src.preprocessing import (
    apply_skew_corrections,
    detect_datetime_column,
    find_target_column,
    impute_missing_values,
    parse_and_sort_datetime,
)


def apply_saved_skew(df: pd.DataFrame) -> pd.DataFrame:
    transforms = load_json(config.SKEW_TRANSFORMS_PATH)
    transformers = load_pickle(config.SKEW_TRANSFORMERS_PATH)
    corrected = df.copy()

    for col, spec in transforms.items():
        if col not in corrected.columns:
            continue
        method = spec.get("method")
        if method == "log1p":
            corrected[col] = np.log1p(corrected[col])
        elif method == "yeo-johnson":
            transformer = transformers.get(col)
            if transformer is None:
                raise ValueError(f"Missing transformer for {col}")
            corrected[col] = transformer.transform(corrected[[col]])
    return corrected


def main() -> None:
    lit_dir = Path(__file__).resolve().parent
    data_dir = lit_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    raw_df = load_csv(config.DATA_PATH)
    datetime_col = detect_datetime_column(raw_df)
    target_col = find_target_column(raw_df)

    df = parse_and_sort_datetime(raw_df, datetime_col)
    df_imputed, imputation_config = impute_missing_values(df, datetime_col)
    df_features = engineer_features(
        df_imputed,
        datetime_col=datetime_col,
        target_col=target_col,
        lags=config.DEFAULT_FEATURE_LAGS,
        roll_windows=config.DEFAULT_ROLL_WINDOWS,
    )
    df_features = fill_engineered_nans(df_features, datetime_col)

    split_start = df_features[datetime_col].min()
    split_end = split_start + pd.DateOffset(years=1)
    if df_features[datetime_col].max() < split_end:
        raise ValueError("Dataset shorter than one year")

    if config.SKEW_TRANSFORMS_PATH.exists():
        df_corrected = apply_saved_skew(df_features)
    else:
        train_df = df_features[df_features[datetime_col] < split_end].copy()
        df_corrected, skew_transforms, skew_transformers = apply_skew_corrections(
            train_df,
            df_features,
            skew_threshold=config.TrainConfig().skew_threshold,
            exclude_cols=[],
        )
        save_json(config.SKEW_TRANSFORMS_PATH, skew_transforms)
        save_pickle(config.SKEW_TRANSFORMERS_PATH, skew_transformers)

    train_df = df_corrected[df_corrected[datetime_col] < split_end].copy()
    test_df = df_corrected[df_corrected[datetime_col] >= split_end].copy()

    numeric_cols = train_df.select_dtypes(include=[np.number]).columns.tolist()
    feature_cols = [col for col in numeric_cols if col != target_col]

    if config.FEATURE_LIST_PATH.exists():
        selected_features = load_json(config.FEATURE_LIST_PATH)
    else:
        selected_features, _ = select_features(
            train_df,
            feature_cols=feature_cols,
            target_col=target_col,
            variance_threshold=config.TrainConfig().min_variance,
            correlation_threshold=config.TrainConfig().correlation_threshold,
            mi_top_k=config.TrainConfig().mi_top_k,
        )
        save_json(config.FEATURE_LIST_PATH, selected_features)

    if config.SCALER_PATH.exists():
        scaler = load_pickle(config.SCALER_PATH)
        train_features_scaled = pd.DataFrame(
            scaler.transform(train_df[selected_features]),
            columns=selected_features,
            index=train_df.index,
        )
        test_features_scaled = pd.DataFrame(
            scaler.transform(test_df[selected_features]),
            columns=selected_features,
            index=test_df.index,
        )
    else:
        train_features_scaled = train_df[selected_features]
        test_features_scaled = test_df[selected_features]

    train_out = pd.DataFrame(
        {
            "unique_id": "pm10",
            "ds": train_df[datetime_col],
            "y": train_df[target_col],
        }
    )
    test_out = pd.DataFrame(
        {
            "unique_id": "pm10",
            "ds": test_df[datetime_col],
            "y": test_df[target_col],
        }
    )

    for col in selected_features:
        train_out[col] = train_features_scaled[col]
        test_out[col] = test_features_scaled[col]

    train_out.to_csv(data_dir / "train.csv", index=False)
    test_out.to_csv(data_dir / "test.csv", index=False)

    meta = {
        "datetime_col": datetime_col,
        "target_col": target_col,
        "selected_features": selected_features,
        "train_rows": len(train_out),
        "test_rows": len(test_out),
    }
    (data_dir / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
