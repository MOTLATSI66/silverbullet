"""Wire sender functions using configuration.

Provides `get_senders(config)` which returns (send_discord, send_email, send_sms).
If `config['dry_run']` is True, the returned functions will not perform network calls and
will instead return diagnostic dictionaries for safe testing and local runs.
"""
from __future__ import annotations
from typing import Callable, Dict, Any, Tuple
from . import senders


def get_senders(config: Dict[str, Any]) -> Tuple[Callable[[Dict[str, Any]], Dict[str, Any]],
                                                  Callable[[Dict[str, Any]], Dict[str, Any]],
                                                  Callable[[Dict[str, Any]], Dict[str, Any]]]:
    dry = bool(config.get('dry_run', True))

    def _discord_sender(payload: Dict[str, Any]) -> Dict[str, Any]:
        if dry:
            return {'dry_run': True, 'payload': payload}
        url = config.get('discord', {}).get('webhook_url')
        if not url:
            return {'error': 'discord_webhook_not_configured'}
        return senders.send_discord_webhook(payload, url)

    def _email_sender(payload: Dict[str, Any]) -> Dict[str, Any]:
        if dry:
            return {'dry_run': True, 'payload': payload}
        smtp_conf = {
            'server': config.get('email', {}).get('smtp_server'),
            'port': config.get('email', {}).get('smtp_port', 587),
            'username': config.get('email', {}).get('username'),
            'password': config.get('email', {}).get('password'),
            'use_tls': True,
            'from': config.get('email', {}).get('from')
        }
        return senders.send_email_smtp(payload, smtp_conf)

    def _sms_sender(payload: Dict[str, Any]) -> Dict[str, Any]:
        if dry:
            return {'dry_run': True, 'payload': payload}
        tw_conf = {
            'account_sid': config.get('sms', {}).get('twilio_account_sid'),
            'auth_token': config.get('sms', {}).get('twilio_auth_token'),
            'from_number': config.get('sms', {}).get('from_number')
        }
        return senders.send_sms_twilio(payload, tw_conf)

    return _discord_sender, _email_sender, _sms_sender
