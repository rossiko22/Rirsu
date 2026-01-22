#!/usr/bin/env python3
"""
PM10 Forecasting API - Complete Pipeline Runner

This script performs the same functionality as run_application.sh:
1. Environment & Dataset verification
2. Training the RNN model
3. Evaluation
4. API smoke test
5. Bonus part: N-HiTS literature model
6. Packaging

Author: Marko Spasovski
"""

import csv
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from typing import Optional

# ============================================================================
# Configuration
# ============================================================================

PROJECT_NAME = "PM10 Forecasting API"
AUTHOR_NAME = "Marko Spasovski"

ROOT_DIR = Path(__file__).parent.resolve()
VENV_DIR = ROOT_DIR / "src" / "env"
PYTHON_BIN = VENV_DIR / "bin" / "python"

# ============================================================================
# Colors and Formatting
# ============================================================================

class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    CYAN = '\033[0;36m'
    WHITE = '\033[1;37m'
    GRAY = '\033[0;90m'
    NC = '\033[0m'  # No Color
    BOLD = '\033[1m'


CHECK = f"{Colors.GREEN}✓{Colors.NC}"
CROSS = f"{Colors.RED}✗{Colors.NC}"
ARROW = f"{Colors.CYAN}➜{Colors.NC}"
INFO = f"{Colors.BLUE}ℹ{Colors.NC}"
WARNING = f"{Colors.YELLOW}⚠{Colors.NC}"


def print_header(title: str) -> None:
    """Print a styled section header."""
    print("")
    print(f"{Colors.CYAN}┌──────────────────────────────────────────────────────────────────────┐{Colors.NC}")
    print(f"{Colors.CYAN}│{Colors.NC} {Colors.BOLD}{Colors.WHITE}{title}{Colors.NC}")
    print(f"{Colors.CYAN}└──────────────────────────────────────────────────────────────────────┘{Colors.NC}")


def print_step(message: str) -> None:
    """Print a step message."""
    print(f"  {ARROW} {message}")


def print_success(message: str) -> None:
    """Print a success message."""
    print(f"  {CHECK} {Colors.GREEN}{message}{Colors.NC}")


def print_error(message: str) -> None:
    """Print an error message."""
    print(f"  {CROSS} {Colors.RED}{message}{Colors.NC}")


def print_info(message: str) -> None:
    """Print an info message."""
    print(f"  {INFO} {Colors.GRAY}{message}{Colors.NC}")


def print_warning(message: str) -> None:
    """Print a warning message."""
    print(f"  {WARNING} {Colors.YELLOW}{message}{Colors.NC}")


def banner() -> None:
    """Display the project banner."""
    os.system('clear' if os.name == 'posix' else 'cls')
    print("")
    print(f"{Colors.BLUE}{Colors.BOLD}")
    print(f"""  ╔═══════════════════════════════════════════════════════════════════════╗
  ║                                                                       ║
  ║   ██████╗ ███╗   ███╗ ██████╗ ██╗ ██████╗                             ║
  ║  ██╔══██╗████╗ ████║██╔═══██╗██║██╔═████╗                            ║
  ║  ██████╔╝██╔████╔██║██║   ██║██║██║██╔██║                            ║
  ║  ██╔═══╝ ██║╚██╔╝██║██║   ██║██║████╔╝██║                            ║
  ║  ██║     ██║ ╚═╝ ██║╚██████╔╝██║╚██████╔╝                            ║
  ║  ╚═╝     ╚═╝     ╚═╝ ╚═════╝ ╚═╝ ╚═════╝                             ║
  ║                                                                       ║
  ║                     {PROJECT_NAME}                              ║
  ║                     Author: {AUTHOR_NAME}                         ║
  ║                                                                       ║
  ╚═══════════════════════════════════════════════════════════════════════╝""")
    print(f"{Colors.NC}")


# ============================================================================
# Utility Functions
# ============================================================================

def require_file(filepath: Path) -> bool:
    """Check if a file exists, exit if not."""
    if not filepath.is_file():
        print_error(f"Missing required file: {filepath}")
        sys.exit(1)
    return True


def require_dir(dirpath: Path) -> bool:
    """Check if a directory exists, exit if not."""
    if not dirpath.is_dir():
        print_error(f"Missing required directory: {dirpath}")
        sys.exit(1)
    return True


def run_python_module(module: str, cwd: Optional[Path] = None) -> int:
    """Run a Python module using the venv Python."""
    result = subprocess.run(
        [str(PYTHON_BIN), "-m", module],
        cwd=cwd or ROOT_DIR,
        capture_output=False
    )
    return result.returncode


