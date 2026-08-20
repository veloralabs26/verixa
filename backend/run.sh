#!/usr/bin/env bash
# Build and run the VERIXA backend end to end:
#   1. create/activate the venv
#   2. install dependencies
#   3. start uvicorn on port 8000
#
# Ingestion (parse -> chunk -> contextualize -> embed -> index) runs
# automatically on application startup (see app/main.py's lifespan) because
# the in-process TF-IDF/SVD embedder and BM25 vocabulary cannot be persisted
# across processes and must be fit fresh before serving. Startup logs the
# ingestion result before uvicorn opens the port.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

if [ ! -d ".venv" ]; then
  echo "==> Creating virtualenv at .venv"
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> Installing dependencies"
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo "==> Starting VERIXA backend on :8000 (ingestion runs at startup)"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
