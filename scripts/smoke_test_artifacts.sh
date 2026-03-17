#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ART_DIR="$ROOT_DIR/artifacts"
LOG_DIR="$ART_DIR/logs"
mkdir -p "$LOG_DIR"

RUN_TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

echo "Smoke test started at $RUN_TS" | tee "$LOG_DIR/smoke_summary.log"

echo "[1/4] Python version" | tee -a "$LOG_DIR/smoke_summary.log"
python3 --version | tee "$LOG_DIR/python_version.log"

if [ -d "$ROOT_DIR/.venv" ]; then
  # shellcheck disable=SC1091
  source "$ROOT_DIR/.venv/bin/activate"
fi

cd "$ROOT_DIR"

echo "[2/4] Unit tests" | tee -a "$LOG_DIR/smoke_summary.log"
pytest -q | tee "$LOG_DIR/pytest.log"

echo "[3/4] Validation run" | tee -a "$LOG_DIR/smoke_summary.log"
python3 "$ROOT_DIR/scripts/run_local_validation.py" \
  --log "$ROOT_DIR/sample_data/auth.log" \
  --threshold 10 \
  --window 300 \
  --year 2026 | tee "$LOG_DIR/validation.log"

echo "[4/4] Sample data generation + re-validate" | tee -a "$LOG_DIR/smoke_summary.log"
python3 "$ROOT_DIR/scripts/generate_auth_log.py" \
  --output "artifacts/generated_auth.log" \
  --baseline 40 \
  --burst 18 \
  --seed 1337 | tee "$LOG_DIR/generation.log"

python3 "$ROOT_DIR/scripts/run_local_validation.py" \
  --log "$ART_DIR/generated_auth.log" \
  --threshold 10 \
  --window 300 \
  --year 2026 | tee "$LOG_DIR/validation_generated.log"

echo "Smoke test completed successfully at $(date -u +"%Y-%m-%dT%H:%M:%SZ")" | tee -a "$LOG_DIR/smoke_summary.log"
