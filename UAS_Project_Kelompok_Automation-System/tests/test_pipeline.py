import tempfile
import unittest
from pathlib import Path

from modules.database import DatabaseManager
from modules.excel_report import generate_excel_report
from modules.preprocessing import clean_and_validate, parse_price_idr


class PipelineTestCase(unittest.TestCase):
    def test_parse_price_idr(self) -> None:
        self.assertEqual(parse_price_idr("Rp 1.850.000"), 1850000)
        self.assertEqual(parse_price_idr("invalid"), 0)

    def test_clean_and_validate_deduplicates(self) -> None:
        rows = [
            {"sku": "kb-001", "name": "Keyboard", "store": "TokoA", "price_raw": "Rp 650.000", "url": "", "fetched_at": "2026-12-28T10:00:00"},
            {"sku": "KB-001", "name": "Keyboard", "store": "TokoA", "price_raw": "Rp 650.000", "url": "", "fetched_at": "2026-12-28T10:00:00"},
            {"sku": "BAD", "name": "Invalid", "store": "TokoA", "price_raw": "Rp 0", "url": "", "fetched_at": "2026-12-28T10:00:00"},
        ]
        cleaned = clean_and_validate(rows)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned[0]["sku"], "KB-001")
        self.assertEqual(cleaned[0]["price"], 650000)

    def test_database_and_excel_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            db = DatabaseManager(tmp_path / "test.db")
            db.init_db()
            db.upsert_price_records([
                {"sku": "MN-003", "name": "Monitor", "store": "TokoA", "price": 1850000, "url": "https://example.local", "fetched_at": "2026-12-28T10:00:00"}
            ])
            joined = db.get_joined_price_report()
            self.assertEqual(len(joined), 1)

            excel_path = tmp_path / "laporan.xlsx"
            generate_excel_report(joined, [("sample.png", "Teks OCR")], excel_path)
            self.assertTrue(excel_path.exists())


if __name__ == "__main__":
    unittest.main()
