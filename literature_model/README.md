# Literature Model (N-HiTS)

This folder contains the bonus part of the project using the N-HiTS model from the NeuralForecast repository.

Run order:

```bash
python literature_model/setup_repo.py
python literature_model/convert_pm10_data.py
python literature_model/train_literature_model.py
python literature_model/evaluate_literature_model.py
```

Outputs are stored in `literature_model/outputs/`.
