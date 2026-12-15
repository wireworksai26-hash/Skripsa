"""Data sondir dari PDF grafik dan isian dari naskah. Angka acuan dihitung tangan."""

import io
import json
import math
from pathlib import Path

import pytest

from app.services import sondir
from app.services.agents import manuscript_facts as mf

PDF = Path(__file__).resolve().parents[2] / "data_ex" / "02. Sondir PT. Mekko-Stratigrafi.pdf"
needs_pdf = pytest.mark.skipif(not PDF.exists(), reason="PDF contoh tidak ada")


def point(no="1", zmax=10, qc=10.0, jhp_per_m=50.0):
    rows = [{"kedalaman": i * 0.5, "qc": qc, "jhp": jhp_per_m * i * 0.5, "fr": 5.0} for i in range(int(zmax * 2) + 1)]
    return {"no": no, "tanggal": "20 Desember 2024", "lokasi": "Lokasi A", "batas_lapisan": [0, 4, 10], "resolusi": {"qc_kg_cm2": 0.6, "jhp_kg_cm": 6.0}, "rows": rows}


# ---------- hitung ----------

def test_pile_capacity_matches_hand_calculation():
    r = sondir.calculate([point()], {"bentuk": "bulat", "dimensi_cm": "40", "kedalaman_tiang": "8"})
    cap = r.tables[-1]
    ap, k = math.pi * 40 ** 2 / 4, math.pi * 40
    qp = 10.0 * ap * 0.00980665          # qc seragam 10 -> rata-rata 10
    qs = (50.0 * 8) * k * 0.00980665     # JHP di 8 m = 400
    row = cap["rows"][0]
    f = lambda t: float(t.replace(",", "."))
    assert f(row[4]) == pytest.approx(qp, abs=0.06) and f(row[5]) == pytest.approx(qs, abs=0.06)
    assert f(row[6]) == pytest.approx(qp + qs, abs=0.1)
    assert f(row[7]) == pytest.approx(qp / 3 + qs / 5, abs=0.1)


def test_pile_square_and_tip_average_window():
    p = point()
    for r in p["rows"]:  # qc naik: 2 di atas 5 m, 30 di bawahnya
        r["qc"] = 2.0 if r["kedalaman"] < 5 else 30.0
    r = sondir.calculate([p], {"bentuk": "persegi", "dimensi_cm": "30", "kedalaman_tiang": "5"})
    # jendela 8D=2,4 m ke atas dan 4D=1,2 m ke bawah dari 5 m: 2,6..6,2 m
    pts = [x["qc"] for x in p["rows"] if 2.6 - 1e-9 <= x["kedalaman"] <= 6.2 + 1e-9]
    assert float(r.tables[-1]["rows"][0][2].replace(",", ".")) == pytest.approx(sum(pts) / len(pts), abs=0.06)


def test_no_pile_geometry_means_no_capacity_table_and_nothing_invented():
    r = sondir.calculate([point()], {})
    assert not any("Daya dukung" in t["title"] for t in r.tables)
    assert any("belum diisi" in s for s in r.steps)
    assert any("kurva" in w for w in r.warnings)


def test_depth_beyond_sondir_is_skipped_not_extrapolated():
    r = sondir.calculate([point(zmax=10), point(no="2", zmax=5)], {"bentuk": "bulat", "dimensi_cm": "30", "kedalaman_tiang": "8"})
    rows = r.tables[-1]["rows"]
    assert [x[0] for x in rows] == ["1"] and any("melebihi" in w for w in r.warnings)
    with pytest.raises(sondir.SondirError):
        sondir.calculate([point(zmax=5)], {"bentuk": "bulat", "dimensi_cm": "30", "kedalaman_tiang": "8"})


