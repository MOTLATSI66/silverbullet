"""Generate a full-year calendar of Silver Bullet sessions in SAST (Africa/Johannesburg).

Creates one entry per session per day (3 sessions/day):
- London Silver Bullet: 10:00–11:00 SAST
- NY AM Silver Bullet: 17:00–18:00 SAST
- NY PM Silver Bullet: 21:00–22:00 SAST

DST handling: sessions are defined in local session time (SAST fixed UTC+2). If you want to base sessions on EST/EDT, modify `session_sources` accordingly.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, time
import pytz
import click
import yaml
from pathlib import Path
import pandas as pd

DEFAULT_TZ = "Africa/Johannesburg"  # SAST
DEFAULT_SOURCE_TZ = None  # If provided, sessions are defined in this tz and converted to target tz

@dataclass
class Session:
    name: str
    start: time
    end: time

# Default sessions are the target SAST times; however, you can supply --source-tz to interpret
# sessions as local times in another timezone (e.g., America/New_York) and convert each date
# to SAST while handling DST transitions correctly.
DEFAULT_SESSIONS = [
    Session("London Silver Bullet", time(10, 0), time(11, 0)),
    Session("NY AM Silver Bullet", time(17, 0), time(18, 0)),
    Session("NY PM Silver Bullet", time(21, 0), time(22, 0)),
]


@click.command()
@click.option("--year", default=None, type=int, help="Year to generate (defaults to current year)")
@click.option("--tz", default=DEFAULT_TZ, type=str, help="Target timezone (IANA name, default SAST)")
@click.option("--source-tz", default=DEFAULT_SOURCE_TZ, type=str, help="Optional: interpret session times in this timezone and convert to target tz (e.g., America/New_York)")
@click.option("--out", default="outputs/calendar.csv", type=click.Path(), help="Output CSV path")
@click.option("--format", "outfmt", default="csv", type=click.Choice(["csv", "json"]), help="Output format")
def main(year: int | None, tz: str, source_tz: str | None, out: str, outfmt: str):
    target_tz = pytz.timezone(tz)
    source_tz_obj = pytz.timezone(source_tz) if source_tz else None

    if year is None:
        year = datetime.now(target_tz).year

    sessions = DEFAULT_SESSIONS

    rows = []
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31)
    date = start_date
    while date.date() <= end_date.date():
        for s in sessions:
            if source_tz_obj:
                # Interpret the session start/end as times in the source timezone on that date
                src_start = source_tz_obj.localize(datetime.combine(date.date(), s.start))
                src_end = source_tz_obj.localize(datetime.combine(date.date(), s.end))
                # Convert to target timezone (SAST) — this will correctly handle DST in source tz
                start_dt = src_start.astimezone(target_tz)
                end_dt = src_end.astimezone(target_tz)
            else:
                # Treat the times as already in target tz
                start_dt = target_tz.localize(datetime.combine(date.date(), s.start))
                end_dt = target_tz.localize(datetime.combine(date.date(), s.end))

            alert_label = "Silver Bullet Session — Mark liquidity, MSS/CHOCH, FVG, and watch for entries"
            screenshot = f"outputs/screenshots/{date.strftime('%Y-%m-%d')}_{s.name.replace(' ', '_')}.png"
            rows.append({
                "date": date.strftime("%Y-%m-%d"),
                "sessionName": s.name,
                "startTime(SAST)": start_dt.isoformat(),
                "endTime(SAST)": end_dt.isoformat(),
                "alertLabel": alert_label,
                "screenshotPath": screenshot,
                "analysisNotes": "",
            })
        date += timedelta(days=1)

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    if outfmt == 'csv':
        df = pd.DataFrame(rows)
        df.to_csv(out, index=False)
    else:
        import json
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(rows, f, indent=2)
    print(f"Calendar generated: {out} (format={outfmt})")


if __name__ == "__main__":
    main()
