# PM10 Time Series Forecasting API (Flask + LSTM)

## Overview
This project trains a recurrent neural network (LSTM) to forecast PM10 1-step ahead using a causal, windowed time-series pipeline. It exposes a Flask API with a `/predict` endpoint and includes Docker packaging.

## Quickstart (required flow)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

## Run API locally

```bash
python -m src.app
```
## Run the app flow
python3 src/app.py
python3 run_application.py
```

Then open and review `PM10_Presentation_Notebook.ipynb` for the end-to-end overview (data prep, modeling, metrics, API, Docker, and bonus model).

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Training

```bash
python -m src.train_base_model
```

Artifacts written to `artifacts/` and model saved to `models/base_rnn_model.keras`.

## Evaluation

```bash
python -m src.evaluate
```

Metrics are saved to `experiments/base_metrics.json` and the plot to `experiments/plots/actual_vs_pred.png`.

## Run API locally

```bash
python -m src.app
```

Default port is `5000`.

## Run API with Docker

```bash
docker build -t pm10-forecast .
docker run -p 5000:5000 pm10-forecast
```

## Example requests (3)

Note: `sequence` length must equal the trained window size W (default W=24 for hourly data).

### Example 1

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d @- <<'JSON'
{
  "sequence": [
    {"timestamp": "2024-05-02 00:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 14.0, "rain": 1.5, "pressure": 1007.0, "precipitation": 76.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-02 01:00:00", "PM10": 5.0, "PM2.5": 2.0, "temperature": 13.5, "rain": 0.5, "pressure": 1007.0, "precipitation": 81.0, "wind_speed": 1.0},
    {"timestamp": "2024-05-02 02:00:00", "PM10": 6.0, "PM2.5": 2.0, "temperature": 12.0, "rain": 0.8, "pressure": 1007.0, "precipitation": 88.0, "wind_speed": 2.0},
    {"timestamp": "2024-05-02 03:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 11.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 76.0, "wind_speed": 1.0},
    {"timestamp": "2024-05-02 04:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 10.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 85.0, "wind_speed": 1.0},
    {"timestamp": "2024-05-02 05:00:00", "PM10": 5.0, "PM2.5": 2.0, "temperature": 9.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 93.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-02 06:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 10.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 88.0, "wind_speed": 3.0},
    {"timestamp": "2024-05-02 07:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 10.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 88.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-02 08:00:00", "PM10": 6.0, "PM2.5": 4.0, "temperature": 11.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 89.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-02 09:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 13.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 79.0, "wind_speed": 9.0},
    {"timestamp": "2024-05-02 10:00:00", "PM10": 7.0, "PM2.5": 4.0, "temperature": 14.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 70.0, "wind_speed": 7.0},
    {"timestamp": "2024-05-02 11:00:00", "PM10": 8.0, "PM2.5": 5.0, "temperature": 15.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 65.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-02 12:00:00", "PM10": 9.0, "PM2.5": 6.0, "temperature": 16.0, "rain": 0.0, "pressure": 1005.0, "precipitation": 60.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-02 13:00:00", "PM10": 10.0, "PM2.5": 6.0, "temperature": 17.0, "rain": 0.0, "pressure": 1005.0, "precipitation": 58.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-02 14:00:00", "PM10": 9.0, "PM2.5": 5.0, "temperature": 18.0, "rain": 0.0, "pressure": 1004.0, "precipitation": 55.0, "wind_speed": 3.0},
    {"timestamp": "2024-05-02 15:00:00", "PM10": 8.0, "PM2.5": 5.0, "temperature": 18.5, "rain": 0.0, "pressure": 1004.0, "precipitation": 53.0, "wind_speed": 3.0},
    {"timestamp": "2024-05-02 16:00:00", "PM10": 7.0, "PM2.5": 4.0, "temperature": 18.0, "rain": 0.0, "pressure": 1004.0, "precipitation": 52.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-02 17:00:00", "PM10": 6.0, "PM2.5": 4.0, "temperature": 17.0, "rain": 0.0, "pressure": 1005.0, "precipitation": 55.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-02 18:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 16.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 60.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-02 19:00:00", "PM10": 5.0, "PM2.5": 3.0, "temperature": 15.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 65.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-02 20:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 14.0, "rain": 1.5, "pressure": 1007.0, "precipitation": 76.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-02 21:00:00", "PM10": 4.0, "PM2.5": 2.0, "temperature": 12.0, "rain": 0.5, "pressure": 1007.0, "precipitation": 81.0, "wind_speed": 1.0},
    {"timestamp": "2024-05-02 22:00:00", "PM10": 6.0, "PM2.5": 2.0, "temperature": 12.0, "rain": 0.8, "pressure": 1007.0, "precipitation": 88.0, "wind_speed": 2.0},
    {"timestamp": "2024-05-02 23:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 11.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 76.0, "wind_speed": 1.0}
  ]
}
JSON
```

