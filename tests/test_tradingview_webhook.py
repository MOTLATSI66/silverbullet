import json
from src.integrations.tradingview_webhook import app, EVENTS_PATH


def test_webhook_detects_liquidity(tmp_path, monkeypatch):
    # ensure fresh events path
    events_file = tmp_path / 'events.json'
    monkeypatch.setattr('src.integrations.tradingview_webhook.EVENTS_PATH', events_file)
    client = app.test_client()
    payload = {'message': 'Found liquidity sweep at H1', 'price': 1.2345}
    res = client.post('/webhook', json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data['liquidity_sweep'] is True
    # verify events file created and contains the payload
    events = json.loads(events_file.read_text(encoding='utf-8'))
    assert len(events) == 1
    assert events[0]['payload']['price'] == 1.2345


def test_webhook_no_liquidity(tmp_path, monkeypatch):
    events_file = tmp_path / 'events2.json'
    monkeypatch.setattr('src.integrations.tradingview_webhook.EVENTS_PATH', events_file)
    client = app.test_client()
    payload = {'message': 'Regular alert', 'price': 1.000}
    res = client.post('/webhook', json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data['liquidity_sweep'] is False
    events = json.loads(events_file.read_text(encoding='utf-8'))
    assert len(events) == 1
    assert events[0]['payload']['price'] == 1.0
