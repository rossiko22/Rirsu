# MASTER PROMPT (Definition-Only, No Notebooks) — PM10 Time Series Forecasting + Flask + Docker

You are a coding agent. Your job is to generate a COMPLETE, WORKING, SUBMISSION-READY project for a university assignment.

## 0) Hard constraints (must follow exactly)

1. Dataset file name: `dataset_E408.csv` (assume it will be placed in `./data/dataset_E408.csv`).
2. Use **Python scripts (.py)** only. DO NOT create `.ipynb` files unless i explicitly say to you.
3. Backend must be **Flask**.
4. The ML solution MUST be **time series forecasting** using **recurrent neural networks** (LSTM/GRU/BiLSTM). No non-RNN-only baseline as final.
5. DO NOT aggregate time into larger units. Preserve original sampling interval.
6. Window size MUST be **<= 1 week** of measurements.
7. Train on the **first year** of measurements (chronologically). Evaluate on test period after that.
8. Metrics to compute on test set: **MAE, MAPE, MSE, EVS**.
9. Expose REST endpoint: `POST /predict` returning JSON exactly: `{"prediction": 3.14}` (float).
10. Must produce a Docker image build that runs the API.
11. Must save models and preprocessing artifacts (scaler, feature list, window config) to disk and load for inference.
12. Must provide at least **3 example requests** (curl or Postman JSON) that work.

## 1) Output format required from you (the coding agent)

You MUST output a project repository with:
- all required `.py` files
- a `README.md`
- a `requirements.txt`
- a `Dockerfile`
- a clear folder structure
- example API requests
- training logs + experiment history files

Do NOT output any code inline only. Create actual files in the repo.

## 2) Repository layout (must match)

project/
├── data/
│   └── dataset_E408.csv
├── models/
│   └── base_rnn_model.keras
├── artifacts/
│   ├── scaler.pkl
│   ├── feature_list.json
│   ├── window_config.json
│   ├── skew_transforms.json
│   └── imputation_config.json
├── experiments/
│   ├── exp_log.md
│   ├── runs.csv
│   └── plots/
├── src/
│   ├── config.py
│   ├── io_utils.py
│   ├── preprocessing.py
│   ├── feature_engineering.py
│   ├── feature_selection.py
│   ├── dataset_builder.py
│   ├── model_rnn.py
│   ├── train_base_model.py
│   ├── evaluate.py
│   ├── inference.py
│   ├── api_schema.py
│   ├── app.py
│   └── postman_examples.md
├── requirements.txt
├── Dockerfile
└── README.md
└── notebook.ipynb
## 3) Dataset handling (no guessing silently)

### 3.1 Identify schema
- Load CSV, print/record column names and dtypes in logs.
- Detect the datetime column robustly:
  - Prefer column names containing: `time`, `date`, `datetime`, `timestamp` (case-insensitive)
  - If multiple candidates exist, choose the one with the highest parse success rate.
- Parse datetime with `pandas.to_datetime(..., errors="coerce")`, drop rows where datetime is NaT.
- Sort ascending by datetime.
- Preserve original frequency (NO resampling, NO aggregation).

### 3.2 Define target and candidate features
- Target must be: `pm10` (case-insensitive matching allowed, but must resolve to one column).
- Candidate features:
  - All numeric sensor columns excluding target and excluding datetime
  - Plus engineered time features (see below)
- Must save final selected feature list to `artifacts/feature_list.json`.

## 4) Data preparation pipeline (must be reproducible & saved)

Implement a pipeline that can run in training and inference identically.

### 4.1 Missing values
Must implement:
- report missingness per column (percentage)
- imputation strategy:
  - for time series numeric columns: interpolation (time-aware) when possible + fallback to ffill/bfill
  - for non-numeric: either drop or encode if required (prefer drop if not needed)
- save imputation details to `artifacts/imputation_config.json`.

### 4.2 Correct skewness
- For each numeric feature (including target ONLY if used as input lag), compute skewness.
- For features with |skew| > threshold (e.g., 1.0), apply:
  - `PowerTransformer(method="yeo-johnson")` OR log1p if strictly positive
