# Product Price Monitoring System (UAS Automation Systems)

## Ringkasan Sistem
Sistem otomasi berbasis Python untuk memantau harga produk secara end-to-end:
1. **Scraping (`modules/scraper.py`)**: Mengambil data produk dari URL target (dengan fallback data sampel agar aman saat offline).
2. **Preprocessing (`modules/preprocessing.py`)**: Membersihkan format harga Rupiah, memvalidasi field wajib, dan menghapus duplikasi `(sku, store)`.
3. **Database Relasional (`modules/database.py`)**: Menyimpan data ke SQLite (`database/project.db`) pada tabel `products`, `price_logs`, dan `ocr_records`, lalu menyajikannya dengan `JOIN`.
4. **OCR (`modules/ocr.py`)**: Mengekstrak teks dari gambar di `images/` ke `output/hasil_ocr.txt` (dengan fallback simulasi jika Tesseract belum terpasang).
5. **Laporan Excel (`modules/excel_report.py`)**: Membuat `output/laporan.xlsx` multi-sheet (`Price_Report`, `Summary`, `OCR_Results`).
6. **Google Sheets Sync (`modules/google_sheets.py`)**: Sinkronisasi opsional via `gspread` (otomatis `SKIPPED` jika `credentials.json` / `GOOGLE_SHEET_ID` belum ada).
7. **Notifikasi (`modules/notification.py`)**: Mencatat alert harga ke `output/notification_log.txt` dan mendukung SMTP opsional.
8. **Backup (`main.py`)**: Menyalin `database/project.db` ke `backup/database_backup.db` dan mengarsipkan `data/` + `output/` ke `backup/backup_data.zip`.

## Cara Menjalankan
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
