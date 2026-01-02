from src.integrations.wire_senders import get_senders
from src.integrations import senders as real_senders


def test_get_senders_dry_run():
    cfg = {'dry_run': True, 'discord': {'webhook_url': 'https://x'}, 'email': {}, 'sms': {}}
    d_send, e_send, s_send = get_senders(cfg)

    res1 = d_send({'content': 'x'})
    assert res1.get('dry_run') is True
    res2 = e_send({'to': 'a', 'subject': 'x', 'body': 'b'})
    assert res2.get('dry_run') is True
    res3 = s_send({'to': '+1', 'body': 'hi'})
    assert res3.get('dry_run') is True


def test_get_senders_real_calls(monkeypatch):
    cfg = {'dry_run': False, 'discord': {'webhook_url': 'https://x'}, 'email': {}, 'sms': {}}
    called = {}

    def fake_discord(payload, url, timeout=5):
        called['discord'] = (payload, url)
        return {'status_code': 204, 'ok': True}

    def fake_email(payload, smtp_conf):
        called['email'] = (payload, smtp_conf)
        return {'sent': True}

    def fake_sms(payload, tw_conf):
        called['sms'] = (payload, tw_conf)
        return {'status_code': 201, 'ok': True}

    monkeypatch.setattr(real_senders, 'send_discord_webhook', fake_discord)
    monkeypatch.setattr(real_senders, 'send_email_smtp', fake_email)
    monkeypatch.setattr(real_senders, 'send_sms_twilio', fake_sms)

    d_send, e_send, s_send = get_senders(cfg)
    assert d_send({'content': 'hi'})['status_code'] == 204
    assert e_send({'to': 'a', 'subject': '', 'body': ''})['sent'] is True
    assert s_send({'to': '+1', 'body': 'b'})['status_code'] == 201
    assert 'discord' in called and 'email' in called and 'sms' in called
