from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))
NF_REPO_DIR = ROOT_DIR / "literature_model" / "neuralforecast"
if NF_REPO_DIR.exists():
    sys.path.insert(0, str(NF_REPO_DIR))

try:
    from neuralforecast import NeuralForecast
except ImportError:
    from neuralforecast.core import NeuralForecast
from neuralforecast.models import NHITS

from src import config
from src.io_utils import load_json


def freq_from_seconds(seconds: float) -> str:
    if seconds % 86400 == 0:
        days = int(seconds / 86400)
        return "D" if days == 1 else f"{days}D"
    if seconds % 3600 == 0:
        hours = int(seconds / 3600)
        return "H" if hours == 1 else f"{hours}H"
    if seconds % 60 == 0:
        minutes = int(seconds / 60)
        return f"{minutes}min"
    return f"{int(seconds)}S"


def main() -> None:
    lit_dir = Path(__file__).resolve().parent
    data_dir = lit_dir / "data"
    outputs_dir = lit_dir / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    train_path = data_dir / "train.csv"
    if not train_path.exists():
        raise FileNotFoundError("Run convert_pm10_data.py first")

    train_df = pd.read_csv(train_path, parse_dates=["ds"])
    window_cfg = load_json(config.WINDOW_CONFIG_PATH)
    input_size = int(window_cfg["chosen_window_rows"])
    horizon = int(window_cfg["horizon"])
    freq = freq_from_seconds(float(window_cfg["time_delta_seconds"]))

    exog_cols = [col for col in train_df.columns if col not in {"unique_id", "ds", "y"}]

    model = NHITS(
        h=horizon,
        input_size=input_size,
        max_steps=300,
        learning_rate=1e-3,
        hist_exog_list=exog_cols,
    )

    nf = NeuralForecast(models=[model], freq=freq)
    start = time.time()
    nf.fit(df=train_df, val_size=max(1, int(0.1 * len(train_df))))
    duration = time.time() - start

    final_train_loss = None
    try:
        trainer = nf.models[0].trainer
        if trainer is not None:
            metrics = dict(trainer.callback_metrics)
            if "train_loss" in metrics:
                final_train_loss = float(metrics["train_loss"])
    except Exception:
        final_train_loss = None

    model_path = outputs_dir / "nhits_model.pkl"
    if hasattr(nf, "save"):
        nf.save(str(model_path), overwrite=True)
    else:
        import pickle

        with model_path.open("wb") as f:
            pickle.dump(nf, f)

    summary = {
        "input_size": input_size,
        "horizon": horizon,
        "freq": freq,
        "exog_count": len(exog_cols),
        "max_steps": 300,
        "learning_rate": 1e-3,
        "training_time_seconds": duration,
        "final_train_loss": final_train_loss,
    }
    (outputs_dir / "train_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
