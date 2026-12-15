"""Perhitungan Teknik Sipil: semua angka acuan dihitung tangan, bukan keluaran fungsi itu sendiri."""

import math

import pytest

from app.services import civil


def rows(*triples, keys):
    return [dict(zip(keys, t)) for t in triples]


def test_number_parsing_indonesian_formats():
    assert civil.num("1.250,5") == 1250.5
    assert civil.num("0,83") == 0.83
    assert civil.num(" 12 ") == 12
    for bad in ("", "?", "abc", None):
        with pytest.raises(civil.CivilError):
            civil.num(bad, "x")


def test_kuat_tekan_kubus_dikonversi_dan_karakteristik():
    data = rows(("A", "450", "150"), ("B", "470", "150"), ("C", "430", "150"), keys=["kode", "beban_kn", "dimensi_mm"])
    r = civil.calculate("kuat_tekan_beton", data, {"bentuk": "kubus"})
    # kubus 150 mm: A = 22500 mm2, f'c = 20,000 ; 20,889 ; 19,111 MPa, x0,83 -> 16,6 ; 17,338 ; 15,862
    assert r["summary"]["fcm"] == pytest.approx(16.6, abs=1e-3)
    assert r["summary"]["sd"] == pytest.approx(0.738, abs=1e-3)
    assert r["summary"]["fck"] == pytest.approx(16.6 - 1.64 * 0.738, abs=2e-3)
    assert r["tables"][0]["rows"][0][:4] == ["A", "450,0", "22500", "20,00"]
    assert "Setara silinder (MPa)" in r["tables"][0]["columns"]


def test_kuat_tekan_silinder_tanpa_konversi():
    data = rows(("S1", "400", "150"), ("S2", "400", "150"), keys=["kode", "beban_kn", "dimensi_mm"])
    r = civil.calculate("kuat_tekan_beton", data, {"bentuk": "silinder"})
    area = math.pi / 4 * 150 ** 2  # 17671,46 mm2
    assert r["summary"]["fcm"] == pytest.approx(400000 / area, abs=1e-3)
    assert r["summary"]["sd"] == 0
    assert r["warnings"], "n < 3 harus diperingatkan"


def test_input_tidak_valid_ditolak_dengan_pesan_jelas():
    with pytest.raises(civil.CivilError, match="belum diisi"):
        civil.calculate("kuat_tekan_beton", rows(("A", "?", "150"), ("B", "400", "150"), keys=["kode", "beban_kn", "dimensi_mm"]))
    with pytest.raises(civil.CivilError, match="Minimal"):
        civil.calculate("kuat_tekan_beton", rows(("A", "400", "150"), keys=["kode", "beban_kn", "dimensi_mm"]))
    with pytest.raises(civil.CivilError, match="tidak dikenal"):
        civil.calculate("tak_ada", [])
    with pytest.raises(civil.CivilError, match="kewajaran"):
        civil.calculate("kuat_tekan_beton", rows(("A", "400", "150"), ("B", "400", "150"), keys=["kode", "beban_kn", "dimensi_mm"]), {"bentuk": "kubus", "faktor_konversi": "5"})


def test_analisa_saringan_agregat_halus():
    pairs = [("4,75", "20"), ("2,36", "80"), ("1,18", "150"), ("0,6", "250"), ("0,3", "300"), ("0,15", "150"), ("pan", "50")]
    r = civil.calculate("analisa_saringan", rows(*pairs, keys=["ayakan_mm", "massa_tertahan_g"]), {"massa_awal_g": "1000"})
    t = r["tables"][0]["rows"]
    assert [x[3] for x in t] == ["2,00", "10,00", "25,00", "50,00", "80,00", "95,00", "100,00"]  # tertahan kumulatif
    assert [x[4] for x in t] == ["98,00", "90,00", "75,00", "50,00", "20,00", "5,00", "0,00"]  # lolos
    assert r["summary"]["fm"] == pytest.approx(2.62, abs=1e-6)
    assert r["summary"]["d10"] == pytest.approx(0.15 * 2 ** (1 / 3), abs=1e-3)
    assert r["summary"]["d30"] == pytest.approx(0.3 * 2 ** (1 / 3), abs=1e-3)
    assert r["summary"]["d60"] == pytest.approx(0.6 * (1.18 / 0.6) ** 0.4, abs=1e-3)
    assert r["summary"]["cu"] == pytest.approx(r["summary"]["d60"] / r["summary"]["d10"], abs=1e-2)
    assert not r["warnings"]


