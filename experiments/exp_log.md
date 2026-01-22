# Experiment Log - PM10 Time Series Forecasting

## 1. Dataset Schema

**File:** `data/dataset_E408.csv`
**Total rows:** 14,101
**Time range:** May 2024 onwards (hourly measurements)

### Columns and Data Types:
| Column | Data Type | Description |
|--------|-----------|-------------|
| datetime | datetime64[ns] | Timestamp of measurement |
| PM10 | float64 | **Target variable** - Particulate matter <=10 micrometers (ug/m3) |
| PM2.5 | float64 | Particulate matter <=2.5 micrometers (ug/m3) |
| temperature | float64 | Air temperature (Celsius) |
| rain | float64 | Rainfall amount |
| pressure | float64 | Atmospheric pressure (hPa) |
| precipitation | float64 | Humidity/precipitation percentage |
| wind_speed | float64 | Wind speed (m/s) |
| clouds | object | Cloud coverage description (dropped) |
| wind_direction | object | Wind direction (dropped due to 49% missing) |

---

## 2. Missingness Report

| Column | Missing % | Action |
|--------|-----------|--------|
| datetime | 0.00% | - |
| PM10 | 1.27% | Interpolated |
| PM2.5 | 1.27% | Interpolated |
| temperature | 1.52% | Interpolated |
| rain | 1.52% | Interpolated |
| pressure | 1.63% | Interpolated |
| precipitation | 1.52% | Interpolated |
| wind_speed | 1.52% | Interpolated |
| clouds | 1.52% | Dropped (non-numeric) |
| wind_direction | 49.16% | Dropped (too much missing) |

---

## 3. Imputation Strategy

- **Numeric columns:** Time-aware interpolation (`method="time"`) followed by forward-fill and backward-fill
- **Non-numeric columns:** Dropped (clouds, wind_direction)
- **Configuration saved to:** `artifacts/imputation_config.json`

---

## 4. Skewness Corrections

**Threshold:** |skew| > 1.0

| Feature | Method Applied |
|---------|----------------|
| PM10 | log1p |
| PM2.5 | log1p |
| rain | Yeo-Johnson |
| wind_speed | Yeo-Johnson |
| PM10_lag1 | Yeo-Johnson |
| PM10_lag3 | Yeo-Johnson |
| PM10_lag24 | Yeo-Johnson |
| PM10_roll_mean3 | Yeo-Johnson |
| PM10_roll_std3 | Yeo-Johnson |
| PM10_roll_mean24 | Yeo-Johnson |
| PM10_roll_std24 | Yeo-Johnson |

**Configuration saved to:** `artifacts/skew_transforms.json`

---

## 5. Feature Engineering

### Time Features (from datetime):
- `hour` - Hour of day (0-23)
- `day` - Day of month (1-31)
- `weekday` - Day of week (0=Monday, 6=Sunday)
- `month` - Month (1-12)

### Cyclical Encoding:
- `hour_sin`, `hour_cos` - Sine/cosine encoding of hour
- `month_sin`, `month_cos` - Sine/cosine encoding of month

### Lag Features (causal, no future leakage):
- `PM10_lag1` - PM10 value 1 hour ago
- `PM10_lag3` - PM10 value 3 hours ago
- `PM10_lag24` - PM10 value 24 hours ago (same hour yesterday)

### Rolling Statistics (shifted to avoid leakage):
- `PM10_roll_mean3` - Rolling mean of past 3 hours
- `PM10_roll_std3` - Rolling std of past 3 hours
- `PM10_roll_mean24` - Rolling mean of past 24 hours
- `PM10_roll_std24` - Rolling std of past 24 hours

---

## 6. Feature Selection

### Methods Applied:
1. **Variance Filter:** Remove near-constant features (threshold: 1e-5)
2. **Correlation Filter:** Remove one of highly correlated pairs (|r| > 0.95)
3. **Mutual Information:** Rank features by information with target

### Results:
- **Dropped by variance:** None
- **Dropped by correlation:** `PM10_roll_mean3` (correlated with other rolling features)
- **Final features kept:** 20

### Final Feature List:
```
PM2.5, temperature, rain, pressure, precipitation, wind_speed,
hour, day, weekday, month, hour_sin, hour_cos, month_sin, month_cos,
PM10_lag1, PM10_lag3, PM10_lag24, PM10_roll_std3, PM10_roll_mean24, PM10_roll_std24
```

**Saved to:** `artifacts/feature_list.json`

---

## 7. Window Configuration

| Parameter | Value | Explanation |
|-----------|-------|-------------|
| time_delta_seconds | 3600.0 | 1 hour between measurements |
| max_rows_week | 168 | Maximum 168 hourly measurements in 1 week |
| chosen_window_rows | 24 | **24 hours (1 day)** - within 1 week limit |
| horizon | 1 | Predict 1 step ahead |

**Saved to:** `artifacts/window_config.json`

---

## 8. Train/Test Split

