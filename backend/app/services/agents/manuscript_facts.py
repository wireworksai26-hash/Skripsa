"""Isi kolom data dari naskah yang sudah dilampirkan (Bab I-III), tanpa mengubah naskah itu.

Model bahasa hanya MENYALIN fakta yang tertulis beserta kutipan persisnya. Kode lalu memeriksa bahwa kutipan benar-benar
ada di naskah dan bahwa tiap angka yang diklaim ada di dalam kutipan itu; yang gagal diperiksa dibuang. Tidak ada tebakan.
"""

import re

from app.services.llm import LLMUnavailable, extract_json, llm_chat_ex

FIELDS = {
    "lokasi": "lokasi atau nama proyek/lahan penelitian",
    "jenis_pondasi": "jenis pondasi atau struktur yang dikaji (mis. tiang pancang, pondasi dangkal)",
    "bentuk_tiang": "bentuk penampang tiang: tepat 'bulat' atau 'persegi' (hanya bila tiang dan bentuknya disebut)",
    "dimensi_cm": "diameter (bulat) atau sisi (persegi) tiang dalam cm, angka saja",
    "kedalaman_tiang": "kedalaman/panjang tiang rencana dalam meter; beberapa nilai dipisah titik koma",
    "beban_rencana_kn": "beban rencana dalam kN, angka saja",
    "standar_uji": "standar atau metode pengujian yang disebut (mis. nomor SNI), disalin persis",
    "titik_sondir": "jumlah titik sondir yang disebut, angka saja",
}
SYSTEM = (
    "Kamu menyalin FAKTA yang tertulis eksplisit dari naskah skripsi (Bab I-III) untuk mengisi formulir data penelitian.\n"
    "Aturan keras:\n"
    "1. Isi sebuah kolom HANYA bila nilainya tertulis jelas di naskah. Kalau tidak tertulis, kosongkan (\"\"). Dilarang menebak, "
    "menghitung, atau memakai pengetahuan umum.\n"
    "2. Setiap kolom yang terisi wajib disertai 'kutipan': potongan teks PERSIS dari naskah (salin huruf demi huruf, maksimal 220 karakter) "
    "yang memuat nilai itu, dan 'bab' asalnya.\n"
    "3. Angka harus sama dengan yang ada di kutipan.\n"
    "Kolom: " + "; ".join(f"{k} = {v}" for k, v in FIELDS.items()) + "\n"
    'Balas HANYA JSON: {"fields": {"<kolom>": {"nilai": "", "kutipan": "", "bab": ""}}}. Sertakan hanya kolom yang terisi.'
)
MAX_TEXT = 40_000


def _norm(t: str) -> str:
    t = t.lower().replace("\u00a0", " ")
    t = re.sub(r"[*_`#>]", "", t)
    t = re.sub(r"(?<=\d),(?=\d)", ".", t)
    return re.sub(r"\s+", " ", t).strip()


def _numbers(t: str) -> list[str]:
    return re.findall(r"\d+(?:\.\d+)?", _norm(t))


def manuscript_text(thesis) -> str:
    """Bab I-III saja yang dibaca; Bab IV-V adalah hasil, bukan sumber fakta rencana penelitian."""
    from app.services.agents.context import _code_key

    parts = []
    for s in sorted(thesis.sections, key=lambda x: _code_key(x.section_code)):
        if str(s.chapter_code).split(".")[0] in ("1", "2", "3") and (s.content_markdown or "").strip():
            parts.append(f"[Bab {str(s.chapter_code).split('.')[0]} - {s.section_title}]\n{s.content_markdown.strip()}")
    return "\n\n".join(parts)[:MAX_TEXT]


def verify(fields: dict, text: str, allowed: dict | None = None) -> tuple[dict, list[str]]:
    """Saring hasil model: kutipan harus ada di naskah dan angka nilai harus ada di kutipan."""
    hay = _norm(text)
    ok, dropped = {}, []
    for key, item in (fields or {}).items():
        if key not in (allowed or FIELDS) or not isinstance(item, dict):
            continue
        val = str(item.get("nilai", "")).strip()
        quote = str(item.get("kutipan", "")).strip()
        if not val:
            continue
        if len(quote) < 8 or _norm(quote) not in hay:
            dropped.append(f"{key}: kutipan tidak ditemukan di naskah")
            continue
        nq = _norm(quote)
        if any(n not in _numbers(nq) for n in _numbers(val)):
            dropped.append(f"{key}: angka tidak ada pada kutipan")
            continue
        if key == "bentuk_tiang":
            val = val.lower()
            if val not in ("bulat", "persegi"):
                dropped.append(f"{key}: bukan bulat/persegi")
                continue
        ok[key] = {"nilai": val[:120], "kutipan": quote[:240], "bab": str(item.get("bab", ""))[:60]}
    return ok, dropped