def test_analisa_saringan_selisih_massa_dan_ayakan_hilang():
    pairs = [("4,75", "20"), ("2,36", "80"), ("0,6", "250"), ("0,15", "150")]
    r = civil.calculate("analisa_saringan", rows(*pairs, keys=["ayakan_mm", "massa_tertahan_g"]), {"massa_awal_g": "600"})
    joined = " ".join(r["warnings"])
    assert "1%" in joined and "Modulus kehalusan tidak dihitung" in joined and "fm" not in r["summary"]
    with pytest.raises(civil.CivilError, match="dua kali"):
        civil.calculate("analisa_saringan", rows(("2", "5"), ("2", "5"), ("1", "5"), keys=["ayakan_mm", "massa_tertahan_g"]))


def test_kadar_air():
    data = rows(("S1", "20", "70", "60"), ("S2", "20", "80", "65"), keys=["kode", "massa_cawan_g", "massa_basah_g", "massa_kering_g"])
    r = civil.calculate("kadar_air", data)
    assert r["tables"][0]["rows"][0][3] == "25,00"  # (70-60)/(60-20)
    assert r["tables"][0]["rows"][1][3] == "33,33"  # (80-65)/(65-20)
    assert r["summary"]["w_mean"] == pytest.approx((25 + 100 / 3) / 2, abs=1e-3)
    with pytest.raises(civil.CivilError, match="urutan"):
        civil.calculate("kadar_air", rows(("S", "20", "50", "60"), keys=["kode", "massa_cawan_g", "massa_basah_g", "massa_kering_g"]))


def test_atterberg_batas_cair_regresi_log():
    data = rows(("BC", "10", "60"), ("BC", "100", "40"), ("BC", "1000", "20"), ("BP", "", "25"), ("BP", "", "27"), keys=["tes", "pukulan", "kadar_air_pct"])
    r = civil.calculate("atterberg", data)
    # w = 80 - 20 log N  ->  LL(25) = 80 - 20*log10(25) = 52,041
    assert r["summary"]["ll"] == pytest.approx(80 - 20 * math.log10(25), abs=1e-3)
    assert r["summary"]["pl"] == 26
    assert r["summary"]["pi"] == pytest.approx(r["summary"]["ll"] - 26, abs=1e-3)
    assert r["summary"]["r2"] == pytest.approx(1.0, abs=1e-6)
    with pytest.raises(civil.CivilError, match="BC"):
        civil.calculate("atterberg", rows(("XX", "10", "60"), ("BC", "20", "50"), ("BC", "30", "45"), ("BP", "", "20"), keys=["tes", "pukulan", "kadar_air_pct"]))


def test_cbr_kg_dan_interpolasi():
    data = rows(("0,64", "100"), ("2,54", "680,4"), ("5,08", "1020,6"), keys=["penetrasi_mm", "beban"])
    r = civil.calculate("cbr", data, {"satuan_beban": "kg"})
    # 680,4 kg = 1500 lbf -> 50% ; 1020,6 kg = 2250 lbf -> 50%
    assert r["summary"]["cbr_254"] == pytest.approx(50, abs=0.01)
    assert r["summary"]["cbr_508"] == pytest.approx(50, abs=0.01)
    assert not r["warnings"]
    # tanpa pembacaan tepat 2,54: diinterpolasi lurus antara 1,27 dan 3,81 (rata-rata bebannya)
    data2 = rows(("1,27", "400"), ("3,81", "960"), ("5,08", "1020,6"), keys=["penetrasi_mm", "beban"])
    r2 = civil.calculate("cbr", data2, {"satuan_beban": "kg"})
    assert r2["summary"]["cbr_254"] == pytest.approx(680 * 2.2046226 / 3000 * 100, abs=0.05)
    assert "diinterpolasi" in r2["tables"][0]["note"]


def test_cbr_peringatan_bila_cbr_508_lebih_besar():
    data = rows(("2,54", "300"), ("5,08", "1200"), ("7,62", "1500"), keys=["penetrasi_mm", "beban"])
    assert "diulang" in " ".join(civil.calculate("cbr", data)["warnings"])


def test_catalog_dan_prompt_ekstraksi_tidak_meminta_hitungan():
    cat = civil.catalog()
    assert {c["key"] for c in cat} == set(civil.CALCULATORS)
    for key in civil.CALCULATORS:
        prompt = civil.extraction_prompt(key)
        assert "JANGAN menghitung" in prompt and '"?"' in prompt


# ---------- API ----------

import io
import json

from PIL import Image


def _png() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (400, 300), (255, 255, 255)).save(buf, "PNG")
    return buf.getvalue()


def _thesis(client, h, suffix=""):
    return client.post("/theses", headers=h, json={"topic": "Pengaruh Variasi Serat terhadap Kuat Tekan Beton Mutu Normal" + suffix, "method": "KUANTITATIF"}).json()["thesis_id"]


