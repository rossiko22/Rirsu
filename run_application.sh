#!/usr/bin/env bash
set -euo pipefail

PROJECT_NAME="PM10 Forecasting API"
AUTHOR_NAME="Marko Spasovski"

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$ROOT_DIR/src/env"
PYTHON_BIN="$VENV_DIR/bin/python"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
WHITE='\033[1;37m'
GRAY='\033[0;90m'
NC='\033[0m'
BOLD='\033[1m'

CHECK="${GREEN}✓${NC}"
CROSS="${RED}✗${NC}"
ARROW="${CYAN}➜${NC}"
INFO="${BLUE}ℹ${NC}"
WARNING="${YELLOW}⚠${NC}"

print_header() {
  echo ""
  echo -e "${CYAN}┌──────────────────────────────────────────────────────────────────────┐${NC}"
  echo -e "${CYAN}│${NC} ${BOLD}${WHITE}$1${NC}"
  echo -e "${CYAN}└──────────────────────────────────────────────────────────────────────┘${NC}"
}

print_step() {
  echo -e "  ${ARROW} $1"
}

print_success() {
  echo -e "  ${CHECK} ${GREEN}$1${NC}"
}

print_error() {
  echo -e "  ${CROSS} ${RED}$1${NC}"
}

print_info() {
  echo -e "  ${INFO} ${GRAY}$1${NC}"
}

print_warning() {
  echo -e "  ${WARNING} ${YELLOW}$1${NC}"
}

banner() {
  clear
  echo ""
  echo -e "${BLUE}${BOLD}"
  cat << EOF_ART
  ╔═══════════════════════════════════════════════════════════════════════╗
  ║                                                                       ║
  ║   ██████╗ ███╗   ███╗ ██████╗ ██╗ ██████╗                             ║
  ║  ██╔══██╗████╗ ████║██╔═══██╗██║██╔═████╗                            ║
  ║  ██████╔╝██╔████╔██║██║   ██║██║██║██╔██║                            ║
  ║  ██╔═══╝ ██║╚██╔╝██║██║   ██║██║████╔╝██║                            ║
  ║  ██║     ██║ ╚═╝ ██║╚██████╔╝██║╚██████╔╝                            ║
  ║  ╚═╝     ╚═╝     ╚═╝ ╚═════╝ ╚═╝ ╚═════╝                             ║
  ║                                                                       ║
  ║                     ${PROJECT_NAME}                              ║
  ║                     Author: ${AUTHOR_NAME}                         ║
  ║                                                                       ║
  ╚═══════════════════════════════════════════════════════════════════════╝
EOF_ART
  echo -e "${NC}"
}

require_file() {
  if [[ ! -f "$1" ]]; then
    print_error "Missing required file: $1"
    exit 1
  fi
}

require_dir() {
  if [[ ! -d "$1" ]]; then
    print_error "Missing required directory: $1"
    exit 1
  fi
}

banner

print_header "1) Environment & Dataset"
require_dir "$VENV_DIR"
if [[ ! -x "$PYTHON_BIN" ]]; then
  print_error "Python executable not found at $PYTHON_BIN"
  exit 1
fi
print_success "Using Python: $PYTHON_BIN"
require_file "$ROOT_DIR/data/dataset_E408.csv"
print_success "Dataset found: data/dataset_E408.csv"
print_info "Working directory: $ROOT_DIR"
print_info "Virtualenv: $VENV_DIR"

print_header "2) Assignment Checklist (pre-run)"
print_step "Dataset file name: dataset_E408.csv"
print_step "No resampling / no aggregation"
print_step "RNN model required (LSTM/GRU)"
print_step "Window size <= 1 week"
print_step "Train on first year, test after"
print_step "Metrics: MAE, MAPE, MSE, EVS"
print_step "API: POST /predict returns {\"prediction\": float}"
print_step "Artifacts: scaler, feature list, window config, skew/imputation"
print_step "Examples: 3 requests in src/postman_examples.md"
print_step "Bonus: N-HiTS via NeuralForecast (literature model)"
print_step "Bonus outputs: literature_model/outputs + literature_report.md + comparison"

print_header "3) Training (tuned runs)"
print_step "Running training + tuning loop..."
"$PYTHON_BIN" -m src.train_base_model
print_success "Training complete. Best model saved to models/base_rnn_model.keras"

print_header "4) Evaluation"
print_step "Running evaluation script..."
"$PYTHON_BIN" -m src.evaluate
print_success "Evaluation complete. Metrics saved to experiments/base_metrics.json"

print_header "5) Accuracy Summary"
if [[ -f "$ROOT_DIR/experiments/runs.csv" ]]; then
  print_info "All model runs (train + test metrics):"
  "$PYTHON_BIN" - <<'PY'
