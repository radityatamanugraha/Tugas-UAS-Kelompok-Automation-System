import csv
import re
from pathlib import Path

USD_TO_IDR = 16000


def parse_price_idr(price_raw: str) -> int:
    text = (price_raw or "").strip()
    if not text:
        return 0

    is_usd = "$" in text or "USD" in text.upper()
    cleaned = re.sub(r"[^\d.,]", "", text)
    if not cleaned:
        return 0

    if is_usd:
        cleaned = cleaned.replace(",", "")
        try:
            value = float(cleaned)
        except ValueError:
            return 0
        return int(round(value * USD_TO_IDR))

    digits_only = re.sub(r"[^\d]", "", cleaned)
    return int(digits_only) if digits_only else 0


def clean_and_validate(rows: list[dict]) -> list[dict]:
    cleaned: list[dict] = []
    seen_keys: set[tuple[str, str, str]] = set()

    for row in rows:
        sku = (row.get("sku") or "").strip().upper()
        name = " ".join((row.get("name") or "").split())
        store = (row.get("store") or "").strip()
        url_norm = (row.get("url") or "").strip().lower()
        price_raw = str(row.get("price_raw") or "")
        price = row.get("price")
        if price is None:
            price = parse_price_idr(price_raw)
        else:
            price = int(price)

        if not sku or not name or price <= 0:
            continue

        key = (name.lower(), store.lower(), url_norm)
        if key in seen_keys:
            continue
        seen_keys.add(key)

        cleaned.append({
            "sku": sku,
            "name": name,
            "store": store or "Unknown",
            "price": price,
            "url": (row.get("url") or "").strip(),
            "fetched_at": (row.get("fetched_at") or "").strip(),
        })

    return cleaned


def save_processed_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["sku", "name", "store", "price", "url", "fetched_at"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
