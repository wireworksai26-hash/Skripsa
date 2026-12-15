"""Menyiapkan gambar unggahan (foto lembar data, tabel, coretan) sebelum dikirim ke model berpenglihatan."""

import base64
import io

from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_SIDE = 1800  # cukup untuk membaca tulisan pada lembar A4; lebih besar hanya memperlambat model


def prepare_image(data: bytes) -> str:
    """Putar sesuai EXIF, kecilkan, simpan ulang sebagai JPEG (membuang metadata seperti lokasi). Kembalikan base64."""
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "Gambar terlalu besar (maksimal 8 MB)")
    try:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img)
        img.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(422, "File bukan gambar yang bisa dibaca (gunakan JPG, PNG, atau WebP)")
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88)
    return base64.b64encode(buf.getvalue()).decode()