- Save which transform was applied to `artifacts/skew_transforms.json`.
- Ensure transform can be re-applied in inference.

### 4.3 Feature engineering (must include at least these)
From datetime:
- hour, day, weekday, month
- cyclical encoding for hour and month: sin/cos

Time-series features (do NOT leak future):
- lag features for pm10 and optionally other key sensors:
  - at least: lag1, lag3, lag24 (if frequency supports)
- rolling stats for pm10 (and optionally others):
  - rolling mean and std for windows such as 3, 24 (shifted so it uses only past)

All feature engineering must be causal (use only past data).

### 4.4 Feature selection (must be justified)
Perform feature selection inside TRAIN period only:
- drop constant/near-constant features (variance threshold)
- correlation filter: remove one of pairs with |corr| > 0.95
- optional: mutual information ranking to keep top-k
Save final list to `feature_list.json`.

### 4.5 Scaling
- Use StandardScaler or MinMaxScaler on selected features.
- Fit scaler on TRAIN only.
- Save to `artifacts/scaler.pkl`.

## 5) Train/test split (must match assignment)
- Define “first year” as: from the earliest timestamp inclusive up to earliest_timestamp + 365 days (or 366 if leap handling needed) exclusive.
- If dataset is shorter than 1 year, fail with a clear error.
- Train set = first-year interval.
- Test set = remaining data after that.
- Optional: validation set inside train set (e.g., last 10–20% of train by time).

Log exact date ranges used in `experiments/exp_log.md`.

## 6) Windowing / supervised framing
- Choose a window length `W` (in number of rows) such that it is <= 1 week of measurements.
- Because sampling interval may be unknown, compute median time delta between consecutive timestamps and calculate the maximum allowed rows for 7 days.
- Ensure W <= max_rows_week.
- Prediction horizon: 1 step ahead (pm10 at t+1) unless stated otherwise.
- Build multivariate sequences:
  - X shape: (samples, W, n_features)
  - y shape: (samples,)

Save window settings to `artifacts/window_config.json`:
- time_delta_seconds
- max_rows_week
- chosen_window_rows (W)
- horizon

## 7) Base RNN model (mandatory)
Implement in TensorFlow/Keras:

- Architecture must be non-trivial but sensible:
  - Example:
    - Input -> LSTM/GRU (return_sequences=True) -> Dropout
    - LSTM/GRU -> Dropout
    - Dense -> Dense(1)
- Use callbacks:
  - EarlyStopping
  - ReduceLROnPlateau
  - ModelCheckpoint
- Set random seeds for reproducibility.
- Log hyperparameters tried:
  - model type (LSTM vs GRU)
  - layers/units
  - dropout
  - learning rate
  - batch size
  - epochs
- Save best model to `models/base_rnn_model.keras`.

## 8) Evaluation (mandatory)
Compute metrics on TEST set:
- MAE
- MAPE (handle zeros safely: add epsilon)
- MSE
- EVS (explained variance score)

Save:
- metrics JSON: `experiments/base_metrics.json`
- one plot: actual vs predicted over a selected time window (store as png in `experiments/plots/`)

## 9) Web service (Flask) — MUST be robust

### 9.1 Endpoint
Implement:
- `POST /predict`

