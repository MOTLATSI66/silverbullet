import subprocess
import sys
from pathlib import Path
import csv
import pandas as pd

PY = sys.executable
SCRIPT = Path(__file__).resolve().parents[1] / "src" / "generate_calendar.py"


def run_generate(year: int, source_tz: str, outpath: Path):
    cmd = [PY, str(SCRIPT), "--year", str(year), "--source-tz", source_tz, "--out", str(outpath), "--format", "csv"]
    subprocess.check_call(cmd)


def read_row_for(session_name: str, date: str, csv_path: Path):
    df = pd.read_csv(csv_path)
    row = df[(df['sessionName'] == session_name) & (df['date'] == date)]
    assert len(row) == 1
    return row.iloc[0]


def test_ny_am_dst_switch_march(tmp_path):
    out = tmp_path / "cal.csv"
    run_generate(2026, "America/New_York", out)

    # Before DST (2026-03-07) => 10:00 America/New_York is EST (UTC-5) => SAST 17:00
    r1 = read_row_for("NY AM Silver Bullet", "2026-03-07", out)
    assert r1['startTime(SAST)'].startswith("2026-03-07T17:00:00")

    # After DST starts (2026-03-09) => 10:00 America/New_York is EDT (UTC-4) => SAST 16:00
    r2 = read_row_for("NY AM Silver Bullet", "2026-03-09", out)
    assert r2['startTime(SAST)'].startswith("2026-03-09T16:00:00")


def test_ny_am_dst_switch_nov(tmp_path):
    out = tmp_path / "cal.csv"
    run_generate(2026, "America/New_York", out)

    # Day before DST ends (2026-10-31) => EDT => 16:00 SAST
    r1 = read_row_for("NY AM Silver Bullet", "2026-10-31", out)
    assert r1['startTime(SAST)'].startswith("2026-10-31T16:00:00")

    # Day DST ends (2026-11-01) => EST => 17:00 SAST
    r2 = read_row_for("NY AM Silver Bullet", "2026-11-01", out)
    assert r2['startTime(SAST)'].startswith("2026-11-01T17:00:00")
