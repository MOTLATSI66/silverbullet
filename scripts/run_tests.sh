#!/usr/bin/env bash
set -euo pipefail

# Create venv (reuse if exists), activate, install deps and run tests (Linux/macOS)
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
# shellcheck source=/dev/null
. .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
# Install Playwright browsers (best-effort)
python -m playwright install --with-deps || python -m playwright install
# Run test suite
python -m pytest -q

echo "All tests completed."