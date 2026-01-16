from __future__ import annotations


import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import explained_variance_score, mean_absolute_error, mean_squared_error

from src import config
from src.dataset_builder import build_sequences
from src.feature_engineering import engineer_features, fill_engineered_nans
from src.io_utils import load_csv, load_json, load_pickle, save_json
from src.preprocessing import (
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


def update_runs_csv(metrics: dict) -> None:
    if not config.RUNS_CSV_PATH.exists():
        return
    lines = config.RUNS_CSV_PATH.read_text(encoding="utf-8").strip().splitlines()
    if len(lines) < 2:
        return
    header = lines[0]
    rows = lines[1:]
    for i in range(len(rows) - 1, -1, -1):
        if rows[i].split(",")[11] == "":
            parts = rows[i].split(",")
            parts[11] = f"{metrics['mae']:.4f}"
            parts[12] = f"{metrics['mape']:.4f}"
            parts[13] = f"{metrics['mse']:.4f}"
            parts[14] = f"{metrics['evs']:.4f}"
            rows[i] = ",".join(parts)
            break
    config.RUNS_CSV_PATH.write_text("\n".join([header] + rows) + "\n", encoding="utf-8")


def main() -> None:
    raw_df = load_csv(config.DATA_PATH)
    datetime_col = detect_datetime_column(raw_df)
    target_col = find_target_column(raw_df)

    df = parse_and_sort_datetime(raw_df, datetime_col)
    df_imputed, _ = impute_missing_values(df, datetime_col)
    df_features = engineer_features(
        df_imputed,
        datetime_col=datetime_col,
        target_col=target_col,
        lags=config.DEFAULT_FEATURE_LAGS,
        roll_windows=config.DEFAULT_ROLL_WINDOWS,
    )
    df_features = fill_engineered_nans(df_features, datetime_col)

    df_corrected = apply_saved_skew(df_features)

    split_start = df_corrected[datetime_col].min()
    split_end = split_start + pd.DateOffset(years=1)
    test_df = df_corrected[df_corrected[datetime_col] >= split_end].copy()

    selected_features = load_json(config.FEATURE_LIST_PATH)
    scaler = load_pickle(config.SCALER_PATH)

    test_features = test_df[selected_features].dropna()
    test_target = test_df.loc[test_features.index, target_col]
    scaled_test = scaler.transform(test_features)
    test_x_df = pd.DataFrame(scaled_test, columns=selected_features)

    window_config = load_json(config.WINDOW_CONFIG_PATH)
    window_size = int(window_config["chosen_window_rows"])
    x_test, y_test = build_sequences(test_x_df, test_target, window_size, horizon=1)
    if x_test.size == 0:
        raise ValueError("Not enough test data for evaluation")

    model = tf.keras.models.load_model(config.MODEL_PATH)
    preds = model.predict(x_test, verbose=0).reshape(-1)

    epsilon = 1e-6
    mae = mean_absolute_error(y_test, preds)
    mape = np.mean(np.abs((y_test - preds) / (y_test + epsilon))) * 100
    mse = mean_squared_error(y_test, preds)
    evs = explained_variance_score(y_test, preds)

    metrics = {"mae": mae, "mape": mape, "mse": mse, "evs": evs}
    save_json(config.METRICS_PATH, metrics)
    update_runs_csv(metrics)

    plot_len = min(200, len(y_test))
    plt.figure(figsize=(10, 4))
    plt.plot(y_test[-plot_len:], label="actual")
    plt.plot(preds[-plot_len:], label="predicted")
    plt.legend()
    plt.title("PM10 actual vs predicted")
    plot_path = config.PLOTS_DIR / "actual_vs_pred.png"
    plt.tight_layout()
    plt.savefig(plot_path)

    print(metrics)


if __name__ == "__main__":
    main()
