from __future__ import annotations

import json
import shutil
import uuid
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import explained_variance_score, mean_absolute_error, mean_squared_error
from sklearn.preprocessing import StandardScaler

from src import config
from src.dataset_builder import build_sequences, build_window_config
from src.feature_engineering import engineer_features, fill_engineered_nans
from src.feature_selection import select_features
from src.io_utils import ensure_dir, load_csv, save_json, save_pickle
from src.model_rnn import build_rnn_model
from src.preprocessing import (
    apply_skew_corrections,
    detect_datetime_column,
    find_target_column,
    impute_missing_values,
    parse_and_sort_datetime,
    report_missingness,
)


def set_seeds(seed: int) -> None:
    np.random.seed(seed)
    tf.random.set_seed(seed)


def log_experiment(lines: list[str]) -> None:
    ensure_dir(config.EXPERIMENTS_DIR)
    with config.EXP_LOG_PATH.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def ensure_runs_csv() -> None:
    ensure_dir(config.EXPERIMENTS_DIR)
    if not config.RUNS_CSV_PATH.exists():
        header = (
            "run_id,date_time,model_type,window_W,units,layers,dropout,lr,batch_size,"
            "epochs,val_loss,test_mae,test_mape,test_mse,test_evs\n"
        )
        config.RUNS_CSV_PATH.write_text(header, encoding="utf-8")


def append_run_row(payload: dict) -> None:
    ensure_runs_csv()
    row = (
        f"{payload['run_id']},{payload['date_time']},{payload['model_type']},"
        f"{payload['window_W']},{payload['units']},{payload['layers']},"
        f"{payload['dropout']},{payload['lr']},{payload['batch_size']},"
        f"{payload['epochs']},{payload['val_loss']},{payload['test_mae']},"
        f"{payload['test_mape']},{payload['test_mse']},{payload['test_evs']}\n"
    )
    with config.RUNS_CSV_PATH.open("a", encoding="utf-8") as f:
        f.write(row)