import csv
from pathlib import Path
rows = list(csv.DictReader(Path("experiments/runs.csv").open()))
if not rows:
    raise SystemExit("No runs found")
print("\n  RUN_ID                                MODEL  W  UNITS  LAYERS  DROP  LR      VAL_LOSS  MAE     MAPE    MSE     EVS")
for row in rows:
    print(
        f"  {row['run_id'][:8]}...  {row['model_type']:5}  {row['window_W']:>2}  {row['units']:>5}  "
        f"{row['layers']:>6}  {row['dropout']:>4}  {row['lr']:>7}  {row['val_loss']:>8}  "
        f"{row['test_mae']:>6}  {row['test_mape']:>7}  {row['test_mse']:>7}  {row['test_evs']:>6}"
    )

best = min(rows, key=lambda r: float(r['val_loss']) if r['val_loss'] else float('inf'))
print("\nBest by val_loss:")
print(
    f"- run_id={best['run_id']} model={best['model_type']} units={best['units']} layers={best['layers']} "
    f"dropout={best['dropout']} lr={best['lr']} val_loss={best['val_loss']}"
)
PY
else
  print_warning "experiments/runs.csv not found."
fi

if [[ -f "$ROOT_DIR/experiments/base_metrics.json" ]]; then
  print_info "Final metrics (best saved model):"
  "$PYTHON_BIN" - <<'PY'
import json
from pathlib import Path
metrics = json.loads(Path("experiments/base_metrics.json").read_text())
for k in ("mae", "mape", "mse", "evs"):
    if k in metrics:
        print(f"- {k.upper()}: {metrics[k]:.4f}")
PY
fi

print_header "6) API Smoke Test"
REQUEST_JSON="$ROOT_DIR/experiments/request.json"
print_step "Preparing a valid request from the first window of data..."
"$PYTHON_BIN" - <<'PY'
import json
from pathlib import Path
import pandas as pd

window_cfg = json.loads(Path("artifacts/window_config.json").read_text())
imp_cfg = json.loads(Path("artifacts/imputation_config.json").read_text())
window = int(window_cfg["chosen_window_rows"])

raw = pd.read_csv(Path("data") / "dataset_E408.csv")
datetime_col = imp_cfg.get("datetime_col", "datetime")
if datetime_col not in raw.columns:
    raise SystemExit(f"Datetime column {datetime_col} not found in dataset")

cols = [datetime_col] + imp_cfg["numeric_columns"]
raw = raw[cols].head(window)
raw = raw.rename(columns={datetime_col: "timestamp"})
raw["timestamp"] = pd.to_datetime(raw["timestamp"]).dt.strftime("%Y-%m-%d %H:%M:%S")

payload = {"sequence": raw.to_dict(orient="records")}
Path("experiments/request.json").write_text(json.dumps(payload, indent=2))
print("Request saved to experiments/request.json")
PY

print_step "Starting API server..."
"$PYTHON_BIN" -m src.app >/tmp/pm10_api.log 2>&1 &
API_PID=$!
trap 'kill $API_PID >/dev/null 2>&1 || true' EXIT
sleep 3

if command -v curl >/dev/null 2>&1; then
  print_step "POST /predict"
  curl -s -X POST http://localhost:5000/predict \
    -H "Content-Type: application/json" \
    -d @"$REQUEST_JSON" | tee /tmp/pm10_predict_response.json
  echo
else
  print_warning "curl not found; skipping API request"
fi

print_header "7) Requirements Verification (post-run)"
require_file "$ROOT_DIR/models/base_rnn_model.keras" && print_success "Model saved"
require_file "$ROOT_DIR/artifacts/scaler.pkl" && print_success "Scaler saved"
require_file "$ROOT_DIR/artifacts/feature_list.json" && print_success "Feature list saved"
require_file "$ROOT_DIR/artifacts/window_config.json" && print_success "Window config saved"
require_file "$ROOT_DIR/artifacts/skew_transforms.json" && print_success "Skew transforms saved"
require_file "$ROOT_DIR/artifacts/imputation_config.json" && print_success "Imputation config saved"
require_file "$ROOT_DIR/experiments/base_metrics.json" && print_success "Metrics saved"
require_file "$ROOT_DIR/experiments/plots/actual_vs_pred.png" && print_success "Plot saved"
require_file "$ROOT_DIR/src/postman_examples.md" && print_success "Example requests present"

print_info "Window config details:"
"$PYTHON_BIN" - <<'PY'
import json
from pathlib import Path
cfg = json.loads(Path("artifacts/window_config.json").read_text())
for k in ("time_delta_seconds", "max_rows_week", "chosen_window_rows", "horizon"):
    print(f"- {k}: {cfg.get(k)}")
PY

