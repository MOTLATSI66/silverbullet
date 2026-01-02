"""Demo script: simulate webhook -> planner -> worker processing (dry run).

This script will:
- Write a sample planner entry into outputs/screenshots/planner.json
- Invoke the worker's process_one once to process it
- Print results

Useful for quick local demos without running the long-running worker.
"""
from pathlib import Path
import json
from src.workers.screenshot_worker import PLANNER_PATH, PROCESSED_PATH, process_one, load_planner, save_processed, mark_processed

# create a sample planner entry
PLANNER_PATH.parent.mkdir(parents=True, exist_ok=True)
entry = {'timestamp': 'demo', 'source': 'demo_webhook', 'payload_summary': {'liquidity_sweep': True, 'text': 'Demo liquidity sweep'}, 'chart_url': ''}
if PLANNER_PATH.exists():
    arr = json.loads(PLANNER_PATH.read_text(encoding='utf-8'))
else:
    arr = []
arr.append(entry)
PLANNER_PATH.write_text(json.dumps(arr, indent=2), encoding='utf-8')

# Process one
pl = load_planner()
if pl:
    res = process_one(pl[0], capture_fn=None, annotate_fn=None, senders=None)
    print('Process result:', res)
    save_processed({'planner_index': 0, 'result': res})
    mark_processed(processed_indices=[0])
    print('Done. Processed saved to', PROCESSED_PATH)
else:
    print('No planner entries found')
