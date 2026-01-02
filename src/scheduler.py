"""Scheduler to create alerts configuration and screenshot planner from calendar CSV/JSON.

Features added:
- Configurable pre/at/post alert offsets (minutes)
- CSV and JSON output
- Small helper `generate_alerts_from_row` that can be unit-tested
"""
from __future__ import annotations

import json
import csv
from pathlib import Path
import click
import pandas as pd
from datetime import datetime, timedelta
import pytz
from typing import List, Dict, Any


def generate_alerts_from_row(row: Dict[str, Any], pre_minutes: int, post_minutes: int) -> Dict[str, Any]:
    start = row['startTime(SAST)']
    # parse ISO datetimes (may be timezone-aware)
    start_dt = datetime.fromisoformat(start)
    pre = (start_dt - timedelta(minutes=pre_minutes)).isoformat()
    at = start_dt.isoformat()
    post = (start_dt + timedelta(minutes=post_minutes)).isoformat()

    return {
        "date": row['date'],
        "sessionName": row['sessionName'],
        "alerts": [
            {"time": pre, "label": f"Pre-session ({pre_minutes}m): review liquidity & setup"},
            {"time": at, "label": row['alertLabel']},
            {"time": post, "label": f"Post-start ({post_minutes}m): check for liquidity sweep"}
        ],
        "screenshotPath": row['screenshotPath'],
        "analysisNotes": row.get('analysisNotes', ""),
    }


def load_calendar(path: str) -> pd.DataFrame:
    if path.lower().endswith('.csv'):
        return pd.read_csv(path)
    else:
        return pd.read_json(path)


@click.command()
@click.option("--in", "inpath", required=True, type=click.Path(), help="Input calendar CSV/JSON")
@click.option("--out", "outpath", default="outputs/alerts.json", type=click.Path(), help="Output alerts path (json or csv)")
@click.option("--pre", "pre_minutes", default=10, type=int, help="Minutes before session to send pre-alert")
@click.option("--post", "post_minutes", default=5, type=int, help="Minutes after session to send post-start check")
@click.option("--csv", "out_csv", is_flag=True, default=False, help="Also write a CSV with a single flattened alert per line")
def main(inpath: str, outpath: str, pre_minutes: int, post_minutes: int, out_csv: bool):
    df = load_calendar(inpath)
    alerts = []
    csv_rows = []
    for _, row in df.iterrows():
        alert_obj = generate_alerts_from_row(row, pre_minutes, post_minutes)
        alerts.append(alert_obj)
        for a in alert_obj['alerts']:
            csv_rows.append({
                'date': alert_obj['date'],
                'sessionName': alert_obj['sessionName'],
                'alertTime': a['time'],
                'label': a['label'],
                'screenshotPath': alert_obj['screenshotPath']
            })

    Path(outpath).parent.mkdir(parents=True, exist_ok=True)
    # Choose JSON
    with open(outpath, 'w', encoding='utf-8') as f:
        json.dump(alerts, f, indent=2)

    if out_csv:
        csv_path = Path(outpath).with_suffix('.csv')
        try:
            import pandas as pd
            dfcsv = pd.DataFrame(csv_rows)
            dfcsv.to_csv(csv_path, index=False)
        except Exception:
            # fallback to manual csv write
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['date', 'sessionName', 'alertTime', 'label', 'screenshotPath'])
                writer.writeheader()
                writer.writerows(csv_rows)
        print(f"CSV alerts written: {csv_path}")

    print(f"Alerts config generated: {outpath}")


if __name__ == '__main__':
    main()
