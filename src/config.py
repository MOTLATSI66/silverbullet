"""Simple configuration loader for YAML config and environment overrides.

Loads `config.yml` by default (in project root). If not found, returns sensible defaults
(e.g., dry_run True). Supports overriding via environment variables for sensitive values.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Any
import yaml

DEFAULT_CONFIG = {
    'timezone': 'Africa/Johannesburg',
    'year': 2026,
    'dry_run': True,
    'tradingview': {
        'webhook_secret': '',
        'chart_url_template': 'https://www.tradingview.com/chart/?symbol={symbol}&interval={interval}'
    },
    'discord': {
        'webhook_url': ''
    },
    'email': {
        'smtp_server': '',
        'smtp_port': 587,
        'username': '',
        'password': '',
        'from': ''
    },
    'sms': {
        'twilio_account_sid': '',
        'twilio_auth_token': '',
        'from_number': ''
    },
    'notion': {
        'token': '',
        'database_id': ''
    },
    'google_sheets': {
        'service_account_json': '',
        'spreadsheet_id': '',
        'worksheet_name': 'Sheet1'
    }
}


def load_config(path: str | None = None) -> Dict[str, Any]:
    path = path or os.environ.get('SB_CONFIG', 'config.yml')
    p = Path(path)
    cfg = DEFAULT_CONFIG.copy()
    if p.exists():
        try:
            data = yaml.safe_load(p.read_text(encoding='utf-8')) or {}
            # deep-merge basic sections
            for k, v in data.items():
                if isinstance(v, dict) and k in cfg:
                    cfg[k].update(v)
                else:
                    cfg[k] = v
        except Exception:
            pass
    # Allow env overrides for critical secrets
    if os.environ.get('DISCORD_WEBHOOK'):
        cfg.setdefault('discord', {})['webhook_url'] = os.environ.get('DISCORD_WEBHOOK')
    if os.environ.get('TWILIO_SID'):
        cfg.setdefault('sms', {})['twilio_account_sid'] = os.environ.get('TWILIO_SID')
    if os.environ.get('TWILIO_TOKEN'):
        cfg.setdefault('sms', {})['twilio_auth_token'] = os.environ.get('TWILIO_TOKEN')
    if os.environ.get('SMTP_PASSWORD'):
        cfg.setdefault('email', {})['password'] = os.environ.get('SMTP_PASSWORD')

    # Handle simple boolean env override for dry_run
    dry = os.environ.get('SB_DRY_RUN')
    if dry is not None:
        cfg['dry_run'] = dry.lower() not in ('0', 'false', 'no')

    return cfg
