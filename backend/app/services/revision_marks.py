"""Membaca coretan dosen pada foto halaman cetak, lalu mencocokkannya ke paragraf naskah di Skripsa.

Model berpenglihatan hanya MEMBACA: jenis tanda, teks cetak yang ditandai, dan catatan tulisan tangan. Pencocokan ke naskah
dikerjakan kode (bukan LLM) dan tidak pernah menebak: bila bagian cetak tidak ditemukan cukup mirip di naskah, tanda itu
dilaporkan tanpa lokasi agar pengguna yang menentukan.
"""

import difflib
import re

KINDS = ("garis_bawah", "coret", "lingkaran", "catatan_margin", "catatan_umum", "lainnya")
UNREADABLE = "tak_terbaca"
MAX_MARKS = 40

PROMPT = (
    "Gambar ini adalah foto halaman skripsi tercetak yang diberi tanda oleh dosen (pena, pensil, stabilo).\n"
    "Tugas: temukan SEMUA tanda dan catatan tulisan tangan pada halaman.\n"
    "Aturan wajib:\n"
    "1. Salin apa adanya. JANGAN memperbaiki naskah, menilai, atau menambah catatan yang tidak tertulis.\n"
    '2. "teks_tercetak_yang_ditandai": kutipan PERSIS dari teks cetak yang digaris bawahi, dicoret, dilingkari, atau ditunjuk '
    "panah/garis oleh catatan itu; null bila catatan tidak menunjuk bagian tertentu (catatan umum).\n"
    '3. "catatan_tulisan_tangan": isi tulisan tangan dosen persis seperti terbaca; null bila hanya tanda tanpa tulisan. '
    f'Bila tulisan tidak terbaca atau ragu, isi "{UNREADABLE}" (jangan menebak).\n'
    f'4. "jenis" salah satu: {", ".join(KINDS)}.\n'
    'Tanggapi HANYA JSON: {"marks":[{"jenis":"","teks_tercetak_yang_ditandai":null,"catatan_tulisan_tangan":null}],"catatan":""}'
)


def sanitize(parsed: dict) -> list[dict]:
    marks = []
    for i, m in enumerate((parsed.get("marks") or [])[:MAX_MARKS], 1):
        if not isinstance(m, dict):
            continue
        kind = str(m.get("jenis") or "lainnya").strip().lower()
        printed = " ".join(str(m.get("teks_tercetak_yang_ditandai") or "").split())[:400]
        note = " ".join(str(m.get("catatan_tulisan_tangan") or "").split())[:400]
        if not printed and not note:
            continue
        marks.append({"id": f"m{i}", "kind": kind if kind in KINDS else "lainnya", "printed": printed, "note": note})
    return marks


def _tokens(text: str) -> list[str]:
    return re.findall(r"\S+", text)


def _paragraphs(content: str) -> list[tuple[int, str]]:
    """(indeks paragraf, teks) untuk paragraf bukan kosong; indeks dihitung dari paragraf berisi saja."""
    out, idx = [], 0
    for p in re.split(r"\n\s*\n", content or ""):
        if p.strip():
            out.append((idx, p))
            idx += 1
    return out


def _find_in_paragraph(printed: str, para: str) -> tuple[int, int, float] | None:
    toks = _tokens(printed)
    if len(toks) >= 2:
        pattern = r"\s+".join(re.escape(t) for t in toks)
        hit = re.search(pattern, para, flags=re.IGNORECASE)
        if hit:
            return hit.start(), hit.end(), 1.0
    a, b = " ".join(toks).lower(), para.lower()
    if len(a) < 12:
        return None
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    block = sm.find_longest_match(0, len(a), 0, len(b))
    ratio = block.size / len(a)
    if ratio >= 0.6 and block.size >= 12:
        return block.b, block.b + block.size, round(ratio, 2)
    return None


def locate(marks: list[dict], sections: list[dict]) -> list[dict]:
    """Tambahkan `location` ke tiap tanda: {section_code, section_title, paragraph, start, end, score, excerpt} atau None."""
    out = []
    for m in marks:
        best = None
        if m["printed"]:
            for s in sections:
                for pidx, para in _paragraphs(s.get("content") or ""):
                    hit = _find_in_paragraph(m["printed"], para)
                    if hit and (best is None or hit[2] > best["score"]):
                        start, end, score = hit
                        best = {"section_code": s["code"], "section_title": s["title"], "paragraph": pidx, "start": start, "end": end, "score": score, "paragraph_text": para}
        out.append({**m, "location": best, "feedback": feedback_line(m, best)})
    return out


def feedback_line(mark: dict, loc: dict | None) -> str:
    """Satu butir umpan balik untuk alur revisi yang sudah ada; hanya memuat apa yang tertulis pada tanda."""
    note = mark["note"] if mark["note"] and mark["note"] != UNREADABLE else ""
    parts = []
    if loc:
        parts.append(f'Pada paragraf {loc["paragraph"] + 1}, bagian "{loc["paragraph_text"][loc["start"]:loc["end"]][:220]}"')
    elif mark["printed"]:
        parts.append(f'Pada bagian "{mark["printed"][:220]}"')
    else:
        parts.append("Catatan umum dosen")
    action = {"coret": "dicoret dosen", "garis_bawah": "digaris bawahi dosen", "lingkaran": "dilingkari dosen"}.get(mark["kind"], "ditandai dosen")
    parts.append(f"{action}" + (f', catatan: "{note}"' if note else ""))
    return ": ".join([parts[0], parts[1]]) + ". Perbaiki sesuai catatan tanpa menambah klaim atau angka baru."
