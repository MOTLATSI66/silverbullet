from src.integrations.sheets_logger import map_entry_to_row, log_session_to_sheets


def test_map_entry_to_row():
    entry = {'date': '2026-03-09', 'sessionName': 'NY AM', 'startTime': '16:00', 'screenshotPath': 'out.png', 'liquidity_sweep': True}
    row = map_entry_to_row(entry)
    assert row[0] == '2026-03-09'
    assert row[4] == 'True'


def test_log_session_to_sheets_dryrun():
    cfg = {'dry_run': True, 'google_sheets': {'service_account_json': 'x', 'spreadsheet_id': 'y'}}
    entry = {'date': '2026-03-09', 'sessionName': 'NY AM'}
    res = log_session_to_sheets(cfg, entry)
    assert res['dry_run'] is True
    assert isinstance(res['row'], list)