def test_validation_rejects_bad_input():
    bad = point(); bad["rows"][3]["qc"] = "abc"
    for payload, params in [([], {}), ([bad], {}), ([point(), point()], {}),
                            ([point()], {"bentuk": "segitiga", "dimensi_cm": "30", "kedalaman_tiang": "5"}),
                            ([point()], {"bentuk": "bulat", "dimensi_cm": "30"}),
                            ([point()], {"bentuk": "bulat", "dimensi_cm": "5", "kedalaman_tiang": "5"})]:
        with pytest.raises(sondir.SondirError):
            sondir.calculate(payload, params)
    desc = point(); desc["rows"][2]["kedalaman"] = 0.1
    with pytest.raises(sondir.SondirError):
        sondir.calculate([desc], {})


def test_layer_table_uses_marker_boundaries():
    r = sondir.calculate([point()], {})
    lay = next(t for t in r.tables if t["title"].startswith("Rata-rata qc tiap lapisan"))
    assert [x[1] for x in lay["rows"]] == ["0,0 - 4,0", "4,0 - 10,0"] and lay["rows"][0][3] == "10,0"


# ---------- baca PDF ----------

def test_pdf_without_vector_curves_is_refused_not_guessed():
    from reportlab.pdfgen import canvas

    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(100, 700, "GRAFIK SONDIR scan")
    c.save()
    with pytest.raises(sondir.SondirError) as e:
        sondir.parse_pdf(buf.getvalue())
    assert "vektor" in str(e.value)
    with pytest.raises(sondir.SondirError):
        sondir.parse_pdf(b"bukan pdf")


@needs_pdf
def test_real_pdf_reads_eight_points_and_matches_authors_layer_means():
    found = sondir.parse_pdf(PDF.read_bytes())
    assert [s.no for s in found] == [str(i) for i in range(1, 9)]
    assert all("Mekko" in s.lokasi and s.tanggal.endswith("Desember 2024") for s in found)
    assert all(len(s.rows) == 106 and s.rows[-1]["kedalaman"] == 21.0 for s in found)
    # JHP kumulatif tidak turun
    assert all(b["jhp"] >= a["jhp"] for s in found for a, b in zip(s.rows, s.rows[1:]))
    # rata-rata qc per lapisan dari kurva cocok dengan garis penanda buatan penyusun grafik; selisih terbesar yang teramati 1,6 kg/cm2 (lapisan dangkal)
    checked = 0
    for s in found:
        b = [max(0, round(x)) for x in s.batas_lapisan]
        for (lo, hi), m in zip(zip(b, b[1:]), s.qc_penanda):
            if m:
                v = [r["qc"] for r in s.rows if lo <= r["kedalaman"] <= hi]
                assert abs(sum(v) / len(v) - m) <= max(2.0, 0.12 * m), (s.no, lo, hi)
                checked += 1
    assert checked >= 12


# ---------- naskah ----------

TEXT = (
    "[Bab 1 - Latar Belakang]\nPenelitian dilakukan di WP PT. Mekko Metal Minning. Tiang pancang yang dikaji berbentuk "
    "bulat dengan diameter 40 cm dan panjang 12 meter.\n\n[Bab 3 - Metode]\nPengujian sondir mengikuti SNI 2827:2008."
)


def test_manuscript_facts_require_verbatim_quotes_and_matching_numbers():
    fields = {
        "lokasi": {"nilai": "WP PT. Mekko Metal Minning", "kutipan": "dilakukan di WP PT. Mekko Metal Minning", "bab": "1"},
        "dimensi_cm": {"nilai": "40", "kutipan": "bulat dengan diameter 40 cm", "bab": "1"},
        "bentuk_tiang": {"nilai": "Bulat", "kutipan": "berbentuk bulat dengan diameter 40 cm", "bab": "1"},
        "kedalaman_tiang": {"nilai": "15", "kutipan": "panjang 12 meter", "bab": "1"},      # angka tidak ada di kutipan
        "beban_rencana_kn": {"nilai": "500", "kutipan": "beban rencana 500 kN", "bab": "1"},  # kutipan karangan
        "standar_uji": {"nilai": "SNI 2827:2008", "kutipan": "mengikuti SNI 2827:2008", "bab": "3"},
        "warna": {"nilai": "x", "kutipan": "dilakukan di", "bab": "1"},                       # kolom tak dikenal
    }
    ok, dropped = mf.verify(fields, TEXT)
    assert set(ok) == {"lokasi", "dimensi_cm", "bentuk_tiang", "standar_uji"} and ok["bentuk_tiang"]["nilai"] == "bulat"
    assert len(dropped) == 2


