"""Helpers to log session records to Google Sheets using gspread.

Provides `log_session_to_sheets(config, entry)` which appends a row to a configured worksheet.
In `dry_run` mode it returns the row that would be appended.
"""
from __future__ import annotations
from typing import Dict, Any, List
import gspread
from oauth2client.service_account import ServiceAccountCredentials


def map_entry_to_row(entry: Dict[str, Any]) -> List[Any]:
    # Example column order: date, sessionName, startTime, screenshotPath, liquidity_sweep, mss_coc, fvg, notes, trade_outcome
    return [
        entry.get('date', ''),
        entry.get('sessionName', ''),
        entry.get('startTime', ''),
        entry.get('screenshotPath', ''),
        str(bool(entry.get('liquidity_sweep', False))),
        entry.get('mss_coc', ''),
        entry.get('fvg', ''),
        entry.get('notes', ''),
        entry.get('trade_outcome', '')
    ]


def log_session_to_sheets(config: Dict[str, Any], entry: Dict[str, Any]) -> Dict[str, Any]:
    dry = bool(config.get('dry_run', True))
    gs_cfg = config.get('google_sheets', {})
    service_json = gs_cfg.get('service_account_json')
    spreadsheet_id = gs_cfg.get('spreadsheet_id')
    worksheet_name = gs_cfg.get('worksheet_name', 'Sheet1')

    row = map_entry_to_row(entry)
    if dry:
        return {'dry_run': True, 'row': row}

    if not service_json or not spreadsheet_id:
        return {'error': 'sheets_config_missing'}

    try:
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(service_json, scope)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(spreadsheet_id)
        worksheet = sheet.worksheet(worksheet_name)
        worksheet.append_row(row)
        return {'ok': True}
    except Exception as e:
        return {'ok': False, 'error': str(e)}
