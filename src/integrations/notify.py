"""Notify module to convert webhook events into immediate alerts and dispatch via provided senders.

This module focuses on formatting and dispatch logic; real network sending is done by injectable functions
so tests can run without side effects.
"""
from __future__ import annotations
from typing import Callable, Dict, Any, Optional
from datetime import datetime

from .alert_senders import format_discord_message, format_email, format_sms


def process_webhook_event(event: Dict[str, Any],
                          send_discord: Optional[Callable[[Dict[str, Any]], Any]] = None,
                          send_email: Optional[Callable[[Dict[str, Any]], Any]] = None,
                          send_sms: Optional[Callable[[Dict[str, Any]], Any]] = None) -> Dict[str, Any]:
    """Process a webhook event (from TradingView) and dispatch immediate alerts when appropriate.

    Returns a dict summarizing dispatched payloads, e.g., { 'discord': {...}, 'email': {...} }
    """
    payload = event.get('payload', {}) if 'payload' in event else event
    detected = bool(event.get('liquidity_sweep') or payload.get('liquidity_sweep'))
    results: Dict[str, Any] = {'dispatched': False}

    if not detected:
        results['reason'] = 'no_liquidity_sweep'
        return results

    # Compose a brief label and subject
    text = payload.get('message') or payload.get('text') or 'Liquidity sweep detected'
    timestamp = datetime.utcnow().isoformat() + 'Z'
    label = f"Immediate Liquidity Sweep — {text} — {timestamp}"

    # Build messages
    discord_payload = format_discord_message('Silver Bullet — Immediate Alert', timestamp, label, screenshot=None)
    email_payload = format_email('Silver Bullet Immediate Alert', label, to='alerts@example.com')
    sms_payload = format_sms(label, to='+000000000')

    results['dispatched'] = True
    results['discord'] = discord_payload
    results['email'] = email_payload
    results['sms'] = sms_payload

    # Call the sender hooks if provided
    if send_discord:
        results['discord_send_result'] = send_discord(discord_payload)
    if send_email:
        results['email_send_result'] = send_email(email_payload)
    if send_sms:
        results['sms_send_result'] = send_sms(sms_payload)

    return results
