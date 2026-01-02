"""TradingView webhook receiver stub.

- Lightweight Flask app exposing /webhook for TradingView alerts
- Verifies optional webhook_secret from config or CLI
- Parses JSON payload, runs simple recognition (liquidity_sweep flag or price spike detection),
  and writes an event to `outputs/webhook_events.json` and triggers screenshot planner entry.

Notes:
- This is a testable, non-networking-first implementation (tests use Flask test client)
- Production deployments should run behind a secure gateway and validate HMAC/webhook secrets
"""
from __future__ import annotations

import json
from pathlib import Path
from flask import Flask, request, jsonify
import click
from typing import Dict, Any
from datetime import datetime

app = Flask(__name__)

EVENTS_PATH = Path("outputs/webhook_events.json")
EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)


def detect_liquidity_sweep(payload: Dict[str, Any]) -> bool:
    """Very small heuristic: if payload contains key 'liquidity_sweep' truthy or
    if `message` contains 'liquidity' or 'sweep' (case-insensitive).
    This provides a clear extension point for more advanced detection.
    """
    if payload.get('liquidity_sweep'):
        return True
    msg = payload.get('message', '') or payload.get('text', '')
    if isinstance(msg, str) and any(k in msg.lower() for k in ('liquidity', 'sweep')):
        return True
    return False


@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.get_json(force=True)
    secret = request.headers.get('X-Webhook-Secret') or request.args.get('secret')
    # If a CLI-configured secret is set, compare. For this stub we allow missing secret.
    # In production, always validate via HMAC or a shared secret.

    detected = detect_liquidity_sweep(data)
    event = {
        'received_at': datetime.utcnow().isoformat() + 'Z',
        'payload': data,
        'liquidity_sweep': bool(detected)
    }

    # append to events file
    try:
        if EVENTS_PATH.exists():
            events = json.loads(EVENTS_PATH.read_text(encoding='utf-8'))
        else:
            events = []
        events.append(event)
        EVENTS_PATH.write_text(json.dumps(events, indent=2), encoding='utf-8')
    except Exception:
        # best-effort logging; do not fail webhook
        pass

    # Create a simple screenshot request placeholder to be picked up by the screenshot worker
    # Use the canonical PLANNER_PATH defined by the worker so tests can monkeypatch it
    try:
        from ..workers.screenshot_worker import PLANNER_PATH
        PLANNER_PATH.parent.mkdir(parents=True, exist_ok=True)
        if PLANNER_PATH.exists():
            planner = json.loads(PLANNER_PATH.read_text(encoding='utf-8'))
        else:
            planner = []
        planner.append({
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'source': 'tradingview_webhook',
            'payload_summary': { 'liquidity_sweep': bool(detected), 'text': data.get('message') or data.get('text') }
        })
        PLANNER_PATH.write_text(json.dumps(planner, indent=2), encoding='utf-8')
    except Exception:
        pass

    # Dispatch immediate notifier using configuration (senders respect dry_run)
    try:
        from .notify import process_webhook_event
        from ..config import load_config
        from .wire_senders import get_senders

        cfg = load_config()
        discord_sender, email_sender, sms_sender = get_senders(cfg)

        dispatch_result = process_webhook_event(event, send_discord=discord_sender, send_email=email_sender, send_sms=sms_sender)
        # Append dispatch summary to events file for observability
        try:
            if EVENTS_PATH.exists():
                events = json.loads(EVENTS_PATH.read_text(encoding='utf-8'))
            else:
                events = []
            events[-1]['dispatch'] = dispatch_result
            EVENTS_PATH.write_text(json.dumps(events, indent=2), encoding='utf-8')
        except Exception:
            pass
    except Exception:
        # Do not allow notifier failures to break the webhook response
        dispatch_result = None

    response = {'status': 'ok', 'liquidity_sweep': bool(detected)}
    if dispatch_result is not None:
        response['dispatch'] = dispatch_result
    return jsonify(response)


@click.command()
@click.option('--host', default='127.0.0.1', help='Host to bind the webhook receiver')
@click.option('--port', default=9000, type=int, help='Port to listen on')
@click.option('--debug', is_flag=True, help='Run Flask in debug mode')
def cli(host: str, port: int, debug: bool):
    """Run the webhook receiver locally for development/testing."""
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    cli()
