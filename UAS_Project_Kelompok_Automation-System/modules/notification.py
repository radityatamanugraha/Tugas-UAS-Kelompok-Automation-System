from datetime import datetime
from pathlib import Path
import os
import smtplib
from email.message import EmailMessage

def send_price_alerts(
    rows: list[tuple],
    threshold_idr: int,
    log_path: Path,
) -> list[str]:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    alerts = [r for r in rows if r[3] >= threshold_idr]
    timestamp = datetime.now().isoformat(timespec="seconds")
    lines: list[str] = []

    if not alerts:
        lines.append(f"[{timestamp}] Tidak ada produk dengan harga >= Rp {threshold_idr:,}.")
    else:
        for sku, name, store, price, _, _ in alerts:
            msg = f"[{timestamp}] ALERT: {sku} - {name} di {store} bernilai Rp {price:,} (>= Rp {threshold_idr:,})"
            lines.append(msg)

        smtp_host = os.getenv("SMTP_HOST")
        smtp_user = os.getenv("SMTP_USER")
        smtp_pass = os.getenv("SMTP_PASS")
        smtp_to = os.getenv("ALERT_EMAIL_TO")

        if smtp_host and smtp_user and smtp_pass and smtp_to:
            email = EmailMessage()
            email["Subject"] = "Automation Systems - Price Alert"
            email["From"] = smtp_user
            email["To"] = smtp_to
            email.set_content("\n".join(lines))
            with smtplib.SMTP(smtp_host, int(os.getenv("SMTP_PORT", "587"))) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(email)
            lines.append(f"[{timestamp}] Email notifikasi terkirim ke {smtp_to}.")

    with log_path.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return lines