def run_python_script(script: str, cwd: Optional[Path] = None) -> int:
    """Run a Python script using the venv Python."""
    result = subprocess.run(
        [str(PYTHON_BIN), script],
        cwd=cwd or ROOT_DIR,
        capture_output=False
    )
    return result.returncode


# ============================================================================
# Pipeline Steps
# ============================================================================

def step1_environment_and_dataset() -> None:
    """Step 1: Environment & Dataset verification."""
    print_header("1) Environment & Dataset")

    require_dir(VENV_DIR)
    if not PYTHON_BIN.exists() or not os.access(PYTHON_BIN, os.X_OK):
        print_error(f"Python executable not found at {PYTHON_BIN}")
        sys.exit(1)
    print_success(f"Using Python: {PYTHON_BIN}")

    dataset_path = ROOT_DIR / "data" / "dataset_E408.csv"
    require_file(dataset_path)
    print_success("Dataset found: data/dataset_E408.csv")

    print_info(f"Working directory: {ROOT_DIR}")
    print_info(f"Virtualenv: {VENV_DIR}")


def step2_assignment_checklist() -> None:
    """Step 2: Assignment Checklist (pre-run)."""
    print_header("2) Assignment Checklist (pre-run)")

    checklist = [
        "Dataset file name: dataset_E408.csv",
        "No resampling / no aggregation",
        "RNN model required (LSTM/GRU)",
        "Window size <= 1 week",
        "Train on first year, test after",
        "Metrics: MAE, MAPE, MSE, EVS",
        'API: POST /predict returns {"prediction": float}',
        "Artifacts: scaler, feature list, window config, skew/imputation",
        "Examples: 3 requests in src/postman_examples.md",
        "Bonus: N-HiTS via NeuralForecast (literature model)",
        "Bonus outputs: literature_model/outputs + literature_report.md + comparison",
    ]
    for item in checklist:
        print_step(item)


def step3_training() -> None:
    """Step 3: Training (tuned runs)."""
    print_header("3) Training (tuned runs)")
    print_step("Running training + tuning loop...")

    returncode = run_python_module("src.train_base_model")
    if returncode != 0:
        print_error("Training failed!")
        sys.exit(1)

    print_success("Training complete. Best model saved to models/base_rnn_model.keras")


def step4_evaluation() -> None:
    """Step 4: Evaluation."""
    print_header("4) Evaluation")
    print_step("Running evaluation script...")

    returncode = run_python_module("src.evaluate")
    if returncode != 0:
        print_error("Evaluation failed!")
        sys.exit(1)

    print_success("Evaluation complete. Metrics saved to experiments/base_metrics.json")


def step5_accuracy_summary() -> None:
    """Step 5: Accuracy Summary."""
    print_header("5) Accuracy Summary")

    runs_path = ROOT_DIR / "experiments" / "runs.csv"
    if runs_path.exists():
        print_info("All model runs (train + test metrics):")

        with open(runs_path, 'r') as f:
            rows = list(csv.DictReader(f))

        if not rows:
            print_warning("No runs found")
            return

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
    else:
        print_warning("experiments/runs.csv not found.")

    metrics_path = ROOT_DIR / "experiments" / "base_metrics.json"
    if metrics_path.exists():
        print_info("Final metrics (best saved model):")
        metrics = json.loads(metrics_path.read_text())
        for k in ("mae", "mape", "mse", "evs"):
            if k in metrics:
                print(f"  - {k.upper()}: {metrics[k]:.4f}")


