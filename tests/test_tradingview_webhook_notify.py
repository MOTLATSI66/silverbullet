import json
from src.integrations.tradingview_webhook import app
from src.config import load_config


def test_webhook_dispatch_dryrun(tmp_path, monkeypatch):
    # Ensure config returns dry_run True
    monkeypatch.setattr('src.integrations.tradingview_webhook.load_config', lambda: {'dry_run': True, 'discord': {}, 'email': {}, 'sms': {}})
    events_file = tmp_path / 'events.json'
    # monkeypatch Events path used in module
    monkeypatch.setattr('src.integrations.tradingview_webhook.EVENTS_PATH', events_file)

    client = app.test_client()
    payload = {'message': 'Liquidity sweep now', 'price': 1.2}
    res = client.post('/webhook', json=payload)
    assert res.status_code == 200
    data = res.get_json()
    assert data['liquidity_sweep'] is True
    # event file should have dispatch summary with dry_run True
    evts = json.loads(events_file.read_text(encoding='utf-8'))
    assert 'dispatch' in evts[-1]
    assert evts[-1]['dispatch']['dispatched'] is True
    # dispatch should indicate dry_run for senders
    assert evts[-1]['dispatch']['discord']['dry_run'] is True


def test_webhook_dispatch_real(monkeypatch, tmp_path):
    # Force dry_run False and monkeypatch real senders to capture calls
    monkeypatch.setattr('src.integrations.tradingview_webhook.load_config', lambda: {'dry_run': False, 'discord': {'webhook_url': 'https://x'}, 'email': {}, 'sms': {}})
    events_file = tmp_path / 'events2.json'
    monkeypatch.setattr('src.integrations.tradingview_webhook.EVENTS_PATH', events_file)

    called = {}

    def fake_discord(payload, url, timeout=5):
        called['discord'] = (payload, url)
        return {'status_code': 204, 'ok': True}

    # Patch senders at their module
    monkeypatch.setattr('src.integrations.wire_senders.senders.send_discord_webhook', fake_discord)

    client = app.test_client()
    payload = {'message': 'Liquidity sweep now', 'price': 1.2}
    res = client.post('/webhook', json=payload)
    assert res.status_code == 200
    evts = json.loads(events_file.read_text(encoding='utf-8'))
    assert 'dispatch' in evts[-1]
    assert evts[-1]['dispatch']['dispatched'] is True
    # ensure fake was called
    assert 'discord' in called