### 9.2 Request JSON (STRICT)
The API must accept EXACTLY:
```json
{
  "sequence": [
    {"timestamp": "YYYY-MM-DD HH:MM:SS", "<feature1>": 0.0, "<feature2>": 0.0, "...": 0.0},
    ...
  ]
}
Rules:

The list length must equal window size W.

The keys must contain ALL required raw fields needed to compute engineered features, OR you must require that engineered features are already provided.
Preferred: require raw sensor values + timestamp and compute engineering inside inference, matching training.

9.3 Response

Return:

{"prediction": 3.14}


must be float

must be JSON serializable

include appropriate HTTP error codes for invalid input

9.4 Loading artifacts

On Flask startup:

load model from models/base_rnn_model.keras

load scaler from artifacts/scaler.pkl

load feature list and window config

load skew/imputation configs
Ensure inference applies the exact same steps as training.

10) Testing the API (mandatory)

Provide at least 3 working example requests:

Put them in src/postman_examples.md as:

Example 1: minimal valid request

Example 2: different values

Example 3: boundary case (still valid)
Also include curl equivalents.

11) Docker (mandatory)

Dockerfile must:

be reproducible

copy all needed folders (models, artifacts, src)

install deps from requirements.txt

expose port (e.g., 5000)

run Flask via gunicorn OR python
Document run steps in README.

12) README.md (mandatory)

README must include:

Setup instructions (venv)

Training command

Evaluation command

Run API locally

Run API via Docker

3 example requests

Explanation of:

preprocessing steps

window size reasoning

model design reasoning

hyperparameter exploration summary

how train/test split was chosen (with dates)

13) Experiment logging (mandatory)

Create:

experiments/exp_log.md including:

dataset schema summary

missing values strategy

skewness corrections

feature engineering list

feature selection results

W calculation and chosen W

at least 3 tried configurations (even if you only train fully 1, you must log attempts)

experiments/runs.csv with columns:

run_id, date_time, model_type, window_W, units, layers, dropout, lr, batch_size, epochs, val_loss, test_mae, test_mape, test_mse, test_evs

14) Additional Part (optional for grade 9–10)

Prepare scaffolding (no need to fully complete unless asked):

folder: literature_model/

a literature_report.md template

scripts placeholders:

literature_model/setup_repo.py

literature_model/convert_data.py

literature_model/train_literature.py

literature_model/evaluate_literature.py
Include instructions in README on how you would integrate a model like Informer/TFT/TCN.

15) Acceptance checklist (must self-verify)

Before finalizing, you MUST ensure:

python -m src.train_base_model trains and saves artifacts/models

python -m src.evaluate produces metrics and plot

python -m src.app starts Flask and loads artifacts

POST /predict works with the example requests

docker build . succeeds

docker run ... serves the API

16) Implementation notes (avoid common failures)

Prevent data leakage: fit transforms only on TRAIN.

Rolling features must be shifted so they don’t use current/future target.

Use consistent column ordering based on saved feature list.

Handle MAPE division by zero via epsilon.

Raise clear errors if dataset columns don’t match assumptions.
17) Start work now

Generate all files according to the structure.
Implement code with clean style, type hints where helpful, and robust error handling.

---

If you want, paste your **CSV header (first line)** and **10 sample rows** and I’ll tailor the prompt to your exact column names (pm10 casing, timestamp column name, sensor columns), which makes it even more “guaranteed working” for agents.

CSV (dataset_E408.csv) Head:
datetime,PM10,PM2.5,temperature,rain,pressure,precipitation,wind_speed,clouds,wind_direction
2024-05-02 20:00:00,6.0,3.0,14.0,1.5,1007.0,76.0,6.0,oblačno,
2024-05-02 21:00:00,4.0,2.0,12.0,0.5,1007.0,81.0,1.0,oblačno,
2024-05-02 22:00:00,6.0,2.0,12.0,0.8,1007.0,88.0,2.0,oblačno,
2024-05-02 23:00:00,6.0,3.0,11.0,0.0,1007.0,76.0,1.0,pretežno oblačno,
2024-05-03 00:00:00,6.0,3.0,10.0,0.0,1007.0,85.0,1.0,pretežno oblačno,
2024-05-03 01:00:00,5.0,2.0,9.0,0.0,1007.0,93.0,5.0,pretežno oblačno,
2024-05-03 02:00:00,,,10.0,0.0,1007.0,88.0,3.0,pretežno oblačno,
2024-05-03 03:00:00,6.0,3.0,10.0,0.0,1007.0,88.0,6.0,pretežno oblačno,
2024-05-03 04:00:00,6.0,4.0,11.0,0.0,1007.0,89.0,4.0,pretežno oblačno,
2024-05-03 05:00:00,6.0,3.0,13.0,0.0,1007.0,79.0,9.0,oblačno,