import os
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from modules.scraper import fetch_products, save_raw_csv
from modules.preprocessing import clean_and_validate, save_processed_csv
from modules.database import DatabaseManager
from modules.excel_report import generate_excel_report
from modules.google_sheets import sync_to_google_sheets
from modules.notification import send_price_alerts
from modules.ocr import extract_text_from_images

BASE_DIR = Path(__file__).resolve().parent

def create_backups() -> None:
    backup_dir = BASE_DIR / "backup"
    backup_dir.mkdir(parents=True, exist_ok=True)

    db_src = BASE_DIR / "database" / "project.db"
    db_dst = backup_dir / "database_backup.db"
    if db_src.exists():
        shutil.copy2(db_src, db_dst)

    zip_path = backup_dir / "backup_data.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder in ["data", "output"]:
            target = BASE_DIR / folder
            if target.exists():
                for file in target.rglob("*"):
                    if file.is_file():
                        zf.write(file, file.relative_to(BASE_DIR))

def run_pipeline() -> None:
    load_dotenv(BASE_DIR / ".env")

    # 1. UTS: Scrape & Preprocess
    raw_rows = fetch_products(os.getenv("TARGET_URL"))
    save_raw_csv(raw_rows, BASE_DIR / "data" / "raw_data.csv")

    clean_rows = clean_and_validate(raw_rows)
    save_processed_csv(clean_rows, BASE_DIR / "data" / "processed_data.csv")

    # 2. Chapter 16: SQLite CRUD & JOIN
    db = DatabaseManager(BASE_DIR / "database" / "project.db")
    db.init_db()
    db.upsert_price_records(clean_rows)
    joined_rows = db.get_joined_price_report()

    # 3. Chapter 22: OCR
    ocr_results = extract_text_from_images(
        BASE_DIR / "images",
        BASE_DIR / "output" / "hasil_ocr.txt",
    )
    now_iso = datetime.now().isoformat(timespec="seconds")
    for fname, text in ocr_results:
        db.insert_ocr_record(fname, text, now_iso)

    # 4. Chapter 14: Excel Report
    generate_excel_report(
        joined_rows,
        ocr_results,
        BASE_DIR / "output" / "laporan.xlsx",
    )

    # 5. Chapter 15: Google Sheets Sync
    gs_status = sync_to_google_sheets(
        joined_rows,
        os.getenv("GOOGLE_SHEET_ID"),
        BASE_DIR / "credentials.json",
    )
    print("Google Sheets:", gs_status)

    # 6. Chapter 20: Notifications
    threshold = int(os.getenv("PRICE_ALERT_THRESHOLD", "1000000"))
    alerts = send_price_alerts(
        joined_rows,
        threshold,
        BASE_DIR / "output" / "notification_log.txt",
    )
    for line in alerts:
        print(line)

    # 7. UTS: Backup
    create_backups()
    print("Pipeline UAS selesai. Cek folder output/ dan backup/.")

if __name__ == "__main__":
    run_pipeline()
