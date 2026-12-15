import io
import json

import pytest
from PIL import Image

from app.core.config import settings
from app.services import plans, qris

STATIC = qris._build([
    ("00", "01"), ("01", "11"),
    ("26", "0014COM.EXAMPLE.WWW0118936009999900000001"),
    ("52", "8999"), ("53", "360"), ("58", "ID"), ("59", "Toko Uji"), ("60", "JAKARTA"), ("61", "10110"),
])


@pytest.fixture(autouse=True)
def billing_on(monkeypatch):
    monkeypatch.setattr(settings, "billing_enforced", True)
    monkeypatch.setattr(settings, "qris_payload", STATIC)
    monkeypatch.setattr(settings, "qris_expect_name", "")
    monkeypatch.setattr(settings, "promo_until", "2020-01-01")  # harga normal kecuali tes promo
    yield


def _user(client, tag):
    r = client.post("/auth/register", json={"full_name": "Pembeli " + tag, "email": f"bayar-{tag}@test.id", "password": "rahasia123", "major_name": "Teknik Sipil", "campus_name": "Universitas Uji"})
    assert r.status_code in (200, 201), r.text
    return {"headers": {"Authorization": f"Bearer {r.json()['access_token']}"}}


def _png(color=(255, 255, 255)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (300, 200), color).save(buf, "PNG")
    return buf.getvalue()


# ---------- QRIS dinamis ----------

def test_static_payload_is_valid_and_dynamic_adds_locked_amount():
    assert qris.validate(STATIC)
    dyn = qris.make_dynamic(STATIC, 50037)
    items = dict(qris.parse(dyn))
    assert items["01"] == "12" and items["54"] == "50037" and items["59"] == "Toko Uji"
    assert dyn[-4:] == qris.crc16(dyn[:-4])
    tags = [t for t, _ in qris.parse(dyn)]
    assert tags.index("54") < tags.index("58"), "tag 54 harus sebelum kode negara"
    with pytest.raises(qris.QrisError):
        qris.validate(dyn[:-4] + "0000")
    with pytest.raises(qris.QrisError):
        qris.make_dynamic(STATIC, 0)


def test_qr_image_decodes_back_to_payload():
    import base64

    import cv2
    import numpy as np

    dyn = qris.make_dynamic(STATIC, 40012)
    data = base64.b64decode(qris.png_data_uri(dyn).split(",", 1)[1])
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    assert cv2.QRCodeDetector().detectAndDecode(img)[0] == dyn


def test_price_rules():
    assert plans.price_for("BASIC", "FREE", False) == 50_000
    assert plans.price_for("PREMIUM", "FREE", False) == 99_000
    assert plans.price_for("PREMIUM", "BASIC", False) == 49_000
    assert plans.price_for("BASIC", "FREE", True) == 40_000
    assert plans.price_for("PREMIUM", "BASIC", True) == 39_000
    assert max(plans.PRICE.values()) == 99_000


# ---------- alur bayar ----------

def _thesis(client, h, n=""):
    r = client.post("/theses", headers=h, json={"topic": "Pengaruh Variasi Serat terhadap Kuat Tekan Beton Mutu Normal" + n, "method": "KUANTITATIF"})
    assert r.status_code == 201, r.text
    return r.json()["thesis_id"]


def _vision(result):
    async def fake(prompt, image_b64, mime="image/jpeg", max_tokens=2500):
        assert "BUKTI PEMBAYARAN" in prompt
        return json.dumps(result), "fake"

    return fake


def test_free_plan_locks_paid_features_and_one_free_project(client):
    h = _user(client, "g1")["headers"]
    tid = _thesis(client, h, " gate1")
    assert client.get(f"/theses/{tid}/billing", headers=h).json()["plan"] == "FREE"
    for path in ("review", "pipeline/run", "slides/plan", "share"):
        r = client.post(f"/theses/{tid}/{path}", headers=h, json={})
        assert r.status_code == 402, (path, r.text)
        assert "Menu Paket" in r.text or "menu Paket" in r.text
    assert client.post(f"/theses/{tid}/charts", headers=h, json={"type": "bar", "title": "x", "series": [{"label": "a", "value": 1}]}).status_code == 402
    # satu proyek gratis per pengguna
    r = client.post("/theses", headers=h, json={"topic": "Pengaruh Variasi Serat terhadap Kuat Tekan Beton Mutu Normal lagi", "method": "KUANTITATIF"})
    assert r.status_code == 402
    # kuota data: satu set boleh, set kedua ditolak
    assert client.post(f"/theses/{tid}/data", headers=h, json={"title": "a", "kind": "table", "content": "x;y\n1;2\n3;4"}).status_code == 201
    r = client.post(f"/theses/{tid}/data", headers=h, json={"title": "b", "kind": "table", "content": "x;y\n1;2\n3;4"})
    assert r.status_code == 402 and "Basic" in r.text
    # draf: Gratis hanya 1.1 dan 1.2
    for code in ("3.1", "2.1"):
        assert client.post(f"/theses/{tid}/sections/{code}/generate", headers=h).status_code == 402