### Example 2

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d @- <<'JSON'
{
  "sequence": [
    {"timestamp": "2024-05-03 00:00:00", "PM10": 8.0, "PM2.5": 4.0, "temperature": 12.0, "rain": 0.0, "pressure": 1008.0, "precipitation": 70.0, "wind_speed": 3.0},
    {"timestamp": "2024-05-03 01:00:00", "PM10": 7.0, "PM2.5": 4.0, "temperature": 11.0, "rain": 0.0, "pressure": 1008.0, "precipitation": 72.0, "wind_speed": 3.0},
    {"timestamp": "2024-05-03 02:00:00", "PM10": 7.0, "PM2.5": 3.5, "temperature": 10.0, "rain": 0.0, "pressure": 1008.0, "precipitation": 74.0, "wind_speed": 2.0},
    {"timestamp": "2024-05-03 03:00:00", "PM10": 6.5, "PM2.5": 3.0, "temperature": 10.0, "rain": 0.0, "pressure": 1008.0, "precipitation": 75.0, "wind_speed": 2.0},
    {"timestamp": "2024-05-03 04:00:00", "PM10": 6.0, "PM2.5": 3.0, "temperature": 9.5, "rain": 0.0, "pressure": 1008.0, "precipitation": 77.0, "wind_speed": 2.0},
    {"timestamp": "2024-05-03 05:00:00", "PM10": 6.0, "PM2.5": 2.8, "temperature": 9.0, "rain": 0.0, "pressure": 1008.0, "precipitation": 80.0, "wind_speed": 3.0},
    {"timestamp": "2024-05-03 06:00:00", "PM10": 6.2, "PM2.5": 3.2, "temperature": 9.5, "rain": 0.0, "pressure": 1007.0, "precipitation": 82.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 07:00:00", "PM10": 6.4, "PM2.5": 3.4, "temperature": 10.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 84.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 08:00:00", "PM10": 6.6, "PM2.5": 3.6, "temperature": 11.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 86.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 09:00:00", "PM10": 6.8, "PM2.5": 3.7, "temperature": 12.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 88.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-03 10:00:00", "PM10": 7.2, "PM2.5": 3.8, "temperature": 13.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 86.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-03 11:00:00", "PM10": 7.5, "PM2.5": 4.0, "temperature": 14.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 84.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-03 12:00:00", "PM10": 7.8, "PM2.5": 4.2, "temperature": 15.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 82.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-03 13:00:00", "PM10": 8.0, "PM2.5": 4.4, "temperature": 16.0, "rain": 0.0, "pressure": 1005.0, "precipitation": 80.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-03 14:00:00", "PM10": 7.8, "PM2.5": 4.2, "temperature": 16.5, "rain": 0.0, "pressure": 1005.0, "precipitation": 78.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 15:00:00", "PM10": 7.5, "PM2.5": 4.0, "temperature": 17.0, "rain": 0.0, "pressure": 1005.0, "precipitation": 76.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 16:00:00", "PM10": 7.2, "PM2.5": 3.8, "temperature": 17.0, "rain": 0.0, "pressure": 1005.0, "precipitation": 74.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 17:00:00", "PM10": 7.0, "PM2.5": 3.7, "temperature": 16.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 72.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 18:00:00", "PM10": 6.8, "PM2.5": 3.5, "temperature": 15.0, "rain": 0.0, "pressure": 1006.0, "precipitation": 70.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 19:00:00", "PM10": 6.6, "PM2.5": 3.4, "temperature": 14.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 70.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-03 20:00:00", "PM10": 6.5, "PM2.5": 3.3, "temperature": 13.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 71.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-03 21:00:00", "PM10": 6.3, "PM2.5": 3.1, "temperature": 12.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 72.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-03 22:00:00", "PM10": 6.2, "PM2.5": 3.0, "temperature": 11.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 73.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-03 23:00:00", "PM10": 6.0, "PM2.5": 2.9, "temperature": 10.0, "rain": 0.0, "pressure": 1007.0, "precipitation": 74.0, "wind_speed": 4.0}
  ]
}
JSON
```

### Example 3

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d @- <<'JSON'
{
  "sequence": [
    {"timestamp": "2024-05-04 00:00:00", "PM10": 0.0, "PM2.5": 0.0, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 0.0},
    {"timestamp": "2024-05-04 01:00:00", "PM10": 0.1, "PM2.5": 0.0, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 0.5},
    {"timestamp": "2024-05-04 02:00:00", "PM10": 0.2, "PM2.5": 0.1, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 1.0},
    {"timestamp": "2024-05-04 03:00:00", "PM10": 0.3, "PM2.5": 0.1, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 1.5},
    {"timestamp": "2024-05-04 04:00:00", "PM10": 0.4, "PM2.5": 0.2, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 2.0},
    {"timestamp": "2024-05-04 05:00:00", "PM10": 0.5, "PM2.5": 0.2, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 2.5},
    {"timestamp": "2024-05-04 06:00:00", "PM10": 0.6, "PM2.5": 0.3, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 3.0},
    {"timestamp": "2024-05-04 07:00:00", "PM10": 0.7, "PM2.5": 0.3, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 3.5},
    {"timestamp": "2024-05-04 08:00:00", "PM10": 0.8, "PM2.5": 0.4, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 4.0},
    {"timestamp": "2024-05-04 09:00:00", "PM10": 0.9, "PM2.5": 0.4, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 4.5},
    {"timestamp": "2024-05-04 10:00:00", "PM10": 1.0, "PM2.5": 0.5, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 5.0},
    {"timestamp": "2024-05-04 11:00:00", "PM10": 1.1, "PM2.5": 0.5, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 5.5},
    {"timestamp": "2024-05-04 12:00:00", "PM10": 1.2, "PM2.5": 0.6, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 6.0},
    {"timestamp": "2024-05-04 13:00:00", "PM10": 1.3, "PM2.5": 0.6, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 6.5},
    {"timestamp": "2024-05-04 14:00:00", "PM10": 1.4, "PM2.5": 0.7, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 7.0},
    {"timestamp": "2024-05-04 15:00:00", "PM10": 1.5, "PM2.5": 0.7, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 7.5},
    {"timestamp": "2024-05-04 16:00:00", "PM10": 1.6, "PM2.5": 0.8, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 8.0},
    {"timestamp": "2024-05-04 17:00:00", "PM10": 1.7, "PM2.5": 0.8, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 8.5},
    {"timestamp": "2024-05-04 18:00:00", "PM10": 1.8, "PM2.5": 0.9, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 9.0},
    {"timestamp": "2024-05-04 19:00:00", "PM10": 1.9, "PM2.5": 0.9, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 9.5},
    {"timestamp": "2024-05-04 20:00:00", "PM10": 2.0, "PM2.5": 1.0, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 10.0},
    {"timestamp": "2024-05-04 21:00:00", "PM10": 2.1, "PM2.5": 1.0, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 10.5},
    {"timestamp": "2024-05-04 22:00:00", "PM10": 2.2, "PM2.5": 1.1, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 11.0},
    {"timestamp": "2024-05-04 23:00:00", "PM10": 2.3, "PM2.5": 1.1, "temperature": 5.0, "rain": 0.0, "pressure": 1015.0, "precipitation": 0.0, "wind_speed": 11.5}
  ]
}
JSON
```

## Preprocessing pipeline
- Datetime parsing and sorting; no resampling or aggregation.
- Missing values: time-aware interpolation + ffill/bfill for numeric; non-numeric columns dropped.
- Skewness correction (|skew| > 1.0): log1p if strictly positive, otherwise Yeo-Johnson.
- Feature engineering: hour/day/weekday/month, cyclical sin/cos for hour/month, lag features (1,3,24), rolling mean/std (3,24), all causal.
- Feature selection: variance filter, correlation filter (|corr| > 0.95), mutual information top-k.
- Scaling: StandardScaler fit on train only.

## Window size reasoning
Median time delta is computed from the dataset to estimate rows per week. The chosen window size is `min(24, max_rows_week)` to stay within 1 week and keep sequences tractable.

## Model design
Two-layer LSTM with dropout and dense head. Callbacks: EarlyStopping, ReduceLROnPlateau, ModelCheckpoint.

## Hyperparameter exploration summary
Logged in `experiments/exp_log.md` with three attempts (LSTM/GRU variations).

## Train/test split
Train uses the first year of data from the earliest timestamp. Test is all data after that boundary. Dates are logged in `experiments/exp_log.md`.

## Literature model scaffolding
See `literature_model/` for placeholders and the report template.