def main() -> None:
    ensure_dir(config.MODELS_DIR)
    ensure_dir(config.ARTIFACTS_DIR)
    ensure_dir(config.PLOTS_DIR)

    train_cfg = config.TrainConfig()
    set_seeds(train_cfg.random_seed)

    raw_df = load_csv(config.DATA_PATH)
    datetime_col = detect_datetime_column(raw_df)
    target_col = find_target_column(raw_df)

    df = parse_and_sort_datetime(raw_df, datetime_col)
    schema_lines = ["## Dataset schema", "", "columns and dtypes:"]
    schema_lines.extend([f"- {col}: {dtype}" for col, dtype in df.dtypes.items()])

    missingness = report_missingness(df)
    missing_lines = ["", "## Missingness report"]
    missing_lines.extend([f"- {col}: {pct}%" for col, pct in missingness.items()])

    df_imputed, imputation_config = impute_missing_values(df, datetime_col)
    imputation_config["target_col"] = target_col
    imputation_config["datetime_col"] = datetime_col
    save_json(config.IMPUTATION_CONFIG_PATH, imputation_config)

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

    train_df = df_features[df_features[datetime_col] < split_end].copy()
    test_df = df_features[df_features[datetime_col] >= split_end].copy()

    split_lines = [
        "",
        "## Train/test split",
        f"- train start: {split_start}",
        f"- train end: {split_end}",
        f"- test start: {split_end}",
        f"- test end: {df_features[datetime_col].max()}",
    ]

    numeric_cols = train_df.select_dtypes(include=[np.number]).columns.tolist()
    df_corrected, skew_transforms, skew_transformers = apply_skew_corrections(
        train_df,
        df_features,
        skew_threshold=train_cfg.skew_threshold,
        exclude_cols=[],
    )
    save_json(config.SKEW_TRANSFORMS_PATH, skew_transforms)
    save_pickle(config.SKEW_TRANSFORMERS_PATH, skew_transformers)

    train_df = df_corrected[df_corrected[datetime_col] < split_end].copy()
    test_df = df_corrected[df_corrected[datetime_col] >= split_end].copy()

    feature_cols = [col for col in numeric_cols if col != target_col]

    selected_features, selection_info = select_features(
        train_df,
        feature_cols=feature_cols,
        target_col=target_col,
        variance_threshold=train_cfg.min_variance,
        correlation_threshold=train_cfg.correlation_threshold,
        mi_top_k=train_cfg.mi_top_k,
    )
    if not selected_features:
        raise ValueError("No features selected after feature selection")

    save_json(config.FEATURE_LIST_PATH, selected_features)

    selection_lines = ["", "## Feature engineering", "- time features: hour, day, weekday, month"]
    selection_lines.extend(
        ["- cyclical features: hour_sin, hour_cos, month_sin, month_cos"]
    )
    selection_lines.extend(
        [f"- lag features: {config.DEFAULT_FEATURE_LAGS}", f"- rolling windows: {config.DEFAULT_ROLL_WINDOWS}"]
    )
    selection_lines.extend(["", "## Feature selection"])
    selection_lines.append(f"- kept features: {len(selected_features)}")
    selection_lines.append(f"- dropped_by_variance: {selection_info['dropped_by_variance']}")
    selection_lines.append(f"- dropped_by_correlation: {selection_info['dropped_by_correlation']}")
    selection_lines.append(f"- dropped_by_mi: {selection_info['dropped_by_mi']}")

    window_config = build_window_config(df_corrected, datetime_col, horizon=1)
    save_json(config.WINDOW_CONFIG_PATH, window_config)

    window_lines = [
        "",
        "## Window configuration",
        f"- time_delta_seconds: {window_config['time_delta_seconds']}",
        f"- max_rows_week: {window_config['max_rows_week']}",
        f"- chosen_window_rows: {window_config['chosen_window_rows']}",
    ]

    scaler = StandardScaler()
    train_features = train_df[selected_features]
    train_target = train_df[target_col]
    scaler.fit(train_features)
    save_pickle(config.SCALER_PATH, scaler)

    scaled_train = scaler.transform(train_features)
    train_x_df = pd.DataFrame(scaled_train, columns=selected_features)

    test_features = test_df[selected_features]
    test_target = test_df[target_col]
    scaled_test = scaler.transform(test_features)
    test_x_df = pd.DataFrame(scaled_test, columns=selected_features)

    window_size = int(window_config["chosen_window_rows"])
    x_train, y_train = build_sequences(train_x_df, train_target, window_size, horizon=1)
    x_test, y_test = build_sequences(test_x_df, test_target, window_size, horizon=1)
    if x_train.size == 0 or x_test.size == 0:
        raise ValueError("Not enough data after windowing for train/test sequences")

    model_variants = [
        {
            "model_type": "LSTM",
            "units": 64,
            "layers": 2,
            "dropout": 0.2,
            "learning_rate": 1e-3,
            "batch_size": 32,
            "epochs": 50,
        },
        {
            "model_type": "GRU",
            "units": 64,
            "layers": 2,
            "dropout": 0.1,
            "learning_rate": 5e-4,
            "batch_size": 32,
            "epochs": 50,
        },
        {
            "model_type": "LSTM",
            "units": 128,
            "layers": 2,
            "dropout": 0.2,
            "learning_rate": 1e-3,
            "batch_size": 64,
            "epochs": 60,
        },
    ]

    best_val_loss = float("inf")
    best_run_id = None
    best_model_path = None

    for idx, variant in enumerate(model_variants, start=1):
        print("\n" + "=" * 72)
        print(
            f"Training variant {idx}/{len(model_variants)}: "
            f"{variant['model_type']} units={variant['units']} "
            f"layers={variant['layers']} dropout={variant['dropout']} "
            f"lr={variant['learning_rate']} batch={variant['batch_size']} "
            f"epochs={variant['epochs']}"
        )
        print("=" * 72)
        run_id = str(uuid.uuid4())
        model = build_rnn_model(
            input_shape=(x_train.shape[1], x_train.shape[2]),
            model_type=variant["model_type"],
            units=variant["units"],
            layers_count=variant["layers"],
            dropout=variant["dropout"],
            learning_rate=variant["learning_rate"],
        )

        checkpoint_path = config.MODELS_DIR / f"ckpt_{run_id}.keras"
        callbacks = [
            tf.keras.callbacks.EarlyStopping(patience=8, restore_best_weights=True),
            tf.keras.callbacks.ReduceLROnPlateau(patience=4, factor=0.5),
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(checkpoint_path),
                save_best_only=True,
                monitor="val_loss",
            ),
        ]

        history = model.fit(
            x_train,
            y_train,
            validation_split=train_cfg.validation_split,
            epochs=variant["epochs"],
            batch_size=variant["batch_size"],
            callbacks=callbacks,
            verbose=2,
        )

        history_path = config.EXPERIMENTS_DIR / f"history_{run_id}.json"
        with history_path.open("w", encoding="utf-8") as f:
            json.dump(history.history, f, indent=2)

        val_loss = min(history.history.get("val_loss", [np.inf]) or [np.inf])
        preds = model.predict(x_test, verbose=0).reshape(-1)
        epsilon = 1e-6
        mae = mean_absolute_error(y_test, preds)
        mape = np.mean(np.abs((y_test - preds) / (y_test + epsilon))) * 100
        mse = mean_squared_error(y_test, preds)
        evs = explained_variance_score(y_test, preds)

        append_run_row(
            {
                "run_id": run_id,
                "date_time": datetime.now(timezone.utc).isoformat(),
                "model_type": variant["model_type"],
                "window_W": window_size,
                "units": variant["units"],
                "layers": variant["layers"],
                "dropout": variant["dropout"],
                "lr": variant["learning_rate"],
                "batch_size": variant["batch_size"],
                "epochs": variant["epochs"],
                "val_loss": f"{val_loss:.4f}",
                "test_mae": f"{mae:.4f}",
                "test_mape": f"{mape:.4f}",
                "test_mse": f"{mse:.4f}",
                "test_evs": f"{evs:.4f}",
            }
        )

        if val_loss < best_val_loss and checkpoint_path.exists():
            best_val_loss = val_loss
            best_run_id = run_id
            best_model_path = checkpoint_path

    if best_model_path is not None:
        shutil.copy(best_model_path, config.MODEL_PATH)
    else:
        raise ValueError("No trained model checkpoints found")

    log_lines = [
        "# Experiment log",
        *schema_lines,
        *missing_lines,
        "",
        "## Imputation strategy",
        f"- numeric: {imputation_config['methods']['numeric']}",
        f"- non_numeric: {imputation_config['methods']['non_numeric']}",
        "",
        "## Skewness corrections",
        f"- threshold: {train_cfg.skew_threshold}",
        f"- applied: {skew_transforms}",
        *selection_lines,
        *window_lines,
        "",
        "## Hyperparameter attempts",
        "- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50",
        "- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50",
        "- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60",
        f"- best_run_id: {best_run_id}",
    ]
    log_experiment(log_lines)

    print(f"Training complete. Test samples: {x_test.shape[0]}")


if __name__ == "__main__":
    main()
