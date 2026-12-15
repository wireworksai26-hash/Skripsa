import io
import json

from PIL import Image

from app.services import revision_marks as rm

PARA1 = "Game edukatif berkaitan dengan peningkatan motivasi belajar siswa di kelas. Beberapa studi menunjukkan hasil yang konsisten pada jenjang SMP."
PARA2 = "Rumusan masalah penelitian ini adalah apakah terdapat pengaruh yang signifikan antara game edukatif dan motivasi belajar."
SECTIONS = [{"code": "1.1", "title": "Latar Belakang", "content": PARA1 + "\n\n" + PARA2}]


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (400, 300), (255, 255, 255)).save(buf, "PNG")
    return buf.getvalue()


def test_sanitize_keeps_known_kinds_and_drops_empty_marks():
    marks = rm.sanitize({"marks": [
        {"jenis": "coret", "teks_tercetak_yang_ditandai": "  motivasi   belajar ", "catatan_tulisan_tangan": None},
        {"jenis": "aneh", "teks_tercetak_yang_ditandai": None, "catatan_tulisan_tangan": "Tambah sumber"},
        {"jenis": "coret", "teks_tercetak_yang_ditandai": None, "catatan_tulisan_tangan": None},
        "bukan dict",
    ]})
    assert [m["kind"] for m in marks] == ["coret", "lainnya"]
    assert marks[0]["printed"] == "motivasi belajar" and marks[1]["note"] == "Tambah sumber"


def test_locate_finds_exact_text_with_paragraph_and_never_guesses_weak_matches():
    marks = rm.sanitize({"marks": [
        {"jenis": "garis_bawah", "teks_tercetak_yang_ditandai": "apakah terdapat pengaruh yang signifikan", "catatan_tulisan_tangan": "Rumusan kurang tajam"},
        {"jenis": "coret", "teks_tercetak_yang_ditandai": "kalimat yang sama sekali tidak ada dalam naskah apa pun", "catatan_tulisan_tangan": "hapus"},
        {"jenis": "catatan_umum", "teks_tercetak_yang_ditandai": None, "catatan_tulisan_tangan": "Perbaiki tata bahasa"},
    ]})
    out = rm.locate(marks, SECTIONS)
    assert out[0]["location"]["section_code"] == "1.1" and out[0]["location"]["paragraph"] == 1 and out[0]["location"]["score"] == 1.0
    assert out[1]["location"] is None and out[2]["location"] is None
    assert "Rumusan kurang tajam" in out[0]["feedback"] and "paragraf 2" in out[0]["feedback"]
    assert "Perbaiki tata bahasa" in out[2]["feedback"] and "Catatan umum" in out[2]["feedback"]


def test_locate_tolerates_small_reading_errors():
    marks = rm.sanitize({"marks": [{"jenis": "lingkaran", "teks_tercetak_yang_ditandai": "peningkatan motivasi belajar sisva di kelas", "catatan_tulisan_tangan": "siswa?"}]})
    loc = rm.locate(marks, SECTIONS)[0]["location"]
    assert loc and loc["paragraph"] == 0 and 0.6 <= loc["score"] < 1.0


def test_unreadable_handwriting_is_not_put_in_feedback():
    marks = rm.sanitize({"marks": [{"jenis": "catatan_margin", "teks_tercetak_yang_ditandai": "motivasi belajar siswa di kelas", "catatan_tulisan_tangan": rm.UNREADABLE}]})
    fb = rm.locate(marks, SECTIONS)[0]["feedback"]
    assert rm.UNREADABLE not in fb and "catatan:" not in fb


def test_api_reads_marks_and_requires_ownership(client, auth, monkeypatch):
    h = auth["headers"]
    tid = client.post("/theses", headers=h, json={"topic": "Pengaruh Game Edukatif terhadap Motivasi Belajar Siswa SMP", "variable_x": "Game", "variable_y": "Motivasi", "subject": "Siswa SMP"}).json()["thesis_id"]
    client.post(f"/theses/{tid}/sections/build", headers=h)
    client.patch(f"/theses/{tid}/sections/1.1", headers=h, json={"content_markdown": PARA1 + "\n\n" + PARA2})

    async def fake_vision(prompt, image_b64, mime="image/jpeg", max_tokens=2500):
        assert "JANGAN memperbaiki" in prompt
        return json.dumps({"marks": [{"jenis": "coret", "teks_tercetak_yang_ditandai": "apakah terdapat pengaruh yang signifikan", "catatan_tulisan_tangan": "ganti"}]}), "fake"

    monkeypatch.setattr("app.routers.revision_photo.vision_chat_ex", fake_vision)
    r = client.post(f"/theses/{tid}/revision/read", headers=h, files={"file": ("p.png", _png(), "image/png")})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["matched"] == 1 and j["marks"][0]["location"]["section_code"] == "1.1"
    assert client.post(f"/theses/{tid}/revision/read", files={"file": ("p.png", _png(), "image/png")}).status_code == 401

    async def empty(prompt, image_b64, mime="image/jpeg", max_tokens=2500):
        return json.dumps({"marks": []}), "fake"

    monkeypatch.setattr("app.routers.revision_photo.vision_chat_ex", empty)
    assert client.post(f"/theses/{tid}/revision/read", headers=h, files={"file": ("p.png", _png(), "image/png")}).status_code == 422