print_header "8) Bonus Part: N-HiTS (Literature Model)"
print_step "Setup NeuralForecast repository and demo run..."
"$PYTHON_BIN" literature_model/setup_repo.py
print_success "NeuralForecast setup complete"

print_step "Convert PM10 data for N-HiTS..."
"$PYTHON_BIN" literature_model/convert_pm10_data.py
print_success "Conversion complete"

print_step "Train N-HiTS model..."
"$PYTHON_BIN" literature_model/train_literature_model.py
print_success "N-HiTS training complete"

print_step "Evaluate N-HiTS model..."
"$PYTHON_BIN" literature_model/evaluate_literature_model.py
print_success "N-HiTS evaluation complete"

print_info "N-HiTS metrics:"
"$PYTHON_BIN" - <<'PY'
import json
from pathlib import Path
metrics_path = Path("literature_model/outputs/metrics.json")
if metrics_path.exists():
    metrics = json.loads(metrics_path.read_text())
    for k in ("mae", "mape", "mse", "evs"):
        print(f"- {k.upper()}: {metrics[k]:.4f}")
else:
    print("metrics.json not found")
PY

print_step "Writing comparison report..."
"$PYTHON_BIN" - <<'PY'
import json
from pathlib import Path

base_metrics = json.loads(Path("experiments/base_metrics.json").read_text())
lit_metrics = json.loads(Path("literature_model/outputs/metrics.json").read_text())

content = f"""# Base RNN vs N-HiTS Comparison

| Model            | MAE | MAPE | MSE | EVS |
|------------------|-----|------|-----|-----|
| Base RNN (GRU)   | {base_metrics['mae']:.4f} | {base_metrics['mape']:.4f} | {base_metrics['mse']:.4f} | {base_metrics['evs']:.4f} |
| N-HiTS (Paper)   | {lit_metrics['mae']:.4f} | {lit_metrics['mape']:.4f} | {lit_metrics['mse']:.4f} | {lit_metrics['evs']:.4f} |

## Plots
- Base RNN plot: `experiments/plots/actual_vs_pred.png`
- N-HiTS plot: `literature_model/outputs/plot.png`

## Commentary
- Accuracy: N-HiTS is {'better' if lit_metrics['mae'] < base_metrics['mae'] else 'worse'} on MAE compared to base.
- Stability: Check residual oscillations visually in plots.
- Training time: See `literature_model/outputs/train_summary.json`.
- Implementation complexity: N-HiTS requires external repo + adapter layer.
- When N-HiTS is better vs RNNs: multi-resolution seasonal structure.
"""
Path("experiments/literature_comparison.md").write_text(content, encoding="utf-8")
PY
print_success "Comparison report updated: experiments/literature_comparison.md"

print_header "9) Bonus Requirements Verification"
require_file "$ROOT_DIR/literature_model/outputs/metrics.json" && print_success "N-HiTS metrics saved"
require_file "$ROOT_DIR/literature_model/outputs/predictions.npy" && print_success "N-HiTS predictions saved"
require_file "$ROOT_DIR/literature_model/outputs/plot.png" && print_success "N-HiTS plot saved"
require_file "$ROOT_DIR/literature_model/outputs/setup_log.txt" && print_success "NeuralForecast setup log saved"
require_file "$ROOT_DIR/literature_model/outputs/train_summary.json" && print_success "N-HiTS training summary saved"
require_file "$ROOT_DIR/experiments/literature_comparison.md" && print_success "Comparison report saved"
require_file "$ROOT_DIR/literature_report.md" && print_success "Literature report present"

print_header "10) Packaging"
if command -v zip >/dev/null 2>&1; then
  ZIP_NAME="$ROOT_DIR/pm10_project_submission.zip"
  print_step "Creating zip package (excluding src/env)..."
  zip -r "$ZIP_NAME" \
    data models artifacts experiments src literature_model requirements.txt Dockerfile README.md \
    -x "src/env/*" -x "src/env/**" -x "literature_model/neuralforecast/*" -x "literature_model/neuralforecast/**" >/dev/null
  print_success "Zip created: $ZIP_NAME"
elif command -v tar >/dev/null 2>&1; then
  TAR_NAME="$ROOT_DIR/pm10_project_submission.tar.gz"
  print_step "Creating tar.gz package (excluding src/env)..."
  tar -czf "$TAR_NAME" \
    --exclude="src/env" \
    --exclude="literature_model/neuralforecast" \
    data models artifacts experiments src literature_model requirements.txt Dockerfile README.md
  print_success "Archive created: $TAR_NAME"
else
  print_warning "Neither zip nor tar found; skipping packaging"
fi

print_header "11) Done"
print_success "All steps complete. Review experiments/exp_log.md and experiments/runs.csv"
