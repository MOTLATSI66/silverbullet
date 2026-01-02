import json
import pytest
from unittest.mock import Mock

import requests

from src.integrations.senders import send_discord_webhook, send_email_smtp, send_sms_twilio


class DummyResponse:
    def __init__(self, status_code=200, ok=True, text='ok'):
        self.status_code = status_code
        self.ok = ok
        self.text = text


def test_send_discord_webhook(monkeypatch):
    sent = {}

    def fake_post(url, json, timeout):
        sent['url'] = url
        sent['json'] = json
        return DummyResponse(204, True, '')

    monkeypatch.setattr('src.integrations.senders.requests.post', fake_post)
    res = send_discord_webhook({'content': 'test message'}, 'https://discord.test/webhook')
    assert res['status_code'] == 204
    assert res['ok'] is True
    assert sent['json']['content'] == 'test message'


def test_send_email_smtp(monkeypatch):
    class DummySMTP:
        def __init__(self, server, port, timeout=10):
            pass

        def starttls(self):
            pass

        def login(self, u, p):
            pass

        def sendmail(self, from_addr, to_list, message):
            assert 'Subject: Test' in message

        def quit(self):
            pass

    monkeypatch.setattr('src.integrations.senders.smtplib.SMTP', DummySMTP)

    smtp_conf = {'server': 'smtp.test', 'port': 587, 'username': 'u', 'password': 'p', 'use_tls': True, 'from': 'noreply@test'}
    payload = {'to': 'me@test', 'subject': 'Test', 'body': 'Hello'}

    res = send_email_smtp(payload, smtp_conf)
    assert res['sent'] is True


def test_send_sms_twilio(monkeypatch):
    called = {}

    def fake_post(url, data, auth, timeout):
        called['url'] = url
        called['data'] = data
        called['auth'] = auth
        return DummyResponse(201, True, 'created')

    monkeypatch.setattr('src.integrations.senders.requests.post', fake_post)

    tw_conf = {'account_sid': 'AC123', 'auth_token': 'tok', 'from_number': '+1000'}
    payload = {'to': '+1555', 'body': 'hello'}
    res = send_sms_twilio(payload, tw_conf)
    assert res['status_code'] == 201
    assert res['ok'] is True
    assert called['data']['From'] == '+1000'
