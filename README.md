# Silver Bullet Calendar + Alerts Automation

[![CI](https://github.com/<your-org>/<your-repo>/actions/workflows/ci.yml/badge.svg)](https://github.com/<your-org>/<your-repo>/actions/workflows/ci.yml)

This project generates a full-year calendar of "Silver Bullet" trading sessions (three daily sessions), creates alerts, automates chart screenshots and annotations, and provides integration stubs for TradingView, Notion, Google Sheets, Discord, Email/SMS and backtesting examples.

Features
- 12-month calendar generator (three sessions per day) in SAST (UTC+2) with DST handling for US timezones
- Exports: CSV / JSON / Google Sheets
- Screenshot automation and example annotated charts
- Integration stubs and templates for TradingView alerts and Notion/Sheets logging
- Backtesting examples that download historical data for EURUSD, GBPUSD, XAUUSD, indices

Quick start
1. Create a Python 3.10+ venv and install requirements:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell
pip install -r requirements.txt
```

2. Copy `config.yml.example` to `config.yml` and fill API keys
3. Generate the calendar for the current year:

```bash
python -m src.generate_calendar --year 2026 --out outputs/calendar.csv
```

---

## Local testing & CI (recommended) ✅

Use these steps to run the full test suite and demo locally. The project uses Playwright for browser captures in CI.

Linux / macOS (bash):

```bash
# Run the helper script which creates a venv, installs deps and Playwright, then runs pytest
chmod +x scripts/run_tests.sh
./scripts/run_tests.sh
```

Windows PowerShell:

```powershell
# Run the helper PS script (it will create the venv and install deps)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.
./scripts/run_tests.ps1
```

Key commands (manual):
- Create & activate venv: `python -m venv .venv` then `.\.venv\Scripts\Activate.ps1` (PowerShell) or `source .venv/bin/activate` (bash)
- Install deps: `pip install -r requirements.txt`
- Install Playwright browsers (required for Playwright tests): `python -m playwright install --with-deps` (Linux/macOS) or `python -m playwright install` (Windows)
- Run tests: `python -m pytest -q`
- Run end-to-end demo (dry-run): `python scripts/demo_end_to_end.py`

Troubleshooting:
- "Python was not found" → install Python (3.10+) and ensure `py` or `python` is on PATH.
- Playwright failures on Linux CI → ensure system libs are installed (`python -m playwright install --with-deps`).
- If tests fail due to networked integrations, confirm `config.yml` has `dry_run: true` (default).

CI (GitHub Actions): push to your repo and review the Actions tab. The workflow runs tests, a Playwright capture job, and the demo script on push/PR to `main`.

---

## Run tests inside Docker (reproducible environment) 🐳

A Docker image is provided to run the test suite and demos with Playwright browsers preinstalled.

Build and run (Linux/macOS):

```bash
# Build image and run tests (also mounts ./outputs to collect artifacts)
make docker-test
# or
./scripts/docker_run_tests.sh
```

Notes:
- The container is based on Playwright's Python image which includes the browsers required for Playwright tests.
- The `outputs/` directory is mounted from the host so artifacts (e.g., screenshots, processed.json) persist after the container finishes.

---

4. Run scheduler to produce alerts config and screenshots planner:

```bash
python -m src.scheduler --in outputs/calendar.csv --out outputs/alerts.json
```

5. Run the TradingView webhook receiver locally for testing (receives webhook POSTs and writes planner entries):

```bash
python -m src.integrations.tradingview_webhook --host 127.0.0.1 --port 9000
# Example webhook POST (curl)
curl -X POST http://127.0.0.1:9000/webhook -H 'Content-Type: application/json' -d '{"message": "Liquidity sweep observed on EURUSD"}'
```

6. Generate sample annotated screenshots (uses Pillow-based placeholder; Playwright is recommended for browser captures):

```bash
python -c "from src.capture.screenshot import create_sample_annotated_image; print(create_sample_annotated_image('outputs/screenshots/sample_annotated.png'))"
```

7. Example: Run webhook -> notifier flow locally

```bash
# start webhook receiver
python -m src.integrations.tradingview_webhook --port 9000 &
# POST a payload that indicates a liquidity sweep
curl -X POST http://127.0.0.1:9000/webhook -H 'Content-Type: application/json' -d '{"message": "Liquidity sweep observed on EURUSD"}'
# outputs/webhook_events.json will contain both the event and the notifier dispatch summary
```

11. Logging to Notion and Google Sheets

- Configure `config.yml` with your Notion token and `database_id` and/or Google Service Account JSON and `spreadsheet_id`.
- Example Notion usage (dry-run by default):

```python
from src.integrations.notion_logger import log_session_to_notion
from src.config import load_config
cfg = load_config()  # set dry_run=false to send for real
entry = {'sessionName':'NY AM', 'date':'2026-03-09','startTime':'16:00','screenshotPath':'/outputs/screenshots/xxx.png','liquidity_sweep':True}
print(log_session_to_notion(cfg, entry))
```

- Example Google Sheets usage (dry-run by default):

```python
from src.integrations.sheets_logger import log_session_to_sheets
from src.config import load_config
cfg = load_config()
print(log_session_to_sheets(cfg, entry))
```

12. Example: webhook -> worker -> logging flow (demo)

```bash
# Create a planner entry (or POST a webhook)
python scripts/demo_webhook_flow.py
# Process via worker (single processing loop via demo script)
python scripts/demo_webhook_flow.py
# Uploaded logs will appear in Notion / Google Sheets if configured and dry_run=false
```

13. Example: senders are testable (the library provides `senders` module) — see `src/integrations/senders.py` for concrete implementations.

See the README sections for more details on integrations and examples.