def test_checkout_proof_activates_plan_and_unlocks(client, monkeypatch):
    h = _user(client, "p1")["headers"]
    tid = _thesis(client, h, " pay1")
    co = client.post(f"/theses/{tid}/billing/checkout", headers=h, json={"plan": "basic"})
    assert co.status_code == 201, co.text
    c = co.json()
    assert c["base_amount"] == 50_000 and 50_001 <= c["amount"] <= 50_099 and c["promo"] is False
    assert c["qr_png"].startswith("data:image/png;base64,") and c["merchant"] == "Toko Uji"
    assert client.post(f"/theses/{tid}/billing/checkout", headers=h, json={"plan": "gold"}).status_code == 422

    # bukti dengan nominal salah ditolak, paket tetap Gratis
    monkeypatch.setattr("app.routers.billing.vision_chat_ex", _vision({"bukti_pembayaran": True, "nominal_rupiah": 50000, "berhasil": True, "nama_merchant": "Toko Uji"}))
    r = client.post(f"/billing/{c['payment_id']}/proof", headers=h, files={"file": ("b.png", _png((1, 2, 3)), "image/png")})
    assert r.status_code == 422 and "Nominal" in r.text
    assert client.get(f"/theses/{tid}/billing", headers=h).json()["plan"] == "FREE"
    # bukan bukti pembayaran
    monkeypatch.setattr("app.routers.billing.vision_chat_ex", _vision({"bukti_pembayaran": False}))
    assert client.post(f"/billing/{c['payment_id']}/proof", headers=h, files={"file": ("b.png", _png((4, 5, 6)), "image/png")}).status_code == 422
    # nominal benar -> aktif
    monkeypatch.setattr("app.routers.billing.vision_chat_ex", _vision({"bukti_pembayaran": True, "nominal_rupiah": c["amount"], "berhasil": True, "nama_merchant": "TOKO UJI"}))
    proof = _png((7, 8, 9))
    r = client.post(f"/billing/{c['payment_id']}/proof", headers=h, files={"file": ("b.png", proof, "image/png")})
    assert r.status_code == 200 and r.json()["status"] == "active" and r.json()["verified"] is True
    assert client.get(f"/theses/{tid}/billing", headers=h).json()["plan"] == "BASIC"
    # fitur Basic terbuka, Premium masih terkunci
    assert client.post(f"/theses/{tid}/charts", headers=h, json={"type": "bar", "title": "x", "series": [{"label": "a", "value": 1}]}).status_code != 402
    assert client.post(f"/theses/{tid}/data", headers=h, json={"title": "b", "kind": "table", "content": "x;y\n1;2\n3;4"}).status_code == 201
    assert client.post(f"/theses/{tid}/review", headers=h, json={}).status_code == 402
    # bukti yang sama tidak bisa dipakai untuk tagihan lain; upgrade hanya selisih
    up = client.post(f"/theses/{tid}/billing/checkout", headers=h, json={"plan": "PREMIUM"}).json()
    assert up["base_amount"] == 49_000
    r = client.post(f"/billing/{up['payment_id']}/proof", headers=h, files={"file": ("b.png", proof, "image/png")})
    assert r.status_code == 409
    assert client.post(f"/theses/{tid}/billing/checkout", headers=h, json={"plan": "BASIC"}).status_code == 409


def test_proof_when_reader_unavailable_activates_but_unverified(client, monkeypatch):
    from app.services.llm import LLMUnavailable

    async def down(*a, **k):
        raise LLMUnavailable("tidak ada penyedia")

    h = _user(client, "p2")["headers"]
    tid = _thesis(client, h, " pay2")
    c = client.post(f"/theses/{tid}/billing/checkout", headers=h, json={"plan": "PREMIUM"}).json()
    assert c["base_amount"] == 99_000
    monkeypatch.setattr("app.routers.billing.vision_chat_ex", down)
    r = client.post(f"/billing/{c['payment_id']}/proof", headers=h, files={"file": ("b.png", _png((9, 9, 1)), "image/png")})
    assert r.status_code == 200 and r.json()["plan"] == "PREMIUM" and r.json()["verified"] is False
    assert client.post(f"/theses/{tid}/review", headers=h, json={}).status_code != 402


def test_other_user_cannot_use_my_payment(client):
    a, b = _user(client, "p3"), _user(client, "p4")
    tid = _thesis(client, a["headers"], " pay3")
    c = client.post(f"/theses/{tid}/billing/checkout", headers=a["headers"], json={"plan": "BASIC"}).json()
    r = client.post(f"/billing/{c['payment_id']}/proof", headers=b["headers"], files={"file": ("b.png", _png((3, 3, 3)), "image/png")})
    assert r.status_code == 404
    assert client.post(f"/theses/{tid}/billing/checkout", headers=b["headers"], json={"plan": "BASIC"}).status_code == 404


def test_public_plan_prices_and_promo_window(client, monkeypatch):
    monkeypatch.setattr(settings, "promo_until", "2099-01-01")
    j = client.get("/billing/plans").json()
    assert j["promo"] is True and j["plans"]["BASIC"] == {"price": 50000, "promo_price": 40000, "label": "Basic"}
    monkeypatch.setattr(settings, "promo_until", "2020-01-01")
    assert client.get("/billing/plans").json()["promo"] is False


def test_promo_price_applies_and_ends_after_buyer_cap(client, monkeypatch):
    monkeypatch.setattr(settings, "promo_until", "2099-01-01")
    h = _user(client, "promo1")["headers"]
    tid = _thesis(client, h, " promo")
    c = client.post(f"/theses/{tid}/billing/checkout", headers=h, json={"plan": "BASIC"}).json()
    assert c["promo"] is True and c["base_amount"] == 40_000
    monkeypatch.setattr(settings, "promo_max_buyers", 0)
    assert client.get("/billing/plans").json()["promo"] is False
