"""Memasukkan data penelitian dari berkas atau foto: hasilnya teks tabel untuk DIPERIKSA pengguna, belum disimpan."""

import csv
import io
import zipfile

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from openpyxl import load_workbook

from app.core.db import get_db
from app.core.deps import auth_required
from app.core.ratelimit import limit_user
from app.models.models import Thesis
from app.services import plans
from app.services import research_data as rd
from app.services.imaging import MAX_IMAGE_BYTES, prepare_image
from app.services.llm import LLMUnavailable, extract_json, vision_chat_ex

router = APIRouter(prefix="/data", tags=["data-intake"])

MAX_SHEET_BYTES = 5 * 1024 * 1024
MAX_ROWS = 300
MAX_COLS = 30

TABLE_PROMPT = (
    "Gambar ini adalah foto atau pindaian sebuah TABEL data penelitian (lembar data, hasil kuesioner, rekap, atau tabel hasil uji).\n"
    "Salin tabel itu ke baris dan kolom apa adanya. Baris pertama = judul kolom.\n"
    "Aturan wajib:\n"
    "1. Salin persis yang tertulis. JANGAN menghitung, membulatkan, mengoreksi, atau melengkapi angka.\n"
    '2. Bila sebuah sel tidak terbaca atau ragu, isi dengan "?" (jangan menebak). Sel yang memang kosong dibiarkan "".\n'
    "3. Abaikan judul tabel, nomor halaman, tanda tangan, dan catatan di luar tabel. Boleh menyebutkannya di \"catatan\".\n"
    "4. Pertahankan koma desimal Indonesia seperti tertulis.\n"
    'Tanggapi HANYA JSON: {"rows":[["kolom1","kolom2"],["nilai","nilai"]],"catatan":""}'
)


def _to_text(rows: list[list[str]]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\n")
    for r in rows:
        w.writerow(r)
    return buf.getvalue().strip()


def _clean_rows(raw_rows) -> list[list[str]]:
    rows = []
    for r in raw_rows[:MAX_ROWS]:
        if isinstance(r, (list, tuple)):
            cells = ["" if c is None else str(c).replace(";", ",").replace("\n", " ").strip()[:120] for c in r[:MAX_COLS]]
            if any(cells):
                rows.append(cells)
    width = max((len(r) for r in rows), default=0)
    return [r + [""] * (width - len(r)) for r in rows]


@router.post("/extract-image")
async def extract_image(file: UploadFile = File(...), thesis_id: str = Form(default=""), user=Depends(auth_required), db: Session = Depends(get_db)):
    """Salin tabel dari foto ke teks tabel (pemisah titik koma). Tidak ada yang dihitung; sel ragu bertanda `?`."""
    limit_user(user.user_id, "data-extract-image", 12, 60)
    thesis = None
    if thesis_id:  # pembacaan di dalam proyek dihitung terhadap kuota foto paketnya
        thesis = db.get(Thesis, thesis_id)
        if not thesis or thesis.user_id != user.user_id:
            raise HTTPException(404, "Proyek skripsi tidak ditemukan")
        plans.check_photo_quota(thesis)
    raw = await file.read(MAX_IMAGE_BYTES + 1)
    image_b64 = prepare_image(raw)  # gambar tidak disimpan
    try:
        text, provider = await vision_chat_ex(TABLE_PROMPT, image_b64)
    except LLMUnavailable as exc:
        raise HTTPException(503, f"Pembacaan gambar gagal: {exc}")
    try:
        parsed = extract_json(text)
    except ValueError:
        raise HTTPException(502, "Jawaban pembaca gambar tidak berbentuk tabel. Coba foto yang lebih jelas atau ketik manual.")
    if thesis is not None:
        plans.count_photo(thesis, db)
    rows = _clean_rows(parsed.get("rows") or [])
    if len(rows) < 2:
        raise HTTPException(422, "Tabel tidak terbaca dari gambar. Pastikan seluruh tabel terlihat utuh, lurus, dan terang.")
    content = _to_text(rows)
    if len(content) > rd.MAX_CONTENT:
        raise HTTPException(413, "Tabel terlalu besar")
    unreadable = sum(1 for r in rows for c in r if c == "?")
    return {"content": content, "rows": len(rows) - 1, "columns": len(rows[0]), "unreadable_cells": unreadable, "catatan": str(parsed.get("catatan") or "")[:300], "provider": provider}


@router.post("/parse-sheet")
async def parse_sheet(file: UploadFile = File(...), user=Depends(auth_required)):
    """Baca lembar pertama berkas Excel (.xlsx) menjadi teks tabel. Rumus dibaca sebagai nilai tersimpan."""
    limit_user(user.user_id, "data-parse-sheet", 20, 60)
    name = (file.filename or "").lower()
    if not name.endswith(".xlsx"):
        raise HTTPException(422, "Format belum didukung. Unggah .xlsx, atau simpan sebagai CSV dari Excel.")
    raw = await file.read(MAX_SHEET_BYTES + 1)
    if len(raw) > MAX_SHEET_BYTES:
        raise HTTPException(413, "Berkas terlalu besar (maksimal 5 MB)")
    try:  # tolak bom arsip: ukuran setelah diekstrak dibatasi
        if sum(i.file_size for i in zipfile.ZipFile(io.BytesIO(raw)).infolist()) > 60 * 1024 * 1024:
            raise HTTPException(413, "Isi berkas Excel terlalu besar setelah diekstrak")
    except zipfile.BadZipFile:
        raise HTTPException(422, "Berkas Excel tidak bisa dibaca. Pastikan bukan berkas rusak atau berkata sandi.")
    try:
        wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        ws = wb.worksheets[0]
        rows = _clean_rows([list(r) for r in ws.iter_rows(values_only=True, max_row=MAX_ROWS + 1)])
        title = ws.title
        wb.close()
    except Exception:
        raise HTTPException(422, "Berkas Excel tidak bisa dibaca. Pastikan bukan berkas rusak atau berkata sandi.")
    if len(rows) < 2:
        raise HTTPException(422, "Lembar pertama tidak berisi tabel (minimal baris judul dan satu baris data)")
    content = _to_text(rows)
    if len(content) > rd.MAX_CONTENT:
        raise HTTPException(413, "Tabel terlalu besar")
    return {"content": content, "rows": len(rows) - 1, "columns": len(rows[0]), "sheet": title, "unreadable_cells": 0}
