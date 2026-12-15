"""Data sondir dari PDF grafik: baca kurva (tanpa model bahasa), hitung, simpan ke Bab IV. Tidak menyentuh Bab I-III."""

import csv
import io

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import auth_required, owned_thesis
from app.core.ratelimit import limit_user
from app.models.models import ResearchData, Thesis, ThesisTable
from app.routers.research_data import MAX_ITEMS, _drop_tables, _item, _out
from app.routers.stats import MAX_TABLES_PER_THESIS, table_out
from app.services import plans, sondir
from app.services.llm import LLMUnavailable

router = APIRouter(tags=["sondir"])


@router.post("/theses/{thesis_id}/sondir/read")
async def read_pdf(file: UploadFile = File(...), thesis: Thesis = Depends(owned_thesis)):
    """Baca titik sondir dari PDF grafik untuk DIPERIKSA pengguna. Tidak ada yang disimpan; PDF tidak disimpan."""
    limit_user(f"{thesis.user_id}:{thesis.thesis_id}", "sondir-read", 10, 60)
    data = await file.read(sondir.MAX_PDF_BYTES + 1)
    try:
        found = sondir.parse_pdf(data)
    except sondir.SondirError as exc:
        raise HTTPException(422, str(exc))
    out = [s.out() for s in found]
    return {"soundings": out, "warnings": found[0].warnings, "lokasi_pdf": next((s["lokasi"] for s in out if s["lokasi"]), "")}


@router.post("/sondir/read")
async def read_pdf_before_project(file: UploadFile = File(...), user=Depends(auth_required)):
    """Sama dengan pembacaan per proyek, untuk PDF yang diunggah saat proyek belum dibuat. Tidak ada yang disimpan."""
    limit_user(user.user_id, "sondir-read-new", 10, 60)
    data = await file.read(sondir.MAX_PDF_BYTES + 1)
    try:
        found = sondir.parse_pdf(data)
    except sondir.SondirError as exc:
        raise HTTPException(422, str(exc))
    out = [s.out() for s in found]
    return {"soundings": out, "warnings": found[0].warnings, "lokasi_pdf": next((s["lokasi"] for s in out if s["lokasi"]), "")}


@router.post("/theses/{thesis_id}/brief/extract")
async def brief_from_manuscript(thesis: Thesis = Depends(owned_thesis)):
    """Usulan isi kerangka penelitian dari Bab I-III proyek ini. Tidak menyimpan dan tidak mengubah naskah."""
    from app.services.agents.manuscript_facts import extract_brief, manuscript_text

    limit_user(f"{thesis.user_id}:{thesis.thesis_id}", "brief-extract", 6, 60)
    try:
        return await extract_brief(manuscript_text(thesis), thesis.title or "")
    except LLMUnavailable as exc:
        raise HTTPException(503, str(exc))


@router.post("/theses/{thesis_id}/civil/context")
async def from_manuscript(thesis: Thesis = Depends(owned_thesis)):
    """Salin fakta yang tertulis di naskah Bab I-III (lokasi, dimensi tiang, dst.) beserta kutipannya. Naskah tidak diubah."""
    from app.services.agents.manuscript_facts import extract

    limit_user(f"{thesis.user_id}:{thesis.thesis_id}", "civil-context", 6, 60)
    try:
        return await extract(thesis)
    except LLMUnavailable as exc:
        raise HTTPException(503, str(exc))


class SondirPoint(BaseModel):
    no: str = Field(min_length=1, max_length=12)
    tanggal: str = Field(default="", max_length=40)
    lokasi: str = Field(default="", max_length=120)
    kontraktor: str = Field(default="", max_length=120)
    batas_lapisan: list[float] = Field(default_factory=list, max_length=20)
    resolusi: dict = Field(default_factory=dict)
    rows: list[dict] = Field(min_length=3, max_length=400)


class SondirCalcIn(BaseModel):
    title: str = Field(default="Data sondir", min_length=1, max_length=150)
    soundings: list[SondirPoint] = Field(min_length=1, max_length=sondir.MAX_SOUNDINGS)
    params: dict[str, str] = Field(default_factory=dict)
    data_id: str | None = Field(default=None, max_length=36)


@router.post("/theses/{thesis_id}/sondir/calculate")
def calculate(payload: SondirCalcIn, thesis: Thesis = Depends(owned_thesis), db: Session = Depends(get_db)):
    """Hitung dari titik sondir yang sudah dikonfirmasi pengguna, lalu simpan data dan tabel untuk Bab IV."""
    params = {k: str(v)[:40] for k, v in payload.params.items()}
    pts = [p.model_dump() for p in payload.soundings]
    try:
        cleaned = sondir.clean_soundings(pts)
        result = sondir.calculate(cleaned, params).out()
    except sondir.CivilError as exc:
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
        raise HTTPException(422, "Jumlah tabel proyek akan melebihi batas; hapus tabel yang tidak dipakai lebih dulu")

    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";")
    w.writerow(["titik", "kedalaman_m", "qc_kg_cm2", "jhp_kg_cm", "fr_persen"])
    for s in cleaned:
        for r in s["rows"]:
            if abs(r["kedalaman"] - round(r["kedalaman"])) < 1e-6:  # hanya tiap 1 m yang masuk ke isi data; sisanya di analysis_json
                w.writerow([s["no"], r["kedalaman"], r["qc"], r["jhp"], "" if r["fr"] is None else r["fr"]])
    d.content = buf.getvalue().strip()
    ids = []
    for t in result["tables"]:
        row = ThesisTable(thesis_id=thesis.thesis_id, title=t["title"][:255], caption=t["title"], columns_json=t["columns"], rows_json=t["rows"], note=t.get("note", ""), chapter_code="4")
        db.add(row)
        db.flush()
        ids.append(row.table_id)
    d.analysis_json = {
        "type": "civil", "kind": "sondir", "inputs": {"soundings": cleaned, "params": params},
        "tables": result["tables"], "steps": result["steps"], "warnings": result["warnings"], "summary": result["summary"], "table_ids": ids,
    }
    db.commit()
    db.refresh(thesis)
    return {"data": _out(d), "tables": [table_out(t) for t in thesis.tables if t.table_id in ids], **{k: result[k] for k in ("steps", "warnings", "summary")}}
