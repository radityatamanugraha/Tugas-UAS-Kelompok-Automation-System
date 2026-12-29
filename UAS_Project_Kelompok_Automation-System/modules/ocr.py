from datetime import datetime
from pathlib import Path
from PIL import Image

def extract_text_from_images(images_dir: Path, output_txt: Path) -> list[tuple[str, str]]:
    images_dir.mkdir(parents=True, exist_ok=True)
    output_txt.parent.mkdir(parents=True, exist_ok=True)

    image_files = sorted(
        p for p in images_dir.iterdir()
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
    )

    results: list[tuple[str, str]] = []
    try:
        import pytesseract
        tesseract_available = True
    except Exception:
        tesseract_available = False

    for img_path in image_files:
        text = ""
        if tesseract_available:
            try:
                text = pytesseract.image_to_string(Image.open(img_path)).strip()
            except Exception as exc:
                text = f"[OCR Fallback - {exc}]"
        if not text:
            text = f"[Simulated OCR] Dokumen/label {img_path.name} siap diproses."
        results.append((img_path.name, text))

    if not results:
        results.append(("sample_01.png", "[Simulated OCR] Belum ada gambar di folder images/."))

    timestamp = datetime.now().isoformat(timespec="seconds")
    with output_txt.open("w", encoding="utf-8") as f:
        for fname, text in results:
            f.write(f"=== {fname} ({timestamp}) ===\n{text}\n\n")

    return results
