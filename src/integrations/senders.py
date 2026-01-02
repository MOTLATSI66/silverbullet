"""Concrete sender implementations for Discord (webhook), Email (SMTP), and SMS (Twilio-style).

Each sender is implemented with a small, testable surface and returns a dict describing the result
so tests can assert without reaching out to the network.
"""
from __future__ import annotations
import requests
import smtplib
from typing import Dict, Any


def send_discord_webhook(payload: Dict[str, Any], webhook_url: str, timeout: int = 5) -> Dict[str, Any]:
    """Send a Discord webhook. `payload` should contain a `content` string field.

    Returns {status_code, ok, reason}
    """
    content = payload.get('content') if isinstance(payload, dict) else str(payload)
    try:
        r = requests.post(webhook_url, json={'content': content}, timeout=timeout)
        return {'status_code': r.status_code, 'ok': r.ok, 'reason': r.text}
    except Exception as e:
        return {'error': str(e)}


def send_email_smtp(payload: Dict[str, Any], smtp_config: Dict[str, Any]) -> Dict[str, Any]:
    """Send an email using SMTP. payload should have 'to', 'subject', 'body'.

    smtp_config: {server, port, username, password, use_tls}
    Returns {sent: bool, info}
    """
    server = smtp_config.get('server')
    port = smtp_config.get('port', 587)
    username = smtp_config.get('username')
    password = smtp_config.get('password')
    use_tls = smtp_config.get('use_tls', True)

    to = payload.get('to')
    subject = payload.get('subject', '')
    body = payload.get('body', '')
    from_addr = smtp_config.get('from', username)

    message = f"From: {from_addr}\nTo: {to}\nSubject: {subject}\n\n{body}"

    try:
        smtp = smtplib.SMTP(server, port, timeout=10)
        if use_tls:
            smtp.starttls()
        if username and password:
            smtp.login(username, password)
        smtp.sendmail(from_addr, [to], message)
        smtp.quit()
        return {'sent': True}
    except Exception as e:
        return {'sent': False, 'error': str(e)}


def send_sms_twilio(payload: Dict[str, Any], twilio_config: Dict[str, Any]) -> Dict[str, Any]:
    """Send an SMS using Twilio-like REST API. This implementation uses requests directly.

    twilio_config: {account_sid, auth_token, from_number}
    payload: {to, body}
    Returns {status_code, ok, response_text}
    """
    sid = twilio_config.get('account_sid')
    token = twilio_config.get('auth_token')
    from_number = twilio_config.get('from_number')
    to = payload.get('to')
    body = payload.get('body')
    if not sid or not token:
        return {'error': 'twilio_config_missing'}

    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    try:
        r = requests.post(url, data={'From': from_number, 'To': to, 'Body': body}, auth=(sid, token), timeout=10)
        return {'status_code': r.status_code, 'ok': r.ok, 'response_text': r.text}
    except Exception as e:
        return {'error': str(e)}
