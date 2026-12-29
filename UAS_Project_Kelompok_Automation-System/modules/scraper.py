import csv
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup


DEFAULT_TARGET_URL = "https://webscraper.io/test-sites/e-commerce/static"


def fetch_products(target_url: str | None = None) -> list[dict]:
    url = (target_url or "").strip() or DEFAULT_TARGET_URL
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.select(".thumbnail, .product-wrapper, article.product_pod")
    fetched_at = datetime.now().isoformat(timespec="seconds")
    rows: list[dict] = []

    for idx, card in enumerate(cards, start=1):
        title_el = card.select_one(".title, h4 a, h3 a")
        price_el = card.select_one(".price, .price_color")
        link_el = card.select_one("a[href]")

        name = " ".join(title_el.get_text(" ", strip=True).split()) if title_el else ""
        price_raw = price_el.get_text(" ", strip=True) if price_el else ""
        href = link_el.get("href", "") if link_el else ""
        full_url = urljoin(url, href) if href else url

        if not name or not price_raw:
            continue

        rows.append({
            "sku": f"LIVE-{idx:03d}",
            "name": name,
            "store": url.split("/")[2],
            "price_raw": price_raw,
            "url": full_url,
            "fetched_at": fetched_at,
        })

    if not rows:
        raise RuntimeError(
            f"Berhasil konek ke {url}, tetapi selector tidak menemukan item produk. "
            "Sesuaikan CSS selector dengan struktur HTML halaman target."
        )

    return rows


def save_raw_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["sku", "name", "store", "price_raw", "url", "fetched_at"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
