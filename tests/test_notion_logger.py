from src.integrations.notion_logger import map_entry_to_notion_properties, log_session_to_notion


def test_map_entry_to_notion_properties_minimal():
    entry = {'sessionName': 'NY AM Silver Bullet', 'date': '2026-03-09', 'startTime': '16:00'}
    props = map_entry_to_notion_properties(entry)
    assert 'Name' in props and 'Date' in props


def test_log_session_to_notion_dryrun():
    cfg = {'dry_run': True, 'notion': {'token': '', 'database_id': 'abc'}}
    entry = {'sessionName': 'Test', 'date': '2026-03-09'}
    res = log_session_to_notion(cfg, entry)
    assert res['dry_run'] is True
    assert 'payload' in res