# ---------- API ----------

def _thesis(client, h, with_text=True):
    tid = client.post("/theses", headers=h, json={"topic": "Analisis Daya Dukung Tiang Pancang Berdasarkan Data Sondir", "method": "KUANTITATIF", "domain": "TEKNIK_SIPIL"}).json()["thesis_id"]
    if with_text:
        client.post(f"/theses/{tid}/sections/build", headers=h)
        client.patch(f"/theses/{tid}/sections/1.1", headers=h, json={"content_markdown": TEXT.split("\n\n[Bab 3")[0].split("\n", 1)[1] + " " + "Kata pengisi " * 30})
    return tid


def _fresh(client, tag):
    r = client.post("/auth/register", json={"full_name": "Uji Sondir", "email": f"sondir-{tag}@test.id", "password": "rahasia123", "major_name": "Teknik Sipil", "campus_name": "Kampus Uji"})
    assert r.status_code in (200, 201), r.text
    return {"Authorization": f"Bearer {r.json()['token']}"} if "token" in r.json() else r.json()["headers"]


def test_calculate_saves_tables_and_leaves_chapters_one_to_three_untouched(client, auth):
    h = auth["headers"]
    tid = _thesis(client, h)
    before = {s["section_code"]: s.get("content_markdown") for s in client.get(f"/theses/{tid}/sections", headers=h).json()}
    r = client.post(f"/theses/{tid}/sondir/calculate", headers=h, json={"title": "Sondir lokasi A", "soundings": [point("1"), point("2")], "params": {"bentuk": "bulat", "dimensi_cm": "40", "kedalaman_tiang": "6;8"}})
    assert r.status_code == 200, r.text
    j = r.json()
    assert len(j["tables"]) >= 5 and any("Daya dukung" in t["title"] for t in j["tables"])
    after = {s["section_code"]: s.get("content_markdown") for s in client.get(f"/theses/{tid}/sections", headers=h).json()}
    assert before == after
    from app.core.db import SessionLocal
    from app.models.models import Thesis
    from app.services.agents.context import results_data

    with SessionLocal() as db:
        text = results_data(db.get(Thesis, tid))
    assert "Daya dukung tiang tunggal" in text and "dibaca dari kurva" in text
    bad = client.post(f"/theses/{tid}/sondir/calculate", headers=h, json={"soundings": [point("1")], "params": {"bentuk": "bulat", "dimensi_cm": "40"}})
    assert bad.status_code == 422


@needs_pdf
def test_read_pdf_endpoint_returns_preview_and_saves_nothing(client, auth):
    h = auth["headers"]
    tid = _thesis(client, h, with_text=False)
    r = client.post(f"/theses/{tid}/sondir/read", headers=h, files={"file": ("s.pdf", PDF.read_bytes(), "application/pdf")})
    assert r.status_code == 200, r.text
    j = r.json()
    assert len(j["soundings"]) == 8 and "Mekko" in j["lokasi_pdf"]
    assert client.get(f"/theses/{tid}/data", headers=h).json() == []
    assert client.post(f"/theses/{tid}/sondir/read", files={"file": ("s.pdf", b"x", "application/pdf")}).status_code == 401
    assert client.post(f"/theses/{tid}/sondir/read", headers=h, files={"file": ("s.pdf", b"bukan pdf", "application/pdf")}).status_code == 422


def test_context_endpoint_returns_only_verified_facts(client, auth, monkeypatch):
    h = auth["headers"]
    tid = _thesis(client, h)

    async def fake_llm(messages, tier="fast", temperature=0.0, max_tokens=1500):
        assert "dilarang menebak" in messages[0]["content"].lower() or "Dilarang menebak" in messages[0]["content"]
        return json.dumps({"fields": {
            "dimensi_cm": {"nilai": "40", "kutipan": "bulat dengan diameter 40 cm", "bab": "1"},
            "beban_rencana_kn": {"nilai": "500", "kutipan": "beban rencana 500 kN", "bab": "1"}}}), "fake"

    monkeypatch.setattr(mf, "llm_chat_ex", fake_llm)
    r = client.post(f"/theses/{tid}/civil/context", headers=h)
    assert r.status_code == 200, r.text
    j = r.json()
    assert list(j["fields"]) == ["dimensi_cm"] and len(j["dibuang"]) == 1
    empty = _thesis(client, h, with_text=False)
    assert client.post(f"/theses/{empty}/civil/context", headers=h).status_code == 503


