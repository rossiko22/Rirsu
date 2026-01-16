from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "dataset_E408.csv"
MODELS_DIR = BASE_DIR / "models"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
EXPERIMENTS_DIR = BASE_DIR / "experiments"
PLOTS_DIR = EXPERIMENTS_DIR / "plots"

MODEL_PATH = MODELS_DIR / "base_rnn_model.keras"
SCALER_PATH = ARTIFACTS_DIR / "scaler.pkl"
FEATURE_LIST_PATH = ARTIFACTS_DIR / "feature_list.json"
WINDOW_CONFIG_PATH = ARTIFACTS_DIR / "window_config.json"
SKEW_TRANSFORMS_PATH = ARTIFACTS_DIR / "skew_transforms.json"
SKEW_TRANSFORMERS_PATH = ARTIFACTS_DIR / "skew_transformers.pkl"
IMPUTATION_CONFIG_PATH = ARTIFACTS_DIR / "imputation_config.json"
METRICS_PATH = EXPERIMENTS_DIR / "base_metrics.json"
EXP_LOG_PATH = EXPERIMENTS_DIR / "exp_log.md"
RUNS_CSV_PATH = EXPERIMENTS_DIR / "runs.csv"


@dataclass
class TrainConfig:
    random_seed: int = 42
    validation_split: float = 0.15
    batch_size: int = 32
    epochs: int = 40
    learning_rate: float = 1e-3
    model_type: str = "LSTM"
    units: int = 64
    layers: int = 2
    dropout: float = 0.2
    correlation_threshold: float = 0.95
    skew_threshold: float = 1.0
    mi_top_k: int = 25
    min_variance: float = 1e-5


DEFAULT_FEATURE_LAGS = [1, 3, 24]
DEFAULT_ROLL_WINDOWS = [3, 24]
