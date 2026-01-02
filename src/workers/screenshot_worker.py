"""Long-running worker that polls `outputs/screenshots/planner.json` and processes entries.

Behavior:
- Polls `planner.json` every `interval` seconds
- For each unprocessed entry, captures a chart screenshot (using configured capture function or Playwright) or uses placeholder generator
- Annotates the screenshot, saves to `outputs/screenshots/`, and appends a processed record to `outputs/screenshots/processed.json`
- Dispatches notifications via configured senders (Discord/Email/SMS) with screenshot path

The worker is written to be testable: capture and sender functions are injectable and can be mocked.
"""
from __future__ import annotations
import time
import json
from pathlib import Path
from typing import Callable, Dict, Any, Optional, List
from datetime import datetime
from ..capture.screenshot import create_sample_annotated_image, capture_chart_screenshot, annotate_placeholder
from ..config import load_config
from ..integrations.wire_senders import get_senders

PLANNER_PATH = Path('outputs/screenshots/planner.json')
PROCESSED_PATH = Path('outputs/screenshots/processed.json')
OUT_DIR = Path('outputs/screenshots')
OUT_DIR.mkdir(parents=True, exist_ok=True)


def process_one(entry: Dict[str, Any],
                capture_fn: Optional[Callable[..., str]] = None,
                annotate_fn: Optional[Callable[..., str]] = None,
                senders: Optional[Dict[str, Callable[[Dict[str, Any]], Any]]] = None,
                loggers: Optional[Dict[str, Callable[[Dict[str, Any]], Any]]] = None) -> Dict[str, Any]:
    """Process a single planner entry and return a result dict.

    capture_fn(driver, url, out_path) -> out_path
    annotate_fn(img_path, out_path, annotations) -> out_path
    senders: {'discord': fn, 'email': fn, 'sms': fn}
    """
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    base_name = f"capture_{ts}"
    raw_path = str(OUT_DIR / (base_name + '.png'))

    # Use sample annotated image creator if no capture_fn provided
    if capture_fn is None:
        # create blank and annotated sample
        annotated = create_sample_annotated_image(raw_path)
    else:
        # capture_fn is expected to return a path
        annotated = capture_fn(None, entry.get('chart_url', ''), raw_path)
        # If annotate_fn provided, run it to add placeholders
        if annotate_fn:
            annotated = annotate_fn(annotated, annotated.replace('.png', '_annot.png'), entry.get('annotations', []))

    result = {'processed_at': datetime.utcnow().isoformat() + 'Z', 'source': entry.get('source'), 'annotated_path': annotated}

    # Dispatch notifications if senders provided
    if senders:
        payload = {
            'content': f"{entry.get('source')} event — see screenshot",
            'screenshot': annotated
        }
        try:
            result['discord'] = senders.get('discord', lambda x: None)(payload)
            result['email'] = senders.get('email', lambda x: None)({'to': 'alerts@example.com', 'subject': 'Silver Bullet screenshot', 'body': payload['content'] + ' ' + annotated})
            result['sms'] = senders.get('sms', lambda x: None)({'to': '+000', 'body': payload['content']})
        except Exception as e:
            result['send_error'] = str(e)

    # Log to Notion / Google Sheets if loggers provided
    if loggers:
        try:
            result['notion'] = loggers.get('notion', lambda x: None)({
                'sessionName': entry.get('source'),
                'date': entry.get('timestamp'),
                'startTime': entry.get('timestamp'),
                'screenshotPath': annotated,
                'liquidity_sweep': entry.get('payload_summary', {}).get('liquidity_sweep', False),
                'notes': entry.get('payload_summary', {}).get('text', '')
            })
            result['sheets'] = loggers.get('sheets', lambda x: None)({
                'sessionName': entry.get('source'),
                'date': entry.get('timestamp'),
                'startTime': entry.get('timestamp'),
                'screenshotPath': annotated,
                'liquidity_sweep': entry.get('payload_summary', {}).get('liquidity_sweep', False),
                'notes': entry.get('payload_summary', {}).get('text', '')
            })
        except Exception as e:
            result['log_error'] = str(e)

    return result


def load_planner(path: Path = PLANNER_PATH) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except Exception:
        return []


def save_processed(record: Dict[str, Any], path: Path = PROCESSED_PATH):
    try:
        if path.exists():
            arr = json.loads(path.read_text(encoding='utf-8'))
        else:
            arr = []
        arr.append(record)
        path.write_text(json.dumps(arr, indent=2), encoding='utf-8')
    except Exception:
        pass


def mark_processed(planner_path: Path = PLANNER_PATH, processed_indices: List[int] = None):
    # Simple approach: read planner, remove processed entries at listed indices, and write back
    if not planner_path.exists():
        return
    try:
        arr = json.loads(planner_path.read_text(encoding='utf-8'))
        if processed_indices:
            # Build new list with items not in processed_indices
            new = [v for i, v in enumerate(arr) if i not in processed_indices]
            planner_path.write_text(json.dumps(new, indent=2), encoding='utf-8')
    except Exception:
        pass


def run_loop(interval: int = 10):
    cfg = load_config()
    discord_sender, email_sender, sms_sender = get_senders(cfg)
    senders = {'discord': discord_sender, 'email': email_sender, 'sms': sms_sender}

    print(f"Starting screenshot worker with interval {interval}s (dry_run={cfg.get('dry_run')})")
    try:
        while True:
            planner = load_planner()
            if planner:
                processed_indices = []
                for i, entry in enumerate(planner):
                    print(f"Processing planner item {i} from {entry.get('source')}")
                    res = process_one(entry, capture_fn=None, annotate_fn=None, senders=senders)
                    save_processed({'planner_index': i, 'result': res})
                    processed_indices.append(i)
                if processed_indices:
                    mark_processed(processed_indices=processed_indices)
            time.sleep(interval)
    except KeyboardInterrupt:
        print('Stopping worker')


if __name__ == '__main__':
    run_loop()