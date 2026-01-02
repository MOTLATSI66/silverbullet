"""End-to-end demo: webhook -> planner -> worker -> capture/annotate -> log (dry-run by default).

This script runs entirely in-process using Flask test client and the worker's `process_one` function.
It demonstrates how a TradingView webhook will be received, how the planner will be populated, and how
the worker will process entries, capture/annotate screenshots (placeholder), and log/notify using dry-run
senders and loggers.

Run:
    python scripts/demo_end_to_end.py

Outputs:
- prints step-by-step progress and resulting processed record
- writes to outputs/webhook_events.json and outputs/screenshots/processed.json
"""
from pathlib import Path
import json
import os
from src.integrations.tradingview_webhook import app
from src.workers.screenshot_worker import load_planner, process_one, save_processed, mark_processed, PLANNER_PATH, PROCESSED_PATH
from src.config import load_config
from src.integrations.wire_senders import get_senders
from src.integrations.notion_logger import log_session_to_notion
from src.integrations.sheets_logger import log_session_to_sheets


def run_demo_once(payload=None):
    # Ensure dry-run
    os.environ['SB_DRY_RUN'] = 'true'
    cfg = load_config()

    if payload is None:
        payload = {'message': 'Demo liquidity sweep encountered', 'price': 1.2345}

    print('Posting payload to webhook (in-process)')
    client = app.test_client()
    res = client.post('/webhook', json=payload)
    print('Webhook response:', res.get_json())

    # read planner and process first entry if present
    planner = load_planner()
    if not planner:
        print('No planner entries found after webhook POST')
        return

    entry = planner[0]
    print('Found planner entry:', entry)

    discord_s, email_s, sms_s = get_senders(cfg)
    senders = {'discord': discord_s, 'email': email_s, 'sms': sms_s}
    loggers = {'notion': lambda e: log_session_to_notion(cfg, e), 'sheets': lambda e: log_session_to_sheets(cfg, e)}

    print('Processing entry (capture/annotate/log in dry-run mode)')
    result = process_one(entry, capture_fn=None, annotate_fn=None, senders=senders, loggers=loggers)

    print('Process result:')
    print(json.dumps(result, indent=2))

    save_processed({'planner_index': 0, 'result': result})
    mark_processed(processed_indices=[0])
    print('Demo complete; processed saved to', PROCESSED_PATH)


if __name__ == '__main__':
    run_demo_once()
