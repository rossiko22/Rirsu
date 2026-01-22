from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
import pandas as pd
import tensorflow as tf

from src import config
from src.feature_engineering import engineer_features, fill_engineered_nans
from src.io_utils import load_json, load_pickle
from src.preprocessing import impute_missing_values


class InferencePipeline:
    def __init__(self) -> None:
        self.model = tf.keras.models.load_model(config.MODEL_PATH)
        self.scaler = load_pickle(config.SCALER_PATH)
        self.feature_list = load_json(config.FEATURE_LIST_PATH)
        self.window_config = load_json(config.WINDOW_CONFIG_PATH)
        self.skew_transforms = load_json(config.SKEW_TRANSFORMS_PATH)
        self.skew_transformers = load_pickle(config.SKEW_TRANSFORMERS_PATH)
        self.imputation_config = load_json(config.IMPUTATION_CONFIG_PATH)

    def _apply_saved_skew(self, df: pd.DataFrame) -> pd.DataFrame:
        corrected = df.copy()
        for col, spec in self.skew_transforms.items():
            if col not in corrected.columns:
                continue
            method = spec.get("method")
            if method == "log1p":
                corrected[col] = np.log1p(corrected[col])
            elif method == "yeo-johnson":
                transformer = self.skew_transformers.get(col)
                if transformer is None:
                    raise ValueError(f"Missing transformer for {col}")
                corrected[col] = transformer.transform(corrected[[col]])
        return corrected

    def _validate_sequence(self, sequence: List[Dict[str, Any]]) -> None:
        if not isinstance(sequence, list):
            raise ValueError("sequence must be a list")
        expected_len = int(self.window_config["chosen_window_rows"])
        if len(sequence) != expected_len:
            raise ValueError(f"sequence length must be {expected_len}")

        required_cols = set(self.imputation_config.get("numeric_columns", []))
        if not required_cols:
            raise ValueError("No required numeric columns found in artifacts")
        for idx, row in enumerate(sequence):
            if "timestamp" not in row:
                raise ValueError("timestamp is required in each sequence item")
            missing = required_cols - set(row.keys())
            if missing:
                raise ValueError(f"missing required fields at index {idx}: {sorted(missing)}")

    def predict(self, payload: Dict[str, Any]) -> float:
        if "sequence" not in payload:
            raise ValueError("payload must include sequence")
        sequence = payload["sequence"]
        self._validate_sequence(sequence)

        df = pd.DataFrame(sequence)
        datetime_col = self.imputation_config.get("datetime_col", "datetime")
        target_col = self.imputation_config.get("target_col", "pm10")
        df = df.rename(columns={"timestamp": datetime_col})
        df[datetime_col] = pd.to_datetime(df[datetime_col], errors="coerce")
        if df[datetime_col].isna().any():
            raise ValueError("invalid timestamp format")
        df = df.sort_values(datetime_col).reset_index(drop=True)

        df_imputed, _ = impute_missing_values(df, datetime_col)
        df_features = engineer_features(
            df_imputed,
            datetime_col=datetime_col,
            target_col=target_col,
            lags=config.DEFAULT_FEATURE_LAGS,
            roll_windows=config.DEFAULT_ROLL_WINDOWS,
        )
        df_features = fill_engineered_nans(df_features, datetime_col)
        df_corrected = self._apply_saved_skew(df_features)

        features = df_corrected[self.feature_list]
        scaled = self.scaler.transform(features)
        window = int(self.window_config["chosen_window_rows"])
        x = scaled[-window:]
        x = np.expand_dims(x, axis=0)

        prediction = self.model.predict(x, verbose=0).reshape(-1)[0]
        return float(prediction)

    def predictAPI(self, payload: Dict[str, Any]) -> float:
        if "sequence" not in payload:
            raise ValueError("payload must include sequence")
        sequence = payload["sequence"]
        self._validate_sequence(sequence)

        df = pd.DataFrame(sequence)
        datetime_col = self.imputation_config.get("datetime_col", "datetime")
        target_col = self.imputation_config.get("target_col", "pm10")

        df = df.rename(columns={"timestamp": datetime_col})
        df[datetime_col] = pd.to_datetime(df[datetime_col], errors="coerce")
        if df[datetime_col].isna().any():
            raise ValueError("invalid timestamp format")

        df = df.sort_values(datetime_col).reset_index(drop=True)

        # Imputation and feature engineering (same as training)
        df_imputed, _ = impute_missing_values(df, datetime_col)
        df_features = engineer_features(
            df_imputed,
            datetime_col=datetime_col,
            target_col=target_col,
            lags=config.DEFAULT_FEATURE_LAGS,
            roll_windows=config.DEFAULT_ROLL_WINDOWS,
        )
        df_features = fill_engineered_nans(df_features, datetime_col)

        # Apply saved skew transforms
        df_corrected = self._apply_saved_skew(df_features)

        # Select and scale features
        features = df_corrected[self.feature_list]
        scaled = self.scaler.transform(features)

        window = int(self.window_config["chosen_window_rows"])
        x = scaled[-window:]
        x = np.expand_dims(x, axis=0)

        # Predict in transformed space
        prediction = self.model.predict(x, verbose=0).reshape(-1)[0]

        # Inverse transform target (PM10) back to real scale
        spec = self.skew_transforms.get(target_col)
        if spec:
            method = spec.get("method")
            if method == "log1p":
                prediction = np.expm1(prediction)
            elif method == "yeo-johnson":
                transformer = self.skew_transformers.get(target_col)
                if transformer is None:
                    raise ValueError(f"Missing transformer for {target_col}")
                prediction = transformer.inverse_transform([[prediction]])[0, 0]

        return float(prediction)