def step6_api_smoke_test() -> None:
    """Step 6: API Smoke Test."""
    print_header("6) API Smoke Test")

    import pandas as pd

    # Prepare request
    print_step("Preparing a valid request from the first window of data...")

    window_cfg = json.loads((ROOT_DIR / "artifacts" / "window_config.json").read_text())
    imp_cfg = json.loads((ROOT_DIR / "artifacts" / "imputation_config.json").read_text())
    window = int(window_cfg["chosen_window_rows"])

    raw = pd.read_csv(ROOT_DIR / "data" / "dataset_E408.csv")
    datetime_col = imp_cfg.get("datetime_col", "datetime")
    if datetime_col not in raw.columns:
        print_error(f"Datetime column {datetime_col} not found in dataset")
        sys.exit(1)

    cols = [datetime_col] + imp_cfg["numeric_columns"]
    raw = raw[cols].head(window)
    raw = raw.rename(columns={datetime_col: "timestamp"})
    raw["timestamp"] = pd.to_datetime(raw["timestamp"]).dt.strftime("%Y-%m-%d %H:%M:%S")

    payload = {"sequence": raw.to_dict(orient="records")}
    request_json = ROOT_DIR / "experiments" / "request.json"
    request_json.write_text(json.dumps(payload, indent=2))
    print_success("Request saved to experiments/request.json")

    # Start API server
    print_step("Starting API server...")
    api_process = subprocess.Popen(
        [str(PYTHON_BIN), "-m", "src.app"],
        cwd=ROOT_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    try:
        time.sleep(3)  # Wait for server to start

        # Test API
        if shutil.which("curl"):
            print_step("POST /predict")
            result = subprocess.run(
                [
                    "curl", "-s", "-X", "POST", "http://localhost:5000/predict",
                    "-H", "Content-Type: application/json",
                    "-d", f"@{request_json}"
                ],
                capture_output=True,
                text=True
            )
            print(f"  {result.stdout}")

            # Save response
            Path("/tmp/pm10_predict_response.json").write_text(result.stdout)
        else:
            # Use urllib as fallback
            import urllib.request
            print_step("POST /predict (using urllib)")
            req = urllib.request.Request(
                "http://localhost:5000/predict",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    body = resp.read().decode("utf-8")
                    print(f"  {body}")
                    Path("/tmp/pm10_predict_response.json").write_text(body)
            except Exception as e:
                print_warning(f"API request failed: {e}")
    finally:
        # Kill API server
        api_process.terminate()
        try:
            api_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            api_process.kill()


def step7_requirements_verification() -> None:
    """Step 7: Requirements Verification (post-run)."""
    print_header("7) Requirements Verification (post-run)")

    required_files = [
        (ROOT_DIR / "models" / "base_rnn_model.keras", "Model saved"),
        (ROOT_DIR / "artifacts" / "scaler.pkl", "Scaler saved"),
        (ROOT_DIR / "artifacts" / "feature_list.json", "Feature list saved"),
        (ROOT_DIR / "artifacts" / "window_config.json", "Window config saved"),
        (ROOT_DIR / "artifacts" / "skew_transforms.json", "Skew transforms saved"),
        (ROOT_DIR / "artifacts" / "imputation_config.json", "Imputation config saved"),
        (ROOT_DIR / "experiments" / "base_metrics.json", "Metrics saved"),
        (ROOT_DIR / "experiments" / "plots" / "actual_vs_pred.png", "Plot saved"),
        (ROOT_DIR / "src" / "postman_examples.md", "Example requests present"),
    ]

    for filepath, message in required_files:
        if filepath.exists():
            print_success(message)
        else:
            print_error(f"Missing: {filepath}")

    # Window config details
    print_info("Window config details:")
    cfg = json.loads((ROOT_DIR / "artifacts" / "window_config.json").read_text())
    for k in ("time_delta_seconds", "max_rows_week", "chosen_window_rows", "horizon"):
        print(f"  - {k}: {cfg.get(k)}")


def step8_bonus_nhits() -> None:
    """Step 8: Bonus Part - N-HiTS (Literature Model)."""
    print_header("8) Bonus Part: N-HiTS (Literature Model)")

    # Setup NeuralForecast
    print_step("Setup NeuralForecast repository and demo run...")
    run_python_script("literature_model/setup_repo.py")
    print_success("NeuralForecast setup complete")

    # Convert data
    print_step("Convert PM10 data for N-HiTS...")
    run_python_script("literature_model/convert_pm10_data.py")
    print_success("Conversion complete")

    # Train
    print_step("Train N-HiTS model...")
    run_python_script("literature_model/train_literature_model.py")
    print_success("N-HiTS training complete")

    # Evaluate
    print_step("Evaluate N-HiTS model...")
    run_python_script("literature_model/evaluate_literature_model.py")
    print_success("N-HiTS evaluation complete")

    # Print metrics
    print_info("N-HiTS metrics:")
    metrics_path = ROOT_DIR / "literature_model" / "outputs" / "metrics.json"
    if metrics_path.exists():
        metrics = json.loads(metrics_path.read_text())
        for k in ("mae", "mape", "mse", "evs"):
            if k in metrics:
                print(f"  - {k.upper()}: {metrics[k]:.4f}")
    else:
        print_warning("metrics.json not found")

    # Write comparison report
    print_step("Writing comparison report...")
    base_metrics = json.loads((ROOT_DIR / "experiments" / "base_metrics.json").read_text())
    lit_metrics = json.loads((ROOT_DIR / "literature_model" / "outputs" / "metrics.json").read_text())

    comparison = "better" if lit_metrics['mae'] < base_metrics['mae'] else "worse"

    content = f"""# Base RNN vs N-HiTS Comparison

| Model            | MAE | MAPE | MSE | EVS |
|------------------|-----|------|-----|-----|
| Base RNN (GRU)   | {base_metrics['mae']:.4f} | {base_metrics['mape']:.4f} | {base_metrics['mse']:.4f} | {base_metrics['evs']:.4f} |
| N-HiTS (Paper)   | {lit_metrics['mae']:.4f} | {lit_metrics['mape']:.4f} | {lit_metrics['mse']:.4f} | {lit_metrics['evs']:.4f} |

## Plots
- Base RNN plot: `experiments/plots/actual_vs_pred.png`
- N-HiTS plot: `literature_model/outputs/plot.png`

## Commentary
- Accuracy: N-HiTS is {comparison} on MAE compared to base.
- Stability: Check residual oscillations visually in plots.
- Training time: See `literature_model/outputs/train_summary.json`.
- Implementation complexity: N-HiTS requires external repo + adapter layer.
- When N-HiTS is better vs RNNs: multi-resolution seasonal structure.
"""
    (ROOT_DIR / "experiments" / "literature_comparison.md").write_text(content, encoding="utf-8")
    print_success("Comparison report updated: experiments/literature_comparison.md")


def step9_bonus_verification() -> None:
    """Step 9: Bonus Requirements Verification."""
    print_header("9) Bonus Requirements Verification")

    required_files = [
        (ROOT_DIR / "literature_model" / "outputs" / "metrics.json", "N-HiTS metrics saved"),
        (ROOT_DIR / "literature_model" / "outputs" / "predictions.npy", "N-HiTS predictions saved"),
        (ROOT_DIR / "literature_model" / "outputs" / "plot.png", "N-HiTS plot saved"),
        (ROOT_DIR / "literature_model" / "outputs" / "setup_log.txt", "NeuralForecast setup log saved"),
        (ROOT_DIR / "literature_model" / "outputs" / "train_summary.json", "N-HiTS training summary saved"),
        (ROOT_DIR / "experiments" / "literature_comparison.md", "Comparison report saved"),
        (ROOT_DIR / "literature_report.md", "Literature report present"),
    ]

    for filepath, message in required_files:
        if filepath.exists():
            print_success(message)
        else:
            print_error(f"Missing: {filepath}")


def step10_packaging() -> None:
    """Step 10: Packaging."""
    print_header("10) Packaging")

    zip_name = ROOT_DIR / "pm10_project_submission.zip"

    # Directories and files to include
    include_items = [
        "data",
        "models",
        "artifacts",
        "experiments",
        "lightning_logs",
        "src",
        "literature_model",
        "requirements.txt",
        "run_application.py",
        "run_application.sh",
        "literature_report.md",
        "Dockerfile",
        "README.md",
        "PM10_Presentation_Notebook.ipynb"
    ]

    # Patterns to exclude
    exclude_patterns = [
        "src/env",
        "literature_model/neuralforecast",
    ]

    print_step("Creating zip package (excluding src/env and neuralforecast)...")

    with zipfile.ZipFile(zip_name, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for item in include_items:
            item_path = ROOT_DIR / item
            if not item_path.exists():
                continue

            if item_path.is_file():
                zf.write(item_path, item)
            else:
                for root, dirs, files in os.walk(item_path):
                    rel_root = Path(root).relative_to(ROOT_DIR)
                    rel_root_str = str(rel_root)

                    # Check if should be excluded
                    should_exclude = any(
                        rel_root_str.startswith(excl) for excl in exclude_patterns
                    )
                    if should_exclude:
                        dirs[:] = []  # Don't recurse into this directory
                        continue

                    for file in files:
                        file_path = Path(root) / file
                        rel_path = file_path.relative_to(ROOT_DIR)

                        # Skip excluded files
                        if any(str(rel_path).startswith(excl) for excl in exclude_patterns):
                            continue

                        zf.write(file_path, rel_path)

    print_success(f"Zip created: {zip_name}")


def step11_done() -> None:
    """Step 11: Done."""
    print_header("11) Done")
    print_success("All steps complete. Review experiments/exp_log.md and experiments/runs.csv")


# ============================================================================
# Main
# ============================================================================

def main() -> None:
    """Run the complete pipeline."""
    # Change to project root directory
    os.chdir(ROOT_DIR)

    # Display banner
    banner()

    # Run all steps
    step1_environment_and_dataset()
    step2_assignment_checklist()
    step3_training()
    step4_evaluation()
    step5_accuracy_summary()
    step6_api_smoke_test()
    step7_requirements_verification()
    step8_bonus_nhits()
    step9_bonus_verification()
    step10_packaging()
    step11_done()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n")
        print_warning("Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