def test_catalog_endpoint_requires_login_and_lists_calculators(client, auth):
    assert client.get("/civil/calculators").status_code == 401
    r = client.get("/civil/calculators", headers=auth["headers"])
    assert r.status_code == 200 and {c["key"] for c in r.json()} == set(civil.CALCULATORS)


def test_extract_returns_rows_for_confirmation_and_marks_unreadable(client, auth, monkeypatch):
    h = auth["headers"]
    tid = _thesis(client, h, " e1")
    seen = {}

    async def fake_vision(prompt, image_b64, mime="image/jpeg", max_tokens=2500):
        seen["prompt"], seen["b64"] = prompt, image_b64
        return json.dumps({"rows": [{"kode": "A", "beban_kn": "450", "dimensi_mm": "150", "ekstra": "x"}, {"kode": "B", "beban_kn": "?", "dimensi_mm": "150"}], "unit_terbaca": "kN", "catatan": "baris B buram"}), "fake"

    monkeypatch.setattr("app.routers.civil.vision_chat_ex", fake_vision)
    r = client.post(f"/theses/{tid}/civil/extract", headers=h, data={"kind": "kuat_tekan_beton"}, files={"file": ("lembar.png", _png(), "image/png")})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["rows"][1]["beban_kn"] == "?" and j["unreadable_cells"] == 1 and "ekstra" not in j["rows"][0]
    assert j["unit_terbaca"] == "kN" and j["provider"] == "fake"
    assert "JANGAN menghitung" in seen["prompt"]
    # tidak ada yang disimpan oleh langkah baca
    assert client.get(f"/theses/{tid}/data", headers=h).json() == []
    assert client.get(f"/theses/{tid}", headers=h).json()["tables"] == []


def test_extract_rejects_non_image_unknown_kind_and_llm_down(client, auth, monkeypatch):
    h = auth["headers"]
    tid = _thesis(client, h, " e2")
    assert client.post(f"/theses/{tid}/civil/extract", headers=h, data={"kind": "kuat_tekan_beton"}, files={"file": ("x.png", b"bukan gambar", "image/png")}).status_code == 422
    assert client.post(f"/theses/{tid}/civil/extract", headers=h, data={"kind": "ngawur"}, files={"file": ("x.png", _png(), "image/png")}).status_code == 422

    async def down(*a, **k):
        from app.services.llm import LLMUnavailable
        raise LLMUnavailable("semua gagal")

    monkeypatch.setattr("app.routers.civil.vision_chat_ex", down)
    r = client.post(f"/theses/{tid}/civil/extract", headers=h, data={"kind": "kuat_tekan_beton"}, files={"file": ("x.png", _png(), "image/png")})
    assert r.status_code == 503 and "gagal" in r.json()["detail"]


def test_calculate_saves_tables_and_recalculate_replaces_them(client, auth):
    h = auth["headers"]
    tid = _thesis(client, h, " c1")
    body = {"kind": "kuat_tekan_beton", "title": "Kuat tekan umur 28 hari", "params": {"bentuk": "silinder"},
            "rows": [{"kode": "S1", "beban_kn": "400", "dimensi_mm": "150"}, {"kode": "S2", "beban_kn": "420", "dimensi_mm": "150"}, {"kode": "S3", "beban_kn": "410", "dimensi_mm": "150"}]}
    r = client.post(f"/theses/{tid}/civil/calculate", headers=h, json=body)
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["summary"]["n"] == 3 and len(j["tables"]) == 2 and j["steps"]
    assert j["data"]["analysis"]["type"] == "civil" and j["data"]["analysis"]["inputs"]["rows"][0]["kode"] == "S1"
    assert len(client.get(f"/theses/{tid}", headers=h).json()["tables"]) == 2
    # hitung ulang dengan data_id mengganti tabel lama, tidak menggandakan
    body2 = {**body, "data_id": j["data"]["data_id"], "rows": body["rows"][:2]}
    r2 = client.post(f"/theses/{tid}/civil/calculate", headers=h, json=body2)
    assert r2.status_code == 200 and r2.json()["summary"]["n"] == 2
    assert len(client.get(f"/theses/{tid}", headers=h).json()["tables"]) == 2
    assert len(client.get(f"/theses/{tid}/data", headers=h).json()) == 1
    # menghapus data membuang tabel hasilnya
    assert client.delete(f"/theses/{tid}/data/{j['data']['data_id']}", headers=h).status_code == 204
    assert client.get(f"/theses/{tid}", headers=h).json()["tables"] == []


