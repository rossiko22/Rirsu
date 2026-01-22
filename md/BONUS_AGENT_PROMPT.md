# BONUS EXTENSION PROMPT – N-HiTS Literature Model (Grade 9–10)

You are extending an EXISTING, WORKING PM10 forecasting project.

The project already contains:
- Full preprocessing pipeline
- Base RNN (LSTM/GRU) training
- Experiment logging (`experiments/runs.csv`, `experiments/exp_log.md`)
- Evaluation with MAE, MAPE, MSE, EVS
- Flask API
- Docker packaging
- End-to-end reproducible pipeline

Your task is to implement the **additional (“bonus”) part** required for grades **9–10**:

> Use a method from a scientific paper with open-source code, adapt it to PM10 time series, train it, evaluate it with the same metrics, and compare it with the base RNN model.

This must be integrated into the SAME repository and pipeline.

---

## 1) Fixed Literature Method (MANDATORY)

You MUST use the following scientific method:

**N-HiTS – Neural Hierarchical Interpolation for Time Series Forecasting**  
Paper (2022): *N-HiTS: Neural Hierarchical Interpolation for Time Series Forecasting*  
Abstract: https://huggingface.co/papers/2201.12886  

Use a **real, maintained implementation**:

- Primary implementation:  
  https://github.com/Nixtla/neuralforecast  
  (Contains N-HiTS in `neuralforecast/models/nhits.py`)

Optional fallback (only if needed):
- https://github.com/cchallu/n-hits

You must document in `literature_report.md`:
- Paper title
- Authors
- Year (2022)
- Link to abstract
- Link to GitHub repository used
- Explanation of N-HiTS:
  - hierarchical block structure
  - interpolation-based basis
  - multi-resolution modeling
  - how it differs from RNNs (non-recurrent, feed-forward, decomposition)

N-HiTS is the **only** literature model for this bonus part.

---

## 2) Project Structure Extension

Create:

literature_model/
├── README.md
├── setup_repo.py
├── convert_pm10_data.py
├── train_literature_model.py
├── evaluate_literature_model.py
└── outputs/
├── metrics.json
├── predictions.npy
└── plot.png


Also create:

experiments/literature_comparison.md
literature_report.md


---

## 3) setup_repo.py

This script must:

- Clone `https://github.com/Nixtla/neuralforecast` (if not already present)
- Install its dependencies into the current environment
- Run a minimal example from the library on its **original demo data**
- Log success/failure

This proves the literature code works *before* adaptation.

---

## 4) convert_pm10_data.py

This script must:

- Load PM10 data using the **existing preprocessing pipeline**
- Use the SAME:
  - train/test split (first year vs rest)
  - window size
  - horizon
  - feature set
- Convert PM10 data into the format expected by `neuralforecast`:
  - dataframe with columns: `unique_id`, `ds`, `y`, and exogenous features if used
- Save converted datasets into:
literature_model/data/train.csv
literature_model/data/test.csv


This is an **adapter layer only**.  
Do NOT change the base preprocessing logic.

---


This is an **adapter layer only**.  
Do NOT change the base preprocessing logic.

---

## 5) train_literature_model.py

This script must:

- Use `neuralforecast` with `NHiTS`
- Train N-HiTS on PM10 training data
- Use reduced epochs or dimensions if needed
- Log:
  - configuration
  - training time
  - final training loss
- Save trained model in:
literature_model/outputs/


---

## 6) evaluate_literature_model.py

This script must:

- Load the trained N-HiTS model
- Predict on the PM10 test set
- Compute EXACTLY the same metrics as the base model:
  - MAE
  - MAPE
  - MSE
  - EVS
- Save metrics to:
literature_model/outputs/metrics.json


- Save predictions array
- Generate one plot:

actual vs predicted (same span as base model)
→ literature_model/outputs/plot.png


---

## 7) Comparison

Create `experiments/literature_comparison.md`:

- Table:

| Model            | MAE | MAPE | MSE | EVS |
|------------------|-----|------|-----|-----|
| Base RNN (GRU)   | ... | ...  | ... | ... |
| N-HiTS (Paper)   | ... | ...  | ... | ... |

- Include:
  - Base model plot
  - N-HiTS plot

- Commentary:
  - accuracy
  - stability
  - training time
  - implementation complexity
  - when N-HiTS is better than RNNs and when it is not

---

## 8) literature_report.md

Write a concise academic report:

1. Method Overview  
   - Paper summary  
   - Architecture  
   - Key ideas  

2. Adaptation to PM10  
   - Data conversion  
   - Window/horizon mapping  
   - Normalization  

3. Experimental Setup  
   - Hardware  
   - Epochs  
   - Parameters  

4. Results  
   - Metrics table  
   - Graphs  

5. Discussion & Conclusion  
   - Strengths  
   - Weaknesses  
   - When N-HiTS is preferable  
   - Limitations  

---

## 9) Integration Rules

- Do NOT break the base pipeline
- Use the same preprocessing logic
- Use the same metrics implementation
- Reuse utilities where possible
- All scripts must be runnable:

```bash
python literature_model/setup_repo.py
python literature_model/convert_pm10_data.py
python literature_model/train_literature_model.py
python literature_model/evaluate_literature_model.py

10) Acceptance Criteria

The bonus part is complete only if:

A real external repository (NeuralForecast) is cloned and executed

N-HiTS is trained on PM10 data

MAE, MAPE, MSE, EVS are computed on the SAME test set

Results are compared with the base RNN model

literature_report.md exists

All outputs are included in the final ZIP

This extension must elevate the project from grade 8 to grade 9–10 level.

Begin implementation now.


---

This version is:

- Fully aligned with your professor’s “dodatni del” description  
- Uses a **real scientific model** (N-HiTS, 2022)  
- Uses a **real, maintained repository** (`Nixtla/neuralforecast`)  
- Forces true adaptation, training, evaluation, and comparison  
- Produces exactly what is needed for a **9–10 grade defense**
