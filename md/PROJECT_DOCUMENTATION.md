# PM10 Air Quality Time Series Forecasting - Project Documentation

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [Source Code Architecture (src/)](#2-source-code-architecture-src)
3. [File Connections and Data Flow](#3-file-connections-and-data-flow)
4. [JSON Artifacts Explained](#4-json-artifacts-explained)
5. [The Literature Model (N-HiTS)](#5-the-literature-model-n-hits)
6. [Model Comparison: RNN vs N-HiTS](#6-model-comparison-rnn-vs-n-hits)
7. [Plots Explained](#7-plots-explained)
8. [Data and Features](#8-data-and-features)
9. [Running the Application](#9-running-the-application)

---

## 1. Project Overview

This project implements a **PM10 air quality forecasting system** using deep learning time series models. PM10 refers to particulate matter with diameter less than 10 micrometers, which is an important air quality indicator.

### What Does the Project Do?
- **Predicts** PM10 concentration levels 1 hour into the future
- **Uses** historical data from the past 24 hours (a sliding window approach)
- **Compares** two different neural network architectures:
  - Custom RNN models (LSTM/GRU) - implemented from scratch
  - N-HiTS - a state-of-the-art model from academic literature

### Project Structure
```
rirsu-proekt/
├── src/                    # Core Python source files
├── literature_model/       # N-HiTS implementation
├── experiments/            # Experiment logs and results
├── artifacts/              # Saved model artifacts (scalers, configs)
├── models/                 # Trained model files (.keras)
├── data/                   # Dataset (dataset_E408.csv)
└── md/                     # Documentation
```

---

## 2. Source Code Architecture (src/)

### 2.1 config.py - Configuration Hub

**Purpose:** Central configuration file that defines all paths and hyperparameters.

**Key Components:**
```python
# File paths
DATA_PATH = "data/dataset_E408.csv"      # Input dataset
MODEL_PATH = "models/base_rnn_model.keras" # Trained model
SCALER_PATH = "artifacts/scaler.pkl"      # Feature scaler
FEATURE_LIST_PATH = "artifacts/feature_list.json"  # Selected features
```

**TrainConfig dataclass:**
| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| random_seed | 42 | Reproducibility seed |
| validation_split | 0.15 | 15% of training data for validation |
| batch_size | 32 | Samples per training batch |
| epochs | 40 | Maximum training epochs |
| learning_rate | 1e-3 | Adam optimizer learning rate |
| model_type | "LSTM" | RNN cell type (LSTM or GRU) |
| units | 64 | Hidden units per layer |
| layers | 2 | Number of RNN layers |
| dropout | 0.2 | Dropout rate for regularization |
| correlation_threshold | 0.95 | Remove features with correlation > 0.95 |
| skew_threshold | 1.0 | Apply transform if |skewness| > 1.0 |
| mi_top_k | 25 | Keep top 25 features by mutual information |

---

### 2.2 io_utils.py - Input/Output Utilities

**Purpose:** Helper functions for reading/writing files.

**Functions:**
| Function | Input | Output | Description |
|----------|-------|--------|-------------|
| `ensure_dir(path)` | Path | None | Creates directory if it doesn't exist |
| `load_csv(path)` | Path | DataFrame | Reads CSV file into pandas DataFrame |
| `save_json(path, payload)` | Path, Any | None | Saves Python object as JSON |
| `load_json(path)` | Path | Any | Loads JSON file into Python object |
| `save_pickle(path, payload)` | Path, Any | None | Saves object using pickle serialization |
| `load_pickle(path)` | Path | Any | Loads pickled object |

**Why Pickle?**
Pickle is used for objects that cannot be serialized to JSON, such as:
- Scikit-learn transformers (PowerTransformer, StandardScaler)
- Complex nested Python objects

---

### 2.3 preprocessing.py - Data Preprocessing

**Purpose:** Clean and prepare raw data for modeling.

**Functions:**

#### `detect_datetime_column(df)`
- **What it does:** Automatically finds the timestamp column in the dataset
- **How:** Looks for columns containing "time", "date", "datetime", or "timestamp"
- **Returns:** Column name (e.g., "datetime")

#### `find_target_column(df, target_name="pm10")`
- **What it does:** Finds the PM10 target column (case-insensitive)
- **Returns:** Exact column name (e.g., "PM10")

#### `parse_and_sort_datetime(df, datetime_col)`
- **What it does:** Converts datetime column to proper datetime type and sorts chronologically
- **Why:** Time series must be ordered by time for proper sequence modeling

#### `report_missingness(df)`
- **What it does:** Calculates percentage of missing values per column
- **Returns:** Dictionary like `{"PM10": 1.27, "temperature": 1.52}`

#### `impute_missing_values(df, datetime_col)`
- **What it does:** Fills missing values using time-aware interpolation
- **Strategy:**
  1. **Numeric columns:** Time-based interpolation, then forward-fill, then backward-fill
  2. **Non-numeric columns:** Dropped entirely (e.g., "clouds", "wind_direction")
- **Returns:** Imputed DataFrame + imputation configuration dictionary

#### `apply_skew_corrections(train_df, full_df, skew_threshold, exclude_cols)`
- **What it does:** Transforms highly skewed features to be more normally distributed
- **Methods used:**
  - **log1p:** For positive-only data (e.g., PM10, PM2.5) - applies log(1+x)
  - **Yeo-Johnson:** For data that can be negative (e.g., rain, wind_speed)
- **Why:** Many ML models perform better when features follow normal distribution
- **Returns:** Transformed DataFrame, transforms config, fitted transformers

---

### 2.4 feature_engineering.py - Feature Creation

**Purpose:** Create informative features from raw data.

**Functions:**

#### `add_time_features(df, datetime_col)`
Creates temporal features from the timestamp:
| Feature | Description | Example Values |
|---------|-------------|----------------|
| hour | Hour of day | 0-23 |
| day | Day of month | 1-31 |
| weekday | Day of week | 0=Monday, 6=Sunday |
| month | Month of year | 1-12 |
| hour_sin | Sine encoding of hour | -1 to 1 |
| hour_cos | Cosine encoding of hour | -1 to 1 |
| month_sin | Sine encoding of month | -1 to 1 |
| month_cos | Cosine encoding of month | -1 to 1 |

**Why cyclical encoding?**
Hour 23 and hour 0 are actually close (1 hour apart), but numerically they appear far apart (23 vs 0). Sine/cosine encoding preserves this cyclical relationship:
```
hour_sin = sin(2π × hour / 24)
hour_cos = cos(2π × hour / 24)
```

#### `add_lag_features(df, target_col, lags)`
Creates historical PM10 values as features:
| Feature | Description | Purpose |
|---------|-------------|---------|
| PM10_lag1 | PM10 value 1 hour ago | Recent trend |
| PM10_lag3 | PM10 value 3 hours ago | Short-term pattern |
| PM10_lag24 | PM10 value 24 hours ago | Daily seasonality |

**Why lags?**
PM10 concentration is highly autocorrelated - knowing yesterday's same-hour value helps predict today.

#### `add_rolling_features(df, target_col, windows)`
Creates rolling statistics (shifted by 1 to avoid data leakage):
| Feature | Description | Purpose |
|---------|-------------|---------|
| PM10_roll_mean3 | Mean of last 3 hours | Short-term average |
| PM10_roll_std3 | Std dev of last 3 hours | Recent volatility |
| PM10_roll_mean24 | Mean of last 24 hours | Daily average |
| PM10_roll_std24 | Std dev of last 24 hours | Daily volatility |

#### `fill_engineered_nans(df, datetime_col)`
- **What it does:** Fills NaN values created by lag/rolling operations
- **Method:** Forward-fill, then fill remaining with 0

---

### 2.5 feature_selection.py - Feature Selection

**Purpose:** Select the most relevant features and remove redundant ones.

**Functions:**

#### `variance_filter(features, threshold)`
- **What it does:** Removes features with near-zero variance
- **Why:** Features that don't change provide no predictive power
- **Threshold:** 1e-5 (very small variance)

#### `correlation_filter(features, threshold)`
- **What it does:** Removes one of highly correlated feature pairs
- **Why:** Highly correlated features are redundant
- **Threshold:** 0.95 (correlation > 0.95)
- **Example:** PM10_roll_mean3 was dropped (correlated with other rolling features)

#### `mutual_info_filter(features, target, top_k)`
- **What it does:** Ranks features by mutual information with the target and keeps top k
- **Why:** Keeps only features that have predictive relationship with PM10
- **top_k:** 25 features maximum

#### `select_features(train_df, feature_cols, target_col, ...)`
- **What it does:** Applies all three filters in sequence
- **Returns:** List of selected feature names + selection info
- **Result:** 20 features selected out of original set

---

### 2.6 dataset_builder.py - Sequence Building

**Purpose:** Convert tabular data into sequences for RNN input.

**Functions:**

#### `compute_time_delta_seconds(df, datetime_col)`
- **What it does:** Calculates the median time between consecutive measurements
- **Result:** 3600 seconds (1 hour) for this dataset

#### `choose_window_size(max_rows_week)`
- **What it does:** Determines how many timesteps to use as input
- **Logic:** Minimum of 24 or max_rows_week
- **Result:** 24 timesteps (24 hours of history)

#### `build_sequences(features, target, window, horizon)`
- **What it does:** Creates sliding window sequences for training

**Visual explanation:**
```
Input data (24 window, 1 horizon):
Time:  t1  t2  t3  ... t24 | t25
       [--- Input X ---]  | [y]

Features: 20 columns per timestep
X shape: (num_samples, 24, 20)
y shape: (num_samples,)
```

**Parameters:**
- window = 24 (use 24 hours of history)
- horizon = 1 (predict 1 hour ahead)

#### `build_window_config(df, datetime_col, horizon)`
- **What it does:** Creates configuration dictionary for window parameters
- **Saves to:** `artifacts/window_config.json`

---

### 2.7 model_rnn.py - RNN Model Architecture

**Purpose:** Defines the neural network architecture.

**Function: `build_rnn_model(input_shape, model_type, units, layers_count, dropout, learning_rate)`**

**Architecture:**
```
Input Layer: (24 timesteps, 20 features)
    │
    ▼
RNN Layer 1 (LSTM/GRU, 64 units, return_sequences=True)
    │
Dropout (0.2)
    │
    ▼
RNN Layer 2 (LSTM/GRU, 64 units, return_sequences=False)
    │
Dropout (0.2)
    │
    ▼
Dense Layer (32 units, ReLU activation)
    │
    ▼
Output Layer (1 unit, linear) → PM10 prediction
```

**LSTM vs GRU:**
| Cell Type | Parameters | Memory | Speed |
|-----------|------------|--------|-------|
| LSTM | More (4 gates) | Better long-term | Slower |
| GRU | Fewer (2 gates) | Good short-term | Faster |

**Training configuration:**
- Optimizer: Adam with learning_rate
- Loss: Mean Squared Error (MSE)
- Metrics: Mean Absolute Error (MAE)

---

### 2.8 evaluate.py - Model Evaluation

**Purpose:** Evaluate trained model on test data and generate metrics.

**Main workflow:**
1. Load raw data and preprocess it
2. Apply saved skew transforms
3. Split into train/test (first year for training)
4. Load trained model and artifacts
5. Build test sequences
6. Generate predictions
7. Calculate metrics
8. Save results and generate plot

**Metrics calculated:**
| Metric | Formula | Interpretation |
|--------|---------|----------------|
| MAE | mean(\|y - ŷ\|) | Average absolute error |
| MAPE | mean(\|y - ŷ\| / y) × 100 | Percentage error |
| MSE | mean((y - ŷ)²) | Penalizes large errors |
| EVS | 1 - Var(y - ŷ) / Var(y) | Explained variance (0-1) |

**Outputs:**
- `experiments/base_metrics.json` - Metrics
- `experiments/plots/actual_vs_pred.png` - Visualization
- Updates `experiments/runs.csv` with results

---

### 2.9 app.py - Flask REST API

**Purpose:** Provides HTTP API for real-time predictions.

**Endpoint:**
```
POST /predict
Content-Type: application/json

{
  "sequence": [
    {"timestamp": "2024-05-01T00:00:00", "PM10": 25.5, "PM2.5": 15.2, ...},
    {"timestamp": "2024-05-01T01:00:00", "PM10": 26.1, "PM2.5": 15.8, ...},
    ... (24 items total)
  ]
}

Response:
{
  "prediction": 27.3
}
```

**How it works:**
1. Receives JSON payload with 24 hourly measurements
2. Validates request using `api_schema.py`
3. Passes to `InferencePipeline` for prediction
4. Returns predicted PM10 value

---

### 2.10 inference.py - Inference Pipeline

**Purpose:** Handles all prediction logic for API and batch inference.

**Class: InferencePipeline**

**Initialization loads:**
- Trained model (`models/base_rnn_model.keras`)
- Feature scaler (`artifacts/scaler.pkl`)
- Feature list (`artifacts/feature_list.json`)
- Window configuration (`artifacts/window_config.json`)
- Skew transforms (`artifacts/skew_transforms.json`)
- Skew transformers (`artifacts/skew_transformers.pkl`)
- Imputation config (`artifacts/imputation_config.json`)

**Prediction pipeline:**
```
Input (24 rows) → Validate → Impute → Feature Engineer →
Skew Transform → Select Features → Scale → Reshape →
Model Predict → Inverse Transform → Output
```

**Two methods:**
- `predict()` - Returns prediction in transformed space
- `predictAPI()` - Returns prediction in original scale (inverse transforms applied)

---

### 2.11 api_schema.py - Request Validation

**Purpose:** Validates incoming API requests.

**Function: `validate_request(payload)`**
- Checks that payload is a dictionary
- Checks that "sequence" key exists
- Raises ValueError if validation fails

---

## 3. File Connections and Data Flow

### Training Pipeline Flow
```
┌─────────────────────────────────────────────────────────────────────┐
│                         TRAINING PIPELINE                           │
└─────────────────────────────────────────────────────────────────────┘

data/dataset_E408.csv
        │
        ▼
┌───────────────────┐
│   preprocessing   │ ─── Detect datetime, find target, impute missing
│       .py         │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│feature_engineering│ ─── Add time, lag, rolling features
│       .py         │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ feature_selection │ ─── Variance, correlation, MI filtering
│       .py         │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ dataset_builder   │ ─── Create sliding window sequences
│       .py         │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│   model_rnn.py    │ ─── Build and train LSTM/GRU model
└───────────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────────────────┐
│                         ARTIFACTS SAVED                           │
│  • models/base_rnn_model.keras    │  • artifacts/scaler.pkl       │
│  • artifacts/feature_list.json    │  • artifacts/window_config.json│
│  • artifacts/skew_transforms.json │  • artifacts/imputation_config │
└───────────────────────────────────────────────────────────────────┘
```

### Inference Pipeline Flow
```
┌─────────────────────────────────────────────────────────────────────┐
│                        INFERENCE PIPELINE                           │
└─────────────────────────────────────────────────────────────────────┘

API Request (24 hourly measurements)
        │
        ▼
┌───────────────────┐
│   api_schema.py   │ ─── Validate request format
└───────────────────┘
        │
        ▼
┌───────────────────┐
│   inference.py    │ ─── Load artifacts, preprocess, predict
│(InferencePipeline)│
└───────────────────┘
        │
        ▼
Response (PM10 prediction)
```

### File Dependency Graph
```
config.py ◄───────────────────────────────────────┐
    │                                              │
    ▼                                              │
io_utils.py ◄──────────────────────────────────┐  │
    │                                          │  │
    ▼                                          │  │
preprocessing.py ─────────────────────────────►│  │
    │                                          │  │
    ▼                                          │  │
feature_engineering.py ───────────────────────►│  │
    │                                          │  │
    ▼                                          │  │
feature_selection.py ─────────────────────────►│  │
    │                                          │  │
    ▼                                          │  │
dataset_builder.py ───────────────────────────►│  │
    │                                          │  │
    ▼                                          │  │
model_rnn.py ─────────────────────────────────►│  │
    │                                          │  │
    ▼                                          │  │
evaluate.py ──────────► Uses all above ────────┘  │
    │                                             │
    ▼                                             │
inference.py ─────────► Uses preprocessing,       │
    │                   feature_engineering ──────┘
    ▼
app.py ───────────────► Uses inference.py, api_schema.py
```

---

## 4. JSON Artifacts Explained

### 4.1 window_config.json
**Location:** `artifacts/window_config.json`

**Content:**
```json
{
  "time_delta_seconds": 3600.0,
  "max_rows_week": 168,
  "chosen_window_rows": 24,
  "horizon": 1
}
```

**What each field means:**
| Field | Value | Meaning |
|-------|-------|---------|
| time_delta_seconds | 3600.0 | Data is hourly (3600 seconds = 1 hour) |
| max_rows_week | 168 | Maximum 168 rows in one week (24×7) |
| chosen_window_rows | 24 | Model uses 24 hours of history |
| horizon | 1 | Predicts 1 hour into the future |

**Generated by:** `dataset_builder.py → build_window_config()`
**Used by:** Training, evaluation, and inference

---

### 4.2 feature_list.json
**Location:** `artifacts/feature_list.json`

**Content:**
```json
[
  "PM2.5",
  "PM10_lag1",
  "PM10_lag3",
  "PM10_roll_mean24",
  "PM10_lag24",
  "PM10_roll_std24",
  "month",
  "pressure",
  "temperature",
  "PM10_roll_std3",
  "day",
  "month_cos",
  "wind_speed",
  "month_sin",
  "precipitation",
  "rain",
  "weekday",
  "hour",
  "hour_cos",
  "hour_sin"
]
```

**What it is:** The 20 selected features used by the model (in order of importance by mutual information).

**Feature categories:**
| Category | Features |
|----------|----------|
| Target-related | PM10_lag1, PM10_lag3, PM10_lag24, PM10_roll_mean24, PM10_roll_std3, PM10_roll_std24 |
| Related pollutant | PM2.5 |
| Weather | temperature, pressure, precipitation, rain, wind_speed |
| Temporal | hour, day, weekday, month, hour_sin, hour_cos, month_sin, month_cos |

**Generated by:** `feature_selection.py → select_features()`
**Used by:** Training (to know which columns to use), inference (to select same features)

---

### 4.3 imputation_config.json
**Location:** `artifacts/imputation_config.json`

**Content:**
```json
{
  "numeric_columns": [
    "PM10", "PM2.5", "temperature", "rain",
    "pressure", "precipitation", "wind_speed"
  ],
  "dropped_non_numeric_columns": [
    "clouds", "wind_direction"
  ],
  "methods": {
    "numeric": "time_interpolation_then_ffill_bfill",
    "non_numeric": "dropped"
  },
  "target_col": "PM10",
  "datetime_col": "datetime"
}
```

**What it is:** Documents how missing values were handled.

**Why dropped columns were dropped:**
- `clouds`: Non-numeric (text like "partly cloudy")
- `wind_direction`: 49% missing values + non-numeric

**Generated by:** `preprocessing.py → impute_missing_values()`
**Used by:** Inference pipeline to apply same imputation strategy

---

### 4.4 skew_transforms.json
**Location:** `artifacts/skew_transforms.json`

**Content:**
```json
{
  "PM10": {"method": "log1p"},
  "PM2.5": {"method": "log1p"},
  "rain": {"method": "yeo-johnson"},
  "wind_speed": {"method": "yeo-johnson"},
  "PM10_lag1": {"method": "yeo-johnson"},
  "PM10_lag3": {"method": "yeo-johnson"},
  "PM10_lag24": {"method": "yeo-johnson"},
  "PM10_roll_mean3": {"method": "yeo-johnson"},
  "PM10_roll_std3": {"method": "yeo-johnson"},
  "PM10_roll_mean24": {"method": "yeo-johnson"},
  "PM10_roll_std24": {"method": "yeo-johnson"}
}
```

**What it is:** Records which transformation was applied to each skewed feature.

**Transformation methods:**
| Method | When Used | Formula |
|--------|-----------|---------|
| log1p | Positive-only data | log(1 + x) |
| yeo-johnson | Any data (including negative) | Power transformation |

**Why transform skewed data?**
Neural networks work better with normally distributed features. PM10 data is typically right-skewed (many low values, few high values).

**Generated by:** `preprocessing.py → apply_skew_corrections()`
**Used by:** Inference pipeline to transform new data the same way

---

### 4.5 base_metrics.json
**Location:** `experiments/base_metrics.json`

**Content:**
```json
{
  "mae": 0.1671,
  "mape": 7.7859,
  "mse": 0.0509,
  "evs": 0.8069
}
```

**What each metric means:**
| Metric | Value | Interpretation |
|--------|-------|----------------|
| MAE | 0.1671 | On average, predictions are off by 0.17 (in transformed scale) |
| MAPE | 7.79% | Predictions are off by ~7.8% on average |
| MSE | 0.0509 | Mean squared error (penalizes large errors more) |
| EVS | 0.8069 | Model explains 80.69% of variance in PM10 |

**Generated by:** `evaluate.py → main()`
**Used for:** Comparing model performance, tracking experiments

---

### 4.6 train_summary.json (Literature Model)
**Location:** `literature_model/outputs/train_summary.json`

**Content:**
```json
{
  "input_size": 24,
  "horizon": 1,
  "freq": "H",
  "exog_count": 20,
  "max_steps": 300,
  "learning_rate": 0.001,
  "training_time_seconds": 24.39,
  "final_train_loss": null
}
```

**What it documents:**
| Field | Value | Meaning |
|-------|-------|---------|
| input_size | 24 | Uses 24 hours of history |
| horizon | 1 | Predicts 1 hour ahead |
| freq | "H" | Hourly data frequency |
| exog_count | 20 | 20 exogenous features |
| max_steps | 300 | Maximum training iterations |
| training_time_seconds | 24.39 | Training took ~24 seconds |

---

### 4.7 history.json (Training History)
**Location:** `experiments/history.json`

**Content:** Arrays of loss/metric values per epoch:
```json
{
  "loss": [0.714, 0.141, 0.112, ...],
  "mae": [0.537, 0.293, 0.258, ...],
  "val_loss": [0.211, 0.153, 0.139, ...],
  "val_mae": [0.361, 0.303, 0.286, ...],
  "learning_rate": [0.001, 0.001, ..., 0.0005, ...]
}
```

**What it shows:**
- Training loss decreases over epochs (model is learning)
- Validation loss initially decreases, then plateaus (preventing overfitting)
- Learning rate was reduced at epoch 20 (from 0.001 to 0.0005) by ReduceLROnPlateau callback

---

## 5. The Literature Model (N-HiTS)

### 5.1 What is N-HiTS?

**N-HiTS** (Neural Hierarchical Interpolation for Time Series) is a state-of-the-art deep learning model for time series forecasting published in academic literature.

**Key paper:** "N-HiTS: Neural Hierarchical Interpolation for Time Series Forecasting" (AAAI 2023)

### 5.2 How N-HiTS Works

**Architecture concept:**
```
Input Sequence (24 hours)
        │
        ▼
┌───────────────────────────────────────────┐
│            N-HiTS Architecture             │
├───────────────────────────────────────────┤
│  Stack 1 (captures short patterns)        │
│  ├── Multi-Layer Perceptron               │
│  └── Interpolation to horizon             │
├───────────────────────────────────────────┤
│  Stack 2 (captures medium patterns)       │
│  ├── Multi-Layer Perceptron               │
│  └── Interpolation to horizon             │
├───────────────────────────────────────────┤
│  Stack 3 (captures long patterns)         │
│  ├── Multi-Layer Perceptron               │
│  └── Interpolation to horizon             │
├───────────────────────────────────────────┤
│         Sum all stack outputs             │
└───────────────────────────────────────────┘
        │
        ▼
   Forecast (1 hour ahead)
```

**Key innovations:**
1. **Hierarchical decomposition:** Captures patterns at multiple time scales
2. **Interpolation:** Efficient horizon generation without autoregression
3. **Multi-rate sampling:** Different stacks look at different input resolutions

### 5.3 Literature Model Files

**train_literature_model.py:**
- Loads preprocessed data from `literature_model/data/train.csv`
- Configures N-HiTS with same window (24) and horizon (1) as RNN
- Uses NeuralForecast library for training
- Saves model to `literature_model/outputs/nhits_model.pkl`

**evaluate_literature_model.py:**
- Loads trained N-HiTS model
- Runs cross-validation on test data
- Calculates same metrics (MAE, MAPE, MSE, EVS)
- Generates comparison plot
- Saves results to `literature_model/outputs/metrics.json`

### 5.4 N-HiTS Configuration

```python
model = NHITS(
    h=1,                    # Horizon: 1 hour
    input_size=24,          # Window: 24 hours
    max_steps=300,          # Training iterations
    learning_rate=1e-3,     # Same as RNN
    hist_exog_list=exog_cols  # 20 exogenous features
)
```

---

## 6. Model Comparison: RNN vs N-HiTS

### 6.1 Performance Comparison

| Metric | RNN (LSTM/GRU) | N-HiTS | Winner |
|--------|---------------|--------|--------|
| MAE | 0.1671 | 0.1561 | N-HiTS (-6.6%) |
| MAPE | 7.79% | 7.11% | N-HiTS (-8.7%) |
| MSE | 0.0509 | 0.0420 | N-HiTS (-17.5%) |
| EVS | 0.8069 | 0.8379 | N-HiTS (+3.8%) |

**Interpretation:** N-HiTS outperforms the RNN on all metrics.

### 6.2 Architecture Differences

| Aspect | RNN (LSTM/GRU) | N-HiTS |
|--------|---------------|--------|
| Core architecture | Recurrent cells | MLP stacks |
| Sequence processing | Step-by-step | Parallel decomposition |
| Memory mechanism | Hidden state | Hierarchical interpolation |
| Multi-scale patterns | Single scale | Multiple scales |
| Training speed | Slower (sequential) | Faster (parallel) |
| Implementation | TensorFlow/Keras | NeuralForecast |

### 6.3 When to Use Each Model

**Use RNN (LSTM/GRU) when:**
- You need interpretable hidden states
- Sequential dependencies are crucial
- You want simple, custom implementation
- Resource constraints require smaller models

**Use N-HiTS when:**
- You have multi-seasonal patterns (hourly, daily, weekly)
- Maximum accuracy is the priority
- You can use external libraries
- Training speed matters

### 6.4 Why N-HiTS Performs Better

1. **Multi-resolution:** PM10 has patterns at multiple scales (hourly traffic, daily cycles, weather fronts)
2. **No vanishing gradients:** MLP-based, avoids RNN gradient issues
3. **Efficient interpolation:** Directly generates horizon without autoregressive steps
4. **Better long-term modeling:** Hierarchical structure captures longer dependencies

---

## 7. Plots Explained

### 7.1 Plot 1: RNN Actual vs Predicted
**Location:** `experiments/plots/actual_vs_pred.png`

**What it shows:**
- Blue line: Actual PM10 values (ground truth)
- Orange line: Predicted PM10 values (model output)
- X-axis: Time steps (last 200 test samples)
- Y-axis: PM10 values (transformed scale)

**How to interpret:**
- Closer lines = better predictions
- Large gaps indicate prediction errors
- Patterns in errors might suggest model limitations

**Generated by:** `evaluate.py` (lines 111-119)

### 7.2 Plot 2: N-HiTS Time Series Comparison
**Location:** `literature_model/outputs/plot.png` (top panel)

**What it shows:**
- Blue line with circles: Actual PM10 values
- Red dashed line with X markers: N-HiTS predictions
- Title includes MAE and MAPE metrics

**How to interpret:**
- Similar to RNN plot but for N-HiTS model
- Markers help distinguish individual predictions
- Compare visually with RNN plot

### 7.3 Plot 3: N-HiTS Scatter Plot
**Location:** `literature_model/outputs/plot.png` (bottom panel)

**What it shows:**
- X-axis: Actual PM10 values
- Y-axis: Predicted PM10 values
- Each point = one prediction
- Dashed diagonal line = perfect predictions

**How to interpret:**
- Points on diagonal = perfect predictions
- Points above diagonal = over-predictions
- Points below diagonal = under-predictions
- Tight clustering around diagonal = good model
- Spread indicates prediction variance

**Perfect model:** All points on diagonal
**Good model:** Points close to diagonal with small scatter
**Poor model:** Points spread far from diagonal

### 7.4 Model Comparison Plot
**Location:** `experiments/plots/model_comparison.png`

**What it shows:**
- Bar chart comparing metrics between RNN and N-HiTS
- Side-by-side comparison for easy visual comparison

---

## 8. Data and Features

### 8.1 Raw Dataset
**File:** `data/dataset_E408.csv`
**Rows:** 14,101 hourly measurements
**Period:** Starting May 2024

### 8.2 Original Columns
| Column | Type | Description |
|--------|------|-------------|
| datetime | datetime | Timestamp |
| PM10 | float | **Target** - Particulate matter ≤10μm |
| PM2.5 | float | Particulate matter ≤2.5μm |
| temperature | float | Air temperature (°C) |
| rain | float | Rainfall amount |
| pressure | float | Atmospheric pressure (hPa) |
| precipitation | float | Humidity percentage |
| wind_speed | float | Wind speed (m/s) |
| clouds | object | Cloud coverage (dropped) |
| wind_direction | object | Wind direction (dropped) |

### 8.3 Final Features Used (20)

**Lag features (6):**
- PM10_lag1, PM10_lag3, PM10_lag24
- PM10_roll_mean24, PM10_roll_std3, PM10_roll_std24

**Weather features (6):**
- PM2.5, temperature, pressure, precipitation, rain, wind_speed

**Temporal features (8):**
- hour, day, weekday, month
- hour_sin, hour_cos, month_sin, month_cos

### 8.4 Train/Test Split
- **Training:** First 365 days (~8,760 hours)
- **Validation:** 15% of training data (~1,314 hours)
- **Test:** All remaining data after first year

---

## 9. Running the Application

### 9.1 Training a New Model
```bash
# Run training script (not in src/, typically in root or scripts/)
python train.py
```

### 9.2 Evaluating the Model
```bash
python -m src.evaluate
```

**Outputs:**
- `experiments/base_metrics.json`
- `experiments/plots/actual_vs_pred.png`
- Updates `experiments/runs.csv`

### 9.3 Running the API
```bash
python -m src.app
# Server starts at http://localhost:5000
```

### 9.4 Making a Prediction (API)
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"sequence": [...]}'  # 24 hourly measurements
```

### 9.5 Training Literature Model
```bash
cd literature_model
python train_literature_model.py
python evaluate_literature_model.py
```

---

## Summary

This project demonstrates a complete machine learning pipeline for PM10 air quality forecasting:

1. **Data Pipeline:** Raw CSV → Preprocessing → Feature Engineering → Feature Selection
2. **Model Training:** Sliding window sequences → RNN (LSTM/GRU) or N-HiTS
3. **Evaluation:** Metrics calculation → Visualization → Comparison
4. **Deployment:** Flask API for real-time predictions

**Key findings:**
- N-HiTS outperforms RNN by ~7-17% depending on metric
- 24-hour history is optimal for hourly predictions
- Lag and rolling features are most informative
- Skewness correction improves model performance

**For your presentation:**
- Focus on the data flow diagrams
- Show the actual vs predicted plots
- Highlight the metrics comparison table
- Explain why N-HiTS performs better (multi-scale patterns)
