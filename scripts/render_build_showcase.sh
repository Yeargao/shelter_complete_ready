#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m pip install -r backend/requirements.txt -r backend/requirements-adoption-speed.txt -r backend/requirements-low-memory.txt
if [[ "${SHELTER_RENDER_SHOWCASE:-0}" != 1 ]]; then
  echo "Hosted model showcase is not enabled; normal backend retained."
  exit 0
fi
if [[ "${SHELTER_MODEL_DEPLOYMENT_ACK:-0}" != 1 ]]; then
  echo "Hosted model research-use authorization required." >&2
  exit 1
fi
PYTHONPATH=backend python -c 'from render_showcase import check_auth; import os; check_auth(os.environ)'
if [[ -n "${SHELTER_DB_PATH:-}" ]]; then
  echo "Refusing to replace an externally configured database." >&2
  exit 1
fi
if [[ -e .shelter-showcase-assets ]]; then
  PYTHONPATH=backend python backend/provision_render_showcase.py --verify-only
else
  # Render build pipeline runs on separate compute. Remove only our unique
  # temporary virtual environment; it is never part of the deployed runtime.
  TEMP_VENV=$(mktemp -d)
  trap 'rm -rf "$TEMP_VENV"' EXIT
  python -m venv "$TEMP_VENV"
  "$TEMP_VENV/bin/python" -m pip install --no-cache-dir torch==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cpu
  "$TEMP_VENV/bin/python" -m pip install --no-cache-dir onnx==1.20.1 -r backend/requirements-adoption-speed.txt 'Pillow>=10,<14'
  OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 "$TEMP_VENV/bin/python" backend/provision_render_showcase.py
fi
PYTHONPATH=backend python backend/provision_render_showcase.py --verify-only