def test_calculate_rejects_unconfirmed_cells_and_other_users_thesis(client, auth):
    h = auth["headers"]
    tid = _thesis(client, h, " c2")
    bad = {"kind": "kuat_tekan_beton", "title": "x", "rows": [{"kode": "A", "beban_kn": "?", "dimensi_mm": "150"}, {"kode": "B", "beban_kn": "400", "dimensi_mm": "150"}]}
    r = client.post(f"/theses/{tid}/civil/calculate", headers=h, json=bad)
    assert r.status_code == 422 and "belum diisi" in r.json()["detail"]
    assert client.get(f"/theses/{tid}", headers=h).json()["tables"] == []
    assert client.post(f"/theses/{tid}/civil/calculate", json=bad).status_code == 401


# ---------- jurusan Teknik Sipil ----------

def test_teknik_sipil_discipline_is_stored_without_touching_domain_check(client, auth):
    h = auth["headers"]
    r = client.post("/theses", headers=h, json={"topic": "Pengaruh Abu Sekam Padi terhadap Kuat Tekan Beton K-250", "method": "KUANTITATIF", "domain": "TEKNIK_SIPIL"})
    assert r.status_code in (200, 201), r.text
    tid = r.json()["thesis_id"]
    assert r.json()["domain_category"] == "TEKNIK_SIPIL"
    assert client.get(f"/theses/{tid}", headers=h).json()["domain_category"] == "TEKNIK_SIPIL"
    listed = client.get("/theses", headers=h).json()
    assert any(t["thesis_id"] == tid and t["domain"] == "TEKNIK_SIPIL" for t in listed)
    # jurusan lain tidak terpengaruh
    r2 = client.post("/theses", headers=h, json={"topic": "Pengaruh Sistem Rekomendasi terhadap Hasil Belajar Mahasiswa", "method": "KUANTITATIF", "domain": "INFORMATIKA"})
    assert r2.json()["domain_category"] == "INFORMATIKA"


def test_civil_discipline_guidance_reaches_chapters_three_and_four_only():
    from app.services.disciplines import DISCIPLINES

    g = DISCIPLINES["TEKNIK_SIPIL"]["writer"]
    assert "[DATA: standar pengujian yang dipakai]" in g and "jangan mengarang" in g
    assert "[DATA" in DISCIPLINES["TEKNIK_SIPIL"]["visual"]


# ---------- masukan data: foto tabel dan Excel ----------

def test_extract_table_image_returns_text_for_confirmation(client, auth, monkeypatch):
    async def fake_vision(prompt, image_b64, mime="image/jpeg", max_tokens=2500):
        assert "JANGAN menghitung" in prompt
        return json.dumps({"rows": [["Kelas", "Skor"], ["A", "80"], ["B", "?"], ["B", "7;5"]], "catatan": "baris 3 buram"}), "fake"

    monkeypatch.setattr("app.routers.data_intake.vision_chat_ex", fake_vision)
    r = client.post("/data/extract-image", headers=auth["headers"], files={"file": ("tabel.png", _png(), "image/png")})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["content"].splitlines()[0] == "Kelas;Skor" and j["rows"] == 3 and j["unreadable_cells"] == 1
    assert "B;7,5" in j["content"], "titik koma di dalam sel diganti agar kolom tidak bergeser"
    assert client.post("/data/extract-image", files={"file": ("t.png", _png(), "image/png")}).status_code == 401


def test_extract_table_image_rejects_empty_result(client, auth, monkeypatch):
    async def fake_vision(prompt, image_b64, mime="image/jpeg", max_tokens=2500):
        return json.dumps({"rows": [["hanya judul"]]}), "fake"

    monkeypatch.setattr("app.routers.data_intake.vision_chat_ex", fake_vision)
    r = client.post("/data/extract-image", headers=auth["headers"], files={"file": ("tabel.png", _png(), "image/png")})
    assert r.status_code == 422


def test_parse_xlsx_first_sheet(client, auth):
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.append(["Kelas", "Skor", "Motivasi"])
    ws.append(["A", 80, 4.5])
    ws.append(["B", 70, 3.5])
    buf = io.BytesIO()
    wb.save(buf)
    r = client.post("/data/parse-sheet", headers=auth["headers"], files={"file": ("data.xlsx", buf.getvalue(), "application/octet-stream")})
    assert r.status_code == 200, r.text
    assert r.json()["content"].splitlines() == ["Kelas;Skor;Motivasi", "A;80;4.5", "B;70;3.5"]
    bad = client.post("/data/parse-sheet", headers=auth["headers"], files={"file": ("data.xlsx", b"bukan zip", "application/octet-stream")})
    assert bad.status_code == 422
    assert client.post("/data/parse-sheet", headers=auth["headers"], files={"file": ("data.xls", b"x", "application/octet-stream")}).status_code == 422
