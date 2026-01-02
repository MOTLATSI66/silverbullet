import json
from pathlib import Path
from datetime import datetime, timezone, timedelta
import csv
import pandas as pd
from click.testing import CliRunner

from src.scheduler import generate_alerts_from_row, main as scheduler_main


def make_row(date: str, session_name: str, start_iso: str, screenshot: str = "outputs/screenshots/sample.png"):
    return {
        'date': date,
        'sessionName': session_name,
        'startTime(SAST)': start_iso,
        'endTime(SAST)': '',
        'alertLabel': 'Silver Bullet Session — Mark liquidity, MSS/CHOCH, FVG, and watch for entries',
        'screenshotPath': screenshot,
        'analysisNotes': ''
    }


def test_generate_alerts_from_row_offsets():
    row = make_row('2026-03-09', 'NY AM Silver Bullet', '2026-03-09T16:00:00+02:00')
    out = generate_alerts_from_row(row, pre_minutes=15, post_minutes=3)
    assert out['date'] == '2026-03-09'
    alerts = out['alerts']
    assert len(alerts) == 3
    assert alerts[0]['label'].startswith('Pre-session (15m)')
    # check times are offset correctly
    pre_dt = datetime.fromisoformat(alerts[0]['time'])
    at_dt = datetime.fromisoformat(alerts[1]['time'])
    post_dt = datetime.fromisoformat(alerts[2]['time'])
    assert (at_dt - pre_dt).total_seconds() == 15 * 60
    assert (post_dt - at_dt).total_seconds() == 3 * 60


def test_scheduler_cli_writes_outputs(tmp_path):
    # create a small calendar csv
    in_csv = tmp_path / 'input_calendar.csv'
    rows = [
        make_row('2026-03-09', 'NY AM Silver Bullet', '2026-03-09T16:00:00+02:00'),
        make_row('2026-03-10', 'London Silver Bullet', '2026-03-10T10:00:00+02:00'),
    ]
    # write CSV
    with open(in_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    out_json = tmp_path / 'alerts.json'

    runner = CliRunner()
    res = runner.invoke(scheduler_main, ['--in', str(in_csv), '--out', str(out_json), '--pre', '10', '--post', '5', '--csv'])
    assert res.exit_code == 0
    assert out_json.exists()
    data = json.loads(out_json.read_text(encoding='utf-8'))
    assert isinstance(data, list)
    # check CSV was written
    csv_out = out_json.with_suffix('.csv')
    assert csv_out.exists()
    df = pd.read_csv(csv_out)
    assert 'alertTime' in df.columns
    assert len(df) >= 3  # at least pre/at/post for first row