async def extract(thesis) -> dict:
    text = manuscript_text(thesis)
    if len(text) < 200:
        raise LLMUnavailable("Naskah Bab I-III belum cukup untuk dibaca. Lampirkan atau tulis naskahnya dulu.")
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"Judul: {thesis.title}\n\nNASKAH:\n{text}"}]
    raw, provider = await llm_chat_ex(messages, tier="fast", temperature=0.0, max_tokens=1500)
    try:
        data = extract_json(raw)
    except ValueError:
        raise LLMUnavailable("Jawaban pembaca naskah bukan JSON; coba lagi.")
    fields, dropped = verify(data.get("fields") or {}, text)
    return {"fields": fields, "dibuang": dropped, "provider": provider, "panjang_naskah": len(text)}


# ---------- kerangka penelitian dan komponen judul dari naskah ----------

BRIEF_FIELDS = {
    "judul": "judul skripsi, disalin persis dari sampul atau awal naskah",
    "variabel_x": "variabel/fokus X penelitian, frasa nominal singkat",
    "variabel_y": "variabel/fokus Y penelitian, frasa nominal singkat",
    "subjek": "lokasi atau subjek penelitian",
    "jenis_metode": "tepat salah satu: KUANTITATIF, KUALITATIF, MIXED_METHODS, RND (hanya bila jenis penelitiannya tertulis)",
    "topik": "topik penelitian dalam satu kalimat",
    "fenomena": "fenomena atau kondisi yang melatarbelakangi, ringkas",
    "masalah": "masalah penelitian atau rumusan masalah utama, ringkas",
    "teori": "teori atau konsep utama yang dipakai di Bab II, sebut nama teori/tokohnya",
    "metode": "desain, pengumpulan data, dan analisis data yang tertulis di Bab III, ringkas",
}
BRIEF_SYSTEM = (
    "Kamu mengisi formulir kerangka penelitian dari naskah skripsi (Bab I-III) yang SUDAH ditulis penggunanya.\n"
    "Aturan keras:\n"
    "1. Isi kolom HANYA dari isi naskah. Bila tidak tertulis jelas, kosongkan (\"\"). Dilarang menambah teori, angka, atau pendapat sendiri.\n"
    "2. 'nilai' boleh ringkas (maksimal 350 karakter) tetapi memakai istilah dan fakta dari naskah.\n"
    "3. Setiap kolom terisi wajib disertai 'kutipan': potongan PERSIS dari naskah (salin huruf demi huruf, maksimal 220 karakter) yang menjadi dasarnya, dan 'bab' asalnya.\n"
    "Kolom: " + "; ".join(f"{k} = {v}" for k, v in BRIEF_FIELDS.items()) + "\n"
    'Balas HANYA JSON: {"fields": {"<kolom>": {"nilai": "", "kutipan": "", "bab": ""}}}. Sertakan hanya kolom yang terisi.'
)


async def extract_brief(text: str, title: str = "") -> dict:
    text = text[:MAX_TEXT]
    if len(text.strip()) < 200:
        raise LLMUnavailable("Naskah belum cukup untuk dibaca. Unggah naskah Bab I-III dulu.")
    messages = [{"role": "system", "content": BRIEF_SYSTEM}, {"role": "user", "content": (f"Judul tercatat: {title}\n\n" if title else "") + f"NASKAH:\n{text}"}]
    raw, provider = await llm_chat_ex(messages, tier="fast", temperature=0.0, max_tokens=2200)
    try:
        data = extract_json(raw)
    except ValueError:
        raise LLMUnavailable("Jawaban pembaca naskah bukan JSON; coba lagi.")
    fields, dropped = verify(data.get("fields") or {}, text, BRIEF_FIELDS)
    m = fields.get("jenis_metode")
    if m:
        v = m["nilai"].upper().replace(" ", "_")
        if v in ("KUANTITATIF", "KUALITATIF", "MIXED_METHODS", "RND"):
            m["nilai"] = v
        else:
            fields.pop("jenis_metode")
            dropped.append("jenis_metode: bukan salah satu jenis yang dikenal")
    return {"fields": fields, "dibuang": dropped, "provider": provider}
