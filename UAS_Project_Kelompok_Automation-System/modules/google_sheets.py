from pathlib import Path

def sync_to_google_sheets(
    rows: list[tuple],
    spreadsheet_id: str | None,
    creds_path: Path,
    worksheet_name: str = "UAS_Data",
) -> str:
    if not spreadsheet_id or not creds_path.exists():
        return "SKIPPED (credentials.json atau SHEET_ID belum dikonfigurasi)."

    import gspread
    from google.oauth2.service_account import Credentials

    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file(str(creds_path), scopes=scopes)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(spreadsheet_id)

    try:
        ws = sheet.worksheet(worksheet_name)
    except gspread.WorksheetNotFound:
        ws = sheet.add_worksheet(title=worksheet_name, rows=200, cols=10)

    values = [["SKU", "Product Name", "Store", "Price (IDR)", "Fetched At", "URL"]]
    values.extend([[str(c) for c in r] for r in rows])
    ws.clear()
    ws.update("A1", values)
    return f"SYNCED {len(rows)} rows to {worksheet_name}."
