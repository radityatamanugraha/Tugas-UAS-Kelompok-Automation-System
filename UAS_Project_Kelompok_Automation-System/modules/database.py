import sqlite3
from contextlib import closing
from pathlib import Path

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    url TEXT
);

CREATE TABLE IF NOT EXISTS price_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    store TEXT NOT NULL,
    price INTEGER NOT NULL,
    fetched_at TEXT NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ocr_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    extracted_text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class DatabaseManager:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_db(self) -> None:
        with closing(self.connect()) as conn:
            with conn:
                conn.executescript(SCHEMA_SQL)

    def upsert_price_records(self, rows: list[dict]) -> None:
        with closing(self.connect()) as conn:
            with conn:
                for r in rows:
                    conn.execute(
                        """
                        INSERT INTO products (sku, name, url)
                        VALUES (?, ?, ?)
                        ON CONFLICT(sku) DO UPDATE SET
                            name = excluded.name,
                            url = excluded.url
                        """,
                        (r["sku"], r["name"], r["url"]),
                    )
                    cur = conn.execute("SELECT id FROM products WHERE sku = ?", (r["sku"],))
                    product_id = cur.fetchone()[0]
                    conn.execute(
                        """
                        INSERT INTO price_logs (product_id, store, price, fetched_at)
                        VALUES (?, ?, ?, ?)
                        """,
                        (product_id, r["store"], r["price"], r["fetched_at"]),
                    )

    def insert_ocr_record(self, filename: str, text: str, created_at: str) -> None:
        with closing(self.connect()) as conn:
            with conn:
                conn.execute(
                    "INSERT INTO ocr_records (filename, extracted_text, created_at) VALUES (?, ?, ?)",
                    (filename, text, created_at),
                )

    def get_joined_price_report(self) -> list[tuple]:
        with closing(self.connect()) as conn:
            cur = conn.execute(
                """
                SELECT
                    p.sku,
                    p.name,
                    pl.store,
                    pl.price,
                    pl.fetched_at,
                    p.url
                FROM price_logs pl
                JOIN products p ON p.id = pl.product_id
                ORDER BY pl.fetched_at DESC, p.sku ASC
                """
            )
            return cur.fetchall()

    def update_product_name(self, sku: str, new_name: str) -> int:
        with closing(self.connect()) as conn:
            with conn:
                cur = conn.execute("UPDATE products SET name = ? WHERE sku = ?", (new_name, sku))
                return cur.rowcount

    def delete_price_log(self, log_id: int) -> int:
        with closing(self.connect()) as conn:
            with conn:
                cur = conn.execute("DELETE FROM price_logs WHERE id = ?", (log_id,))
                return cur.rowcount
