from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
LIT_DIR = Path(__file__).resolve().parent
REPO_DIR = LIT_DIR / "neuralforecast"
LOG_PATH = LIT_DIR / "outputs" / "setup_log.txt"


def log_line(handle, message: str) -> None:
    handle.write(message + "\n")
    handle.flush()
    print(message, flush=True)


def run_stream(handle, cmd: list[str], cwd: Path | None = None) -> int:
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        handle.write(line)
        handle.flush()
        print(line.rstrip(), flush=True)
    return proc.wait()


def main() -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("w", encoding="utf-8") as logf:
        log_line(logf, "=== N-HiTS setup ===")
        log_line(logf, f"Repo dir: {REPO_DIR}")

        if not REPO_DIR.exists():
            log_line(logf, "Cloning neuralforecast repository...")
            code = run_stream(
                logf,
                ["git", "clone", "https://github.com/Nixtla/neuralforecast", str(REPO_DIR)],
            )
            if code != 0:
                raise SystemExit("Failed to clone neuralforecast")
            log_line(logf, "Clone neuralforecast: OK")
        else:
            log_line(logf, "Clone neuralforecast: SKIPPED (already exists)")

        log_line(logf, "Installing neuralforecast into current env...")
        code = run_stream(
            logf, [str(ROOT_DIR / "src" / "env" / "bin" / "pip"), "install", "-e", str(REPO_DIR)]
        )
        if code != 0:
            raise SystemExit("Failed to install neuralforecast")
        log_line(logf, "Install neuralforecast: OK")

        demo_script = """
from neuralforecast import NeuralForecast
from neuralforecast.models import NHITS
from neuralforecast.utils import AirPassengersDF

nf = NeuralForecast(models=[NHITS(h=12, input_size=24, max_steps=50)], freq='M')
nf.fit(df=AirPassengersDF)
preds = nf.predict()
print(preds.head())
"""
        log_line(logf, "Running NeuralForecast demo (AirPassengers)...")
        code = run_stream(
            logf, [str(ROOT_DIR / "src" / "env" / "bin" / "python"), "-c", demo_script]
        )
        if code != 0:
            raise SystemExit("NeuralForecast demo failed; see setup_log.txt")
        log_line(logf, "Demo run: OK")


if __name__ == "__main__":
    sys.exit(main())