- **Training period:** First 365 days from earliest timestamp
- **Test period:** All data after training period
- **Validation:** 15% of training data (held out for early stopping)

---

## 9. Hyperparameter Experiments

### Attempt 1: LSTM (64 units)
```
model_type: LSTM
units: 64
layers: 2
dropout: 0.2
learning_rate: 1e-3
batch_size: 32
epochs: 50
```

### Attempt 2: GRU (64 units)
```
model_type: GRU
units: 64
layers: 2
dropout: 0.1
learning_rate: 5e-4
batch_size: 32
epochs: 50
```

### Attempt 3: LSTM (128 units)
```
model_type: LSTM
units: 128
layers: 2
dropout: 0.2
learning_rate: 1e-3
batch_size: 64
epochs: 60
```

### Best Model Selected:
- Based on lowest validation loss
- Full results logged in `experiments/runs.csv` (52 total runs)
- Best model saved to `models/base_rnn_model.keras`

---

## 10. Final Test Metrics

| Metric | Value |
|--------|-------|
| MAE | 0.1529 |
| MAPE | 6.92% |
| MSE | 0.0428 |
| EVS | 0.8333 (83.33%) |

**Saved to:** `experiments/base_metrics.json`

---

## 11. Model Architecture

```
Input Shape: (24, 20) - 24 timesteps, 20 features
    |
LSTM/GRU Layer 1 (return_sequences=True) + Dropout
    |
LSTM/GRU Layer 2 (return_sequences=False) + Dropout
    |
Dense Layer (units/2, activation='relu')
    |
Output Dense (1) - Single PM10 prediction
```

**Callbacks:**
- EarlyStopping (patience=8, monitor='val_loss')
- ReduceLROnPlateau (patience=4, factor=0.5)
- ModelCheckpoint (save_best_only=True)

---

## 12. Visualization

- **Actual vs Predicted plot:** `experiments/plots/actual_vs_pred.png`
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 169b0367-a921-42fe-b72a-ea241c735266
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 86b2b508-858c-4dd0-b0f6-67333d715687
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 26031e68-dac0-46d3-bf08-82bdd690d411
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 03012b73-11f3-4186-bf86-560b4cb6487f
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 43526c7e-04d1-4740-b302-fccef2da1708
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 14447619-a697-4f74-a723-c48f2910fddb
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 9e02a70e-f0d2-4bfb-ab81-60cb85b3486f
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: fcf0eb7f-0a75-4604-8c91-45080f2e7cbd
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 128bef39-d240-4d0f-8bb2-f687a25a07a7
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: ad08a24f-b875-4a70-bbe0-2b93b3324c2f
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 8c1ac430-76cd-4423-b9dc-ce44a6e837d8
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 6caa1739-f412-4e2f-8d7f-d794d4b57070
# Experiment log
## Dataset schema

columns and dtypes:
- datetime: datetime64[ns]
- PM10: float64
- PM2.5: float64
- temperature: float64
- rain: float64
- pressure: float64
- precipitation: float64
- wind_speed: float64
- clouds: object
- wind_direction: object

## Missingness report
- datetime: 0.0%
- PM10: 1.27%
- PM2.5: 1.27%
- temperature: 1.52%
- rain: 1.52%
- pressure: 1.63%
- precipitation: 1.52%
- wind_speed: 1.52%
- clouds: 1.52%
- wind_direction: 49.16%

## Imputation strategy
- numeric: time_interpolation_then_ffill_bfill
- non_numeric: dropped

## Skewness corrections
- threshold: 1.0
- applied: {'PM10': {'method': 'log1p'}, 'PM2.5': {'method': 'log1p'}, 'rain': {'method': 'yeo-johnson'}, 'wind_speed': {'method': 'yeo-johnson'}, 'PM10_lag1': {'method': 'yeo-johnson'}, 'PM10_lag3': {'method': 'yeo-johnson'}, 'PM10_lag24': {'method': 'yeo-johnson'}, 'PM10_roll_mean3': {'method': 'yeo-johnson'}, 'PM10_roll_std3': {'method': 'yeo-johnson'}, 'PM10_roll_mean24': {'method': 'yeo-johnson'}, 'PM10_roll_std24': {'method': 'yeo-johnson'}}

## Feature engineering
- time features: hour, day, weekday, month
- cyclical features: hour_sin, hour_cos, month_sin, month_cos
- lag features: [1, 3, 24]
- rolling windows: [3, 24]

## Feature selection
- kept features: 20
- dropped_by_variance: []
- dropped_by_correlation: ['PM10_roll_mean3']
- dropped_by_mi: []

## Window configuration
- time_delta_seconds: 3600.0
- max_rows_week: 168
- chosen_window_rows: 24

## Hyperparameter attempts
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=50
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=50
- attempt_3: LSTM units=128 layers=2 dropout=0.2 lr=1e-3 batch=64 epochs=60
- best_run_id: 25532128-9d1a-4055-9f0d-11fd2c716cff
