"""Mode revisi dari foto: baca coretan dosen pada halaman cetak, cocokkan ke naskah, serahkan ke alur revisi yang ada."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.deps import owned_thesis
from app.core.ratelimit import limit_user
from app.models.models import Thesis
from app.services import revision_marks as rm
from app.services.imaging import MAX_IMAGE_BYTES, prepare_image
from app.services.llm import LLMUnavailable, extract_json, vision_chat_ex
from app.services import plans

router = APIRouter(tags=["revision-photo"])


@router.post("/theses/{thesis_id}/revision/read")
async def read_marks(file: UploadFile = File(...), thesis: Thesis = Depends(owned_thesis), db: Session = Depends(get_db)):
    """Baca tanda dosen dari foto dan cocokkan ke naskah. Tidak mengubah naskah; pengguna meninjau lalu memilih tanda yang diterapkan."""
    plans.require(thesis, "photo_revision")
    limit_user(f"{thesis.user_id}:{thesis.thesis_id}", "revision-read", 10, 60)
    raw = await file.read(MAX_IMAGE_BYTES + 1)
    image_b64 = prepare_image(raw)  # gambar tidak disimpan
    try:
        text, provider = await vision_chat_ex(rm.PROMPT, image_b64, max_tokens=3000)
    except LLMUnavailable as exc:
        raise HTTPException(503, f"Pembacaan gambar gagal: {exc}")
    try:
        parsed = extract_json(text)
    except ValueError:
        raise HTTPException(502, "Jawaban pembaca gambar tidak berbentuk daftar tanda. Coba foto yang lebih jelas dan lurus.")
    marks = rm.sanitize(parsed)
    if not marks:
        raise HTTPException(422, "Tidak ada coretan atau catatan yang terbaca. Pastikan halaman terlihat utuh, terang, dan tidak terpotong.")
    sections = [
        {"code": s.section_code, "title": s.section_title, "content": s.content_markdown or ""}
        for s in thesis.sections
        if (s.content_markdown or "").strip()
    ]
    located = rm.locate(marks, sections)
    return {
        "marks": located,
        "catatan": str(parsed.get("catatan") or "")[:300],
        "matched": sum(1 for m in located if m["location"]),
        "provider": provider,
    }
