"""Olah data uji Teknik Sipil: baca angka dari foto lembar data (hanya membaca), hitung deterministik, simpan ke Bab IV."""

import csv
import io

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import auth_required, owned_thesis
from app.core.ratelimit import limit_user
from app.models.models import ResearchData, Thesis, ThesisTable
from app.routers.research_data import MAX_ITEMS, _drop_tables, _item, _out
from app.routers.stats import MAX_TABLES_PER_THESIS, table_out
from app.services import civil, plans
from app.services.imaging import MAX_IMAGE_BYTES, prepare_image
from app.services.llm import LLMUnavailable, extract_json, vision_chat_ex

router = APIRouter(tags=["civil"])

CELL_MAX = 40


@router.get("/civil/calculators")
def calculators(user=Depends(auth_required)):
    return civil.catalog()


@router.post("/theses/{thesis_id}/civil/extract")
async def extract(kind: str = Form(...), file: UploadFile = File(...), thesis: Thesis = Depends(owned_thesis), db: Session = Depends(get_db)):
    """Salin angka dari foto ke baris tabel untuk DIPERIKSA pengguna. Tidak ada yang dihitung atau disimpan di sini."""
    limit_user(f"{thesis.user_id}:{thesis.thesis_id}", "civil-extract", 12, 60)
    if kind not in civil.CALCULATORS:
        raise HTTPException(422, "Jenis perhitungan tidak dikenal")
    plans.check_photo_quota(thesis)
    raw = await file.read(MAX_IMAGE_BYTES + 1)
    if len(raw) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "Gambar terlalu besar (maksimal 8 MB)")
    image_b64 = prepare_image(raw)  # gambar tidak disimpan di server
    try:
        text, provider = await vision_chat_ex(civil.extraction_prompt(kind), image_b64)
    except LLMUnavailable as exc:
        raise HTTPException(503, f"Pembacaan gambar gagal: {exc}")
    try:
        parsed = extract_json(text)
    except ValueError:
        raise HTTPException(502, "Jawaban pembaca gambar tidak berbentuk tabel. Coba foto yang lebih jelas atau isi manual.")
    plans.count_photo(thesis, db)
    keys = [c[0] for c in civil.CALCULATORS[kind].columns]
    rows = []
    for r in (parsed.get("rows") or [])[: civil.MAX_ROWS]:
        if isinstance(r, dict):
            rows.append({k: str(r.get(k, "") if r.get(k) is not None else "")[:CELL_MAX].strip() for k in keys})
    if not rows:
        raise HTTPException(422, "Tidak ada baris data yang terbaca dari gambar. Pastikan lembar data terlihat utuh dan terang.")
    unreadable = sum(1 for r in rows for v in r.values() if v in ("?", ""))
    return {
        "rows": rows,
        "unit_terbaca": str(parsed.get("unit_terbaca") or "")[:20] or None,
        "catatan": str(parsed.get("catatan") or "")[:300],
        "unreadable_cells": unreadable,
        "provider": provider,
    }


class CalcIn(BaseModel):
    kind: str = Field(max_length=40)
    title: str = Field(min_length=1, max_length=150)
    rows: list[dict[str, str]] = Field(min_length=1, max_length=civil.MAX_ROWS)
    params: dict[str, str] = Field(default_factory=dict)
    data_id: str | None = Field(default=None, max_length=36)


@router.post("/theses/{thesis_id}/civil/calculate")
def calculate(payload: CalcIn, thesis: Thesis = Depends(owned_thesis), db: Session = Depends(get_db)):
    """Hitung dari angka yang sudah dikonfirmasi pengguna, lalu simpan data dan tabel hasil untuk Bab IV."""
    if payload.kind not in civil.CALCULATORS:
        raise HTTPException(422, "Jenis perhitungan tidak dikenal")
    keys = [c[0] for c in civil.CALCULATORS[payload.kind].columns]
    rows = [{k: str(r.get(k, ""))[:CELL_MAX] for k in keys} for r in payload.rows]
    params = {k: str(v)[:CELL_MAX] for k, v in payload.params.items()}
    try:
        result = civil.calculate(payload.kind, rows, params)
    except civil.CivilError as exc:
        raise HTTPException(422, str(exc))

    if payload.data_id:
        d = _item(thesis, payload.data_id, db)
        _drop_tables(db, thesis, d)
        d.title = payload.title.strip()
    else:
        n_data = db.query(ResearchData).filter(ResearchData.thesis_id == thesis.thesis_id).count()
        plans.require_data_quota(thesis, n_data)
        if n_data >= MAX_ITEMS:
            raise HTTPException(422, f"Maksimal {MAX_ITEMS} kumpulan data per proyek")
        d = ResearchData(thesis_id=thesis.thesis_id, title=payload.title.strip(), kind="table", content="")
        db.add(d)
    if db.query(ThesisTable).filter(ThesisTable.thesis_id == thesis.thesis_id).count() + len(result["tables"]) > MAX_TABLES_PER_THESIS:
        raise HTTPException(422, "Jumlah tabel proyek sudah terlalu banyak; hapus tabel yang tidak dipakai")

    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(keys)
    for r in rows:
        w.writerow([r[k] for k in keys])
    d.content = buf.getvalue().strip()
    ids = []
    for t in result["tables"]:
        row = ThesisTable(thesis_id=thesis.thesis_id, title=t["title"][:255], caption=t["title"], columns_json=t["columns"], rows_json=t["rows"], note=t.get("note", ""), chapter_code="4")
        db.add(row)
        db.flush()
        ids.append(row.table_id)
    d.analysis_json = {
        "type": "civil", "kind": payload.kind, "inputs": {"rows": rows, "params": params},
        "tables": result["tables"], "steps": result["steps"], "warnings": result["warnings"], "summary": result["summary"], "table_ids": ids,
    }
    db.commit()
    db.refresh(thesis)
    return {"data": _out(d), "tables": [table_out(t) for t in thesis.tables if t.table_id in ids], **{k: result[k] for k in ("steps", "warnings", "summary")}}
