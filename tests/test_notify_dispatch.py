from unittest.mock import Mock
from src.integrations.notify import process_webhook_event


def test_process_webhook_event_calls_senders():
    event = { 'payload': {'message': 'liquidity sweep on EURUSD'}, 'liquidity_sweep': True }
    mock_discord = Mock(return_value={'ok': True})
    mock_email = Mock(return_value={'sent': True})
    mock_sms = Mock(return_value={'status': 'ok'})

    res = process_webhook_event(event, send_discord=mock_discord, send_email=mock_email, send_sms=mock_sms)
    assert res['dispatched'] is True
    assert 'discord' in res and 'email' in res and 'sms' in res
    mock_discord.assert_called_once()
    mock_email.assert_called_once()
    mock_sms.assert_called_once()


def test_process_webhook_event_no_dispatch():
    event = { 'payload': {'message': 'routine update'}, 'liquidity_sweep': False }
    mock_discord = Mock()
    res = process_webhook_event(event, send_discord=mock_discord)
    assert res['dispatched'] is False
    assert res['reason'] == 'no_liquidity_sweep'
    mock_discord.assert_not_called()
