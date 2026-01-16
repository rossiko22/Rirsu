# Experiment log

(Training script will append detailed logs here.)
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
- attempt_1: LSTM units=64 layers=2 dropout=0.2 lr=1e-3 batch=32 epochs=40
- attempt_2: GRU units=64 layers=2 dropout=0.1 lr=5e-4 batch=32 epochs=30
- attempt_3: LSTM units=128 layers=2 dropout=0.3 lr=1e-3 batch=64 epochs=50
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
- best_run_id: 74081802-7879-46b0-937b-db3b148d88d3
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
- best_run_id: 2a081abd-63b7-4a4f-89ed-252b87329d52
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
- best_run_id: 1492084f-ec99-47c1-a2b9-bd231e292843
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
- best_run_id: 1847cec6-419f-4206-a1ab-17c4411d63b0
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
- best_run_id: 51354e8b-6a83-4b2d-9ec4-f904964fdf96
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
- best_run_id: d4d790a6-7e13-4f67-b88e-62a386f1c127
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
- best_run_id: 2392e160-e330-4d6d-8407-6fefbc1aae28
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
- best_run_id: fd331503-c4bb-4eb1-a0ee-48863b6d5477
