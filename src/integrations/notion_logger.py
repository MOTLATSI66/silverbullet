"""Helpers to log session records to Notion.

This module provides `log_session_to_notion(config, entry)` which will format the entry
into a Notion database `pages.create` payload. In `dry_run` mode it returns the payload
that *would* be sent. Tests mock the Notion client so no network calls are made.
"""
from __future__ import annotations
from typing import Dict, Any
from notion_client import Client


def map_entry_to_notion_properties(entry: Dict[str, Any]) -> Dict[str, Any]:
    # Map known fields to Notion properties; user can edit to match their DB schema
    props = {
        'Name': {'title': [{'text': {'content': entry.get('sessionName', 'Session')}}]},
        'Date': {'date': {'start': entry.get('date')}},
        'StartTime': {'rich_text': [{'text': {'content': entry.get('startTime', '')}}]},
        'Screenshot': {'rich_text': [{'text': {'content': entry.get('screenshotPath', '')}}]},
        'LiquiditySweep': {'checkbox': bool(entry.get('liquidity_sweep', False))},
        'MSS_COC': {'rich_text': [{'text': {'content': entry.get('mss_coc', '')}}]},
        'FVG': {'rich_text': [{'text': {'content': entry.get('fvg', '')}}]},
        'Notes': {'rich_text': [{'text': {'content': entry.get('notes', '')}}]},
        'TradeOutcome': {'rich_text': [{'text': {'content': entry.get('trade_outcome', '')}}]},
    }
    return props


def log_session_to_notion(config: Dict[str, Any], entry: Dict[str, Any]) -> Dict[str, Any]:
    """Log a session entry to Notion; respects `dry_run` in config.

    config: { notion: { token, database_id }, dry_run }
    entry: dict with session fields (see README for required fields)

    Returns a dict describing the result or the payload in dry_run.
    """
    dry = bool(config.get('dry_run', True))
    notion_cfg = config.get('notion', {})
    database_id = notion_cfg.get('database_id')
    token = notion_cfg.get('token')

    properties = map_entry_to_notion_properties(entry)
    payload = {'parent': {'database_id': database_id}, 'properties': properties}

    if dry:
        return {'dry_run': True, 'payload': payload}

    if not token or not database_id:
        return {'error': 'notion_config_missing'}

    try:
        client = Client(auth=token)
        res = client.pages.create(**payload)
        return {'ok': True, 'response': res}
    except Exception as e:
        return {'ok': False, 'error': str(e)}
