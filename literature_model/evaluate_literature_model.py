from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import explained_variance_score, mean_absolute_error, mean_squared_error

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

try:
    from neuralforecast import NeuralForecast
except ImportError:
    from neuralforecast.core import NeuralForecast

from src import config
from src.io_utils import load_json


def load_model(path: Path) -> NeuralForecast:
    if hasattr(NeuralForecast, "load"):
        return NeuralForecast.load(str(path))
    import pickle

    with path.open("rb") as f:
        return pickle.load(f)


def main() -> None:
    lit_dir = Path(__file__).resolve().parent
    data_dir = lit_dir / "data"
    outputs_dir = lit_dir / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    test_path = data_dir / "test.csv"
    model_path = outputs_dir / "nhits_model.pkl"
    if not test_path.exists() or not model_path.exists():
        raise FileNotFoundError("Run convert_pm10_data.py and train_literature_model.py first")

    test_df = pd.read_csv(test_path, parse_dates=["ds"])
    nf = load_model(model_path)
    preds_df = nf.predict(df=test_df)

    model_name = [col for col in preds_df.columns if col not in {"unique_id", "ds"}][0]
    preds = preds_df[model_name].values
    actual = test_df["y"].values[: len(preds)]

    epsilon = 1e-6
    mae = mean_absolute_error(actual, preds)
    mape = np.mean(np.abs((actual - preds) / (actual + epsilon))) * 100
    mse = mean_squared_error(actual, preds)
    evs = explained_variance_score(actual, preds)

    metrics = {"mae": mae, "mape": mape, "mse": mse, "evs": evs}
    (outputs_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    np.save(outputs_dir / "predictions.npy", preds)

    plot_len = min(200, len(actual))
    plt.figure(figsize=(10, 4))
    plt.plot(actual[-plot_len:], label="actual")
    plt.plot(preds[-plot_len:], label="predicted")
    plt.legend()
    plt.title("N-HiTS actual vs predicted")
    plt.tight_layout()
    plt.savefig(outputs_dir / "plot.png")


if __name__ == "__main__":
    main()
