"""QRIS dinamis dari QRIS statis milik merchant (standar EMVCo / QRIS Bank Indonesia).

QRIS statis (tag 01 = "11") tidak membawa nominal. QRIS dinamis memakai tag 01 = "12" dan tag 54 berisi nominal, dengan
CRC16 (tag 63) dihitung ulang. Aplikasi pembayaran lalu menampilkan nominal terkunci dan pembeli tidak bisa mengubahnya.
Tidak ada yang diciptakan di sini: semua data merchant berasal dari QRIS statis yang dipasang pemilik.
"""

import io
import base64
from pathlib import Path

from app.core.config import BASE_DIR, settings


class QrisError(Exception):
    pass


def crc16(data: str) -> str:
    """CRC-16/CCITT-FALSE (poly 0x1021, awal 0xFFFF) atas seluruh isi termasuk "6304"."""
    crc = 0xFFFF
    for b in data.encode("ascii"):
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def parse(payload: str) -> list[tuple[str, str]]:
    items, i = [], 0
    while i < len(payload):
        if i + 4 > len(payload):
            raise QrisError("Isi QRIS terpotong")
        tag, ln = payload[i : i + 2], payload[i + 2 : i + 4]
        if not ln.isdigit():
            raise QrisError("Panjang field QRIS tidak valid")
        end = i + 4 + int(ln)
        if end > len(payload):
            raise QrisError("Isi QRIS terpotong")
        items.append((tag, payload[i + 4 : end]))
        i = end
    return items


def _build(items: list[tuple[str, str]]) -> str:
    body = "".join(f"{t}{len(v):02d}{v}" for t, v in items if t != "63")
    body += "6304"
    return body + crc16(body)


def validate(payload: str) -> list[tuple[str, str]]:
    payload = payload.strip()
    items = parse(payload)
    tags = [t for t, _ in items]
    if tags[:1] != ["00"] or tags[-1:] != ["63"]:
        raise QrisError("Bukan QRIS yang valid")
    if payload[-4:] != crc16(payload[:-4]):
        raise QrisError("CRC QRIS tidak cocok; isi QRIS rusak atau tidak lengkap")
    return items


def merchant_name(payload: str) -> str:
    return dict(parse(payload)).get("59", "")


def make_dynamic(static_payload: str, amount: int) -> str:
    """Nominal bulat rupiah. Tag 54 disisipkan sebelum kode negara (58) sesuai urutan tag EMV."""
    if amount < 1 or amount > 99_999_999:
        raise QrisError("Nominal tidak valid")
    items = validate(static_payload)
    out: list[tuple[str, str]] = []
    inserted = False
    for tag, val in items:
        if tag == "01":
            val = "12"
        if tag == "54":
            continue
        if tag in ("55", "56", "57", "58") and not inserted:
            out.append(("54", str(int(amount))))
            inserted = True
        out.append((tag, val))
    if not inserted:
        raise QrisError("Struktur QRIS tidak dikenal (tidak ada kode negara)")
    return _build(out)


def static_payload() -> str:
    """Isi QRIS statis merchant: env SKRIPSI_QRIS_PAYLOAD, atau berkas teks (default merchant/qris-payload.txt)."""
    if settings.qris_payload.strip():
        return settings.qris_payload.strip()
    path = Path(settings.qris_payload_file) if settings.qris_payload_file else BASE_DIR.parent / "merchant" / "qris-payload.txt"
    if path.is_file():
        return path.read_text(encoding="utf-8").strip()
    raise QrisError("QRIS merchant belum dipasang (isi SKRIPSI_QRIS_PAYLOAD atau merchant/qris-payload.txt)")


def png_data_uri(payload: str) -> str:
    import qrcode

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=3)
    qr.add_data(payload)
    qr.make(fit=True)
    buf = io.BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
