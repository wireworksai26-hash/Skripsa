"""Definisi paket, harga, promo, dan pembatasan fitur. Satu-satunya sumber kebenaran untuk server dan halaman harga."""

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from app.core.config import settings

LEVEL = {"FREE": 0, "BASIC": 1, "PREMIUM": 2}
LABEL = {"FREE": "Gratis", "BASIC": "Basic", "PREMIUM": "Premium"}

PRICE = {"BASIC": 50_000, "PREMIUM": 99_000}
PROMO_PRICE = {"BASIC": 40_000, "PREMIUM": 79_000}

# Batas pada paket Gratis dan Basic (Premium: tanpa batas pada item ini).
FREE_MAX_REFS = 15
FREE_DRAFT_SECTIONS = ("1.1", "1.2")  # draf yang boleh ditulis di paket Gratis
FREE_MAX_DATASETS = 1
PHOTO_LIMIT = {"FREE": 3, "BASIC": 30, "PREMIUM": 30}
BASIC_DRAFT_CHAPTERS = ("1", "3", "4")  # Basic: draf Bab III dan IV (Bab I ikut agar latar dan rumusan tersedia)

# fitur -> paket minimum. Kunci dipakai oleh `require`.
FEATURE_MIN = {
    "data_unlimited": "BASIC",
    "charts": "BASIC",
    "visuals_plan": "BASIC",
    "front_matter": "BASIC",
    "bib_io": "BASIC",
    "versions": "BASIC",
    "full_pipeline": "PREMIUM",
    "review": "PREMIUM",
    "revise": "PREMIUM",
    "photo_revision": "PREMIUM",
    "share": "PREMIUM",
    "slides": "PREMIUM",
    "defense": "PREMIUM",
    "similarity": "PREMIUM",
}

FEATURE_NAME = {
    "data_unlimited": "olah data tanpa batas",
    "charts": "grafik, diagram, dan tabel",
    "visuals_plan": "saran visual",
    "front_matter": "halaman depan dan lampiran",
    "bib_io": "impor dan ekspor BibTeX/RIS",
    "versions": "riwayat versi",
    "full_pipeline": "draf seluruh bab sekaligus",
    "review": "panel review kritis",
    "revise": "perbaikan naskah dari catatan",
    "photo_revision": "revisi dari foto coretan dosen",
    "share": "tautan baca-saja untuk dosen",
    "slides": "slide sidang",
    "defense": "simulasi pertanyaan sidang",
    "similarity": "cek kemiripan",
}


def current_plan(thesis) -> str:
    return thesis.plan if thesis.plan in LEVEL else "FREE"


def has(thesis, level: str) -> bool:
    if not settings.billing_enforced:
        return True
    return LEVEL[current_plan(thesis)] >= LEVEL[level]


def locked(message: str, need: str) -> HTTPException:
    return HTTPException(402, f"{message} Buka paket {LABEL[need]} di menu Paket untuk memakainya.")


def require(thesis, feature: str) -> None:
    need = FEATURE_MIN[feature]
    if not has(thesis, need):
        raise locked(f"Fitur {FEATURE_NAME[feature]} ada di paket {LABEL[need]}.", need)


def promo_deadline() -> datetime:
    y, m, d = (int(x) for x in settings.promo_until.split("-"))
    # akhir hari WIB (UTC+7)
    return datetime(y, m, d, 23, 59, 59, tzinfo=timezone(timedelta(hours=7)))


def promo_active(db) -> bool:
    from app.models.models import Payment

    if datetime.now(timezone.utc) > promo_deadline():
        return False
    used = db.query(Payment).filter(Payment.status == "active", Payment.promo.is_(True)).count()
    return used < settings.promo_max_buyers


def price_for(plan: str, current: str, promo: bool) -> int:
    """Harga yang ditagih. Dari Basic ke Premium hanya selisih harga pada tabel yang sama (normal atau promo)."""
    table = PROMO_PRICE if promo else PRICE
    if plan == "PREMIUM" and current == "BASIC":
        return table["PREMIUM"] - table["BASIC"]
    return table[plan]


def require_draft(thesis, section_code: str) -> None:
    """Gratis: 2 subbab pertama. Basic: Bab I, III, dan IV. Premium: semua bab."""
    if not settings.billing_enforced:
        return
    cur = current_plan(thesis)
    chapter = str(section_code).split(".")[0]
    if cur == "PREMIUM":
        return
    if cur == "BASIC" and chapter in BASIC_DRAFT_CHAPTERS:
        return
    if cur == "FREE" and section_code in FREE_DRAFT_SECTIONS:
        return
    if cur == "FREE" and chapter in BASIC_DRAFT_CHAPTERS:
        raise locked("Paket Gratis hanya menulis draf subbab 1.1 dan 1.2.", "BASIC")
    raise locked(f"Draf Bab {chapter} ada di paket Premium.", "PREMIUM")


def require_ref_quota(thesis, total: int) -> None:
    if settings.billing_enforced and current_plan(thesis) == "FREE" and total > FREE_MAX_REFS:
        raise locked(f"Paket Gratis memuat sampai {FREE_MAX_REFS} rujukan.", "BASIC")


def require_data_quota(thesis, existing: int) -> None:
    if settings.billing_enforced and current_plan(thesis) == "FREE" and existing >= FREE_MAX_DATASETS:
        raise locked(f"Paket Gratis mengolah {FREE_MAX_DATASETS} set data.", "BASIC")


def check_photo_quota(thesis) -> None:
    if settings.billing_enforced:
        cur = current_plan(thesis)
        if (thesis.photo_reads or 0) >= PHOTO_LIMIT[cur]:
            if cur == "FREE":
                raise locked(f"Paket Gratis membaca {PHOTO_LIMIT['FREE']} foto.", "BASIC")
            raise HTTPException(402, f"Batas {PHOTO_LIMIT[cur]} foto untuk proyek ini sudah terpakai.")


def count_photo(thesis, db) -> None:
    thesis.photo_reads = (thesis.photo_reads or 0) + 1
    db.commit()


def require_free_slot(db, user_id: str) -> None:
    """Satu proyek berstatus Gratis per pengguna; beli paket atau hapus proyek lama untuk membuka slot."""
    if not settings.billing_enforced:
        return
    from app.models.models import Thesis

    n = db.query(Thesis).filter(Thesis.user_id == user_id, (Thesis.plan.is_(None)) | (Thesis.plan == "FREE")).count()
    if n >= 1:
        raise HTTPException(402, "Paket Gratis memuat 1 proyek. Buka paket Basic atau Premium untuk proyek yang ada di menu Paket, atau hapus proyek lama.")