# ---------- kerangka dari naskah (sebelum dan sesudah proyek dibuat) ----------

BRIEF_TEXT = (
    "Judul: Pengaruh Game Edukatif terhadap Motivasi Belajar Siswa SMP Zainul Falah.\n\n"
    "Latar belakang. Banyak siswa kehilangan minat belajar karena metode ceramah yang monoton. "
    "Penelitian ini memakai Self-Determination Theory dari Deci dan Ryan. Metode yang dipakai adalah kuantitatif eksperimen semu. " * 3
)


def _fake_brief(monkeypatch):
    async def fake_llm(messages, tier="fast", temperature=0.0, max_tokens=1500):
        return json.dumps({"fields": {
            "judul": {"nilai": "Pengaruh Game Edukatif terhadap Motivasi Belajar Siswa SMP Zainul Falah", "kutipan": "Pengaruh Game Edukatif terhadap Motivasi Belajar Siswa SMP Zainul Falah", "bab": "sampul"},
            "teori": {"nilai": "Self-Determination Theory (Deci dan Ryan)", "kutipan": "memakai Self-Determination Theory dari Deci dan Ryan", "bab": "1"},
            "jenis_metode": {"nilai": "kuantitatif", "kutipan": "Metode yang dipakai adalah kuantitatif eksperimen semu", "bab": "1"},
            "fenomena": {"nilai": "Siswa kehilangan minat karena ceramah", "kutipan": "siswa kehilangan minat karena ceramah yang membosankan", "bab": "1"},  # kutipan karangan
        }}), "fake"

    monkeypatch.setattr(mf, "llm_chat_ex", fake_llm)


def test_extract_brief_from_uploaded_text_keeps_only_verified_fields(client, auth, monkeypatch):
    _fake_brief(monkeypatch)
    r = client.post("/import/extract-brief", headers=auth["headers"], json={"text": BRIEF_TEXT})
    assert r.status_code == 200, r.text
    j = r.json()
    assert set(j["fields"]) == {"judul", "teori", "jenis_metode"} and j["fields"]["jenis_metode"]["nilai"] == "KUANTITATIF"
    assert len(j["dibuang"]) == 1
    assert client.post("/import/extract-brief", json={"text": BRIEF_TEXT}).status_code == 401
    assert client.post("/import/extract-brief", headers=auth["headers"], json={"text": "pendek"}).status_code == 422


def test_brief_extract_for_existing_project_does_not_save_or_touch_sections(client, auth, monkeypatch):
    _fake_brief(monkeypatch)
    h = auth["headers"]
    tid = _thesis(client, h)
    client.patch(f"/theses/{tid}/sections/1.1", headers=h, json={"content_markdown": BRIEF_TEXT})
    before = client.get(f"/theses/{tid}/sections", headers=h).json()
    r = client.post(f"/theses/{tid}/brief/extract", headers=h)
    assert r.status_code == 200, r.text
    assert "teori" in r.json()["fields"]
    assert client.get(f"/theses/{tid}/sections", headers=h).json() == before
    assert not (client.get(f"/theses/{tid}", headers=h).json().get("brief") or {}).get("theory")


@needs_pdf
def test_read_pdf_before_project_exists(client, auth):
    r = client.post("/sondir/read", headers=auth["headers"], files={"file": ("s.pdf", PDF.read_bytes(), "application/pdf")})
    assert r.status_code == 200 and len(r.json()["soundings"]) == 8
    assert client.post("/sondir/read", files={"file": ("s.pdf", b"x", "application/pdf")}).status_code == 401
