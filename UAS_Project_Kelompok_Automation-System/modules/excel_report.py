from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

def generate_excel_report(rows: list[tuple], ocr_rows: list[tuple[str, str]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    ws_data = wb.active
    ws_data.title = "Price_Report"
    headers = ["SKU", "Product Name", "Store", "Price (IDR)", "Fetched At", "URL"]
    ws_data.append(headers)

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in ws_data[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = header_fill

    for r in rows:
        ws_data.append(list(r))

    ws_summary = wb.create_sheet("Summary")
    ws_summary.append(["Metric", "Value"])
    prices = [r[3] for r in rows if isinstance(r[3], (int, float))]
    ws_summary.append(["Total Records", len(rows)])
    ws_summary.append(["Average Price (IDR)", round(sum(prices) / len(prices), 2) if prices else 0])
    ws_summary.append(["Min Price (IDR)", min(prices) if prices else 0])
    ws_summary.append(["Max Price (IDR)", max(prices) if prices else 0])

    ws_ocr = wb.create_sheet("OCR_Results")
    ws_ocr.append(["Filename", "Extracted Text"])
    for fname, text in ocr_rows:
        ws_ocr.append([fname, text])

    for ws in wb.worksheets:
        for col in ws.columns:
            max_len = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 55)

    wb.save(output_path)
