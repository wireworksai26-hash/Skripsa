"""Data sondir (CPT) dari PDF grafik: qc, JHP, dan FR terhadap kedalaman, dibaca dari garis vektor pada grafik.

Tidak ada model bahasa di sini. PDF grafik hasil ekspor (mis. Excel) menyimpan kurvanya sebagai bentuk vektor; koordinatnya
diubah ke nilai memakai skala sumbu yang dibaca dari label angka pada halaman itu sendiri. Hasilnya adalah nilai KURVA yang
digambar (bukan bacaan lapangan mentah), jadi ketelitiannya dilaporkan, dan pada lonjakan tajam bisa kurang akurat.
PDF hasil pindai (tanpa vektor) ditolak dengan pesan jelas, tidak ditebak.
"""

import re
from dataclasses import dataclass, field

import fitz  # PyMuPDF
import numpy as np

from app.services.civil import CivilError, Result, fmt, num

MAX_PDF_BYTES = 15 * 1024 * 1024
MAX_PAGES = 30
STEP_M = 0.2  # jarak kedalaman hasil pembacaan; sama dengan interval sondir lazim di lapangan

_NUM = re.compile(r"^\d+(?:[.,]\d+)?$")


class SondirError(CivilError):
    pass


def _f(s: str) -> float:
    return float(s.replace(",", "."))


_BULAN = {"january": "Januari", "february": "Februari", "march": "Maret", "april": "April", "may": "Mei", "june": "Juni", "july": "Juli",
          "august": "Agustus", "september": "September", "october": "Oktober", "november": "November", "december": "Desember"}


def id_date(text: str) -> str:
    return re.sub(r"[A-Za-z]+", lambda m: _BULAN.get(m.group(0).lower(), m.group(0)), text)


def _is_black(c) -> bool:
    return c is not None and max(c) < 0.1


def _is_red(c) -> bool:
    return c is not None and c[0] > 0.9 and c[1] < 0.15 and c[2] < 0.15


def _is_pure_blue(c) -> bool:
    return c is not None and c[2] > 0.9 and c[0] < 0.1 and c[1] < 0.1


def _lin(pairs: list[tuple[float, float]], what: str) -> tuple[float, float]:
    """Regresi linear y = a*x + b dari pasangan (x, y); menolak bila sisanya besar (label tidak teratur)."""
    if len(pairs) < 3:
        raise SondirError(f"Skala {what} tidak terbaca (label angka kurang dari 3)")
    x = np.array([p[0] for p in pairs])
    y = np.array([p[1] for p in pairs])
    a, b = np.polyfit(x, y, 1)
    if np.max(np.abs(a * x + b - y)) > 2.0:
        raise SondirError(f"Skala {what} tidak teratur; grafik tidak dikenali")
    return float(a), float(b)


def _header(words: list) -> dict:
    """Judul halaman: baris 'label : nilai' di kolom kiri (x<400) dan kanan. Baris dikelompokkan menurut tinggi tengah kata
    (tanda ':' sering sedikit lebih tinggi dari teks di sebelahnya)."""
    head = sorted((w for w in words if w[1] < 150), key=lambda w: (w[1] + w[3]) / 2)
    rows: list[list] = []
    last = None
    for w in head:
        cy = (w[1] + w[3]) / 2
        if last is None or cy - last > 4:
            rows.append([])
        rows[-1].append(w)
        last = cy
    out = {}
    for toks in rows:
        toks.sort(key=lambda w: w[0])
        for sel in ([w for w in toks if w[0] < 400], [w for w in toks if w[0] >= 400]):
            texts = [w[4] for w in sel]
            if ":" not in texts:
                continue
            i = texts.index(":")
            label = " ".join(texts[:i]).strip().lower()
            if label:
                out[label] = " ".join(texts[i + 1 :]).strip()
    return out


@dataclass
class Sounding:
    no: str
    tanggal: str = ""
    lokasi: str = ""
    kontraktor: str = ""
    elevasi: str = ""
    mat: str = ""
    page: int = 0
    rows: list[dict] = field(default_factory=list)  # {kedalaman, qc, jhp, fr}
    batas_lapisan: list[float] = field(default_factory=list)  # dari tanda biru pada grafik (m)
    qc_penanda: list[float | None] = field(default_factory=list)  # qc rata-rata tiap lapisan menurut garis biru
    resolusi: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    def out(self) -> dict:
        return self.__dict__.copy()


def _points(drawing) -> list[tuple[float, float]]:
    pts = []
    for it in drawing["items"]:
        if it[0] == "l":
            pts.append((it[1].x, it[1].y))
        elif it[0] == "c":
            pts.append((it[1].x, it[1].y))
    if drawing["items"]:
        last = drawing["items"][-1]
        if last[0] in ("l", "c"):
            pts.append((last[-1].x, last[-1].y))
    return pts


def _centerline_solid(pts, y_s: np.ndarray, y_lo: float, y_hi: float) -> np.ndarray:
    """Garis tengah kurva tebal yang tergambar sebagai kontur tertutup: pisahkan kontur di titik terdalam menjadi dua sisi,
    lalu rata-ratakan x kedua sisi pada tiap kedalaman."""
    arr = np.array(pts)
    k = int(np.argmax(arr[:, 1]))
    sides = []
    for part in (arr[: k + 1], arr[k:][::-1]):
        part = part[(part[:, 1] >= y_lo - 3) & (part[:, 1] <= y_hi + 3)]
        if len(part) < 3:
            continue
        order = np.argsort(part[:, 1], kind="stable")
        ys, xs = part[order, 1], part[order, 0]
        sides.append(np.interp(y_s, ys, xs))
    if not sides:
        raise SondirError("Kurva tidak ditemukan pada area grafik")
    return np.mean(sides, axis=0)


def _centerline_dashed(pts, y_s: np.ndarray, y_lo: float, y_hi: float, half: float = 1.6) -> np.ndarray:
    """Kurva putus-putus (JHP): titik tiap segmen dikelompokkan per kedalaman; celah diisi interpolasi."""
    arr = np.array(pts)
    arr = arr[(arr[:, 1] >= y_lo - 3) & (arr[:, 1] <= y_hi + 3)]
    out = np.full(len(y_s), np.nan)
    for i, y in enumerate(y_s):
        sel = arr[np.abs(arr[:, 1] - y) <= half]
        if len(sel):
            out[i] = (sel[:, 0].min() + sel[:, 0].max()) / 2
    ok = ~np.isnan(out)
    if ok.sum() < 3:
        raise SondirError("Kurva JHP tidak ditemukan pada area grafik")
    return np.interp(y_s, y_s[ok], out[ok])


def parse_page(page, number: int) -> Sounding:
    words = page.get_text("words")
    drawings = page.get_drawings()
    if len(drawings) < 5 or not any(len(d["items"]) >= 100 for d in drawings):
        raise SondirError(f"Halaman {number}: tidak ada kurva vektor (PDF hasil pindai atau gambar). Gunakan foto lembar data atau CSV.")

    # --- skala sumbu dari label angka pada halaman ---
    depth_pairs, qc_pairs, bottom = [], [], []
    for w in words:
        t = w[4]
        cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
        if re.fullmatch(r"\d+,\d{2}", t) and cx < 125:
            depth_pairs.append((_f(t), cy))
        elif t.isdigit() and 170 <= cy <= 190 and cx > 115:
            qc_pairs.append((cx, float(t)))
        elif t.isdigit() and 680 <= cy <= 692:
            bottom.append((cx, float(t)))
    ya, yb = _lin(depth_pairs, "kedalaman")  # y = ya*depth + yb
    depth_max = max(d for d, _ in depth_pairs)
    y_top, y_bot = yb, ya * depth_max + yb
    qa, qb = _lin(qc_pairs, "qc")  # x = qa*qc + qb  -> pakai pasangan (x, nilai): balik
    qc_fit = _lin([(v, x) for x, v in qc_pairs], "qc")  # x = a*qc + b
    bottom.sort()
    split = next((i for i in range(1, len(bottom)) if bottom[i][1] < bottom[i - 1][1]), len(bottom))
    jhp_axis, fr_axis = bottom[:split], bottom[split:]
    jhp_fit = _lin([(v, x) for x, v in jhp_axis], "JHP")
    fr_fit = _lin([(v, x) for x, v in fr_axis], "FR")
    # Area plot qc/JHP berakhir tepat sebelum panel FR; label sumbu bawah bisa berhenti lebih awal, jadi batasnya dari panel FR.
    x_fr_lo, x_fr_hi = min(x for x, _ in fr_axis), max(x for x, _ in fr_axis)
    x_jhp_lo, x_jhp_hi = min(x for x, _ in jhp_axis), x_fr_lo - 10

    def val(x, fit):
        return (x - fit[1]) / fit[0]

    # --- pilih kurva menurut warna dan posisi ---
    qc_d = jhp_d = fr_d = None
    for d in drawings:
        r, c = d["rect"], d.get("fill")
        if len(d["items"]) < 100 or r.y0 > y_bot + 5 or r.y1 < y_top - 5:
            continue
        if _is_red(c) and r.x0 >= x_jhp_lo - 3 and r.x1 <= x_jhp_hi + 3:
            jhp_d = d if jhp_d is None or len(d["items"]) > len(jhp_d["items"]) else jhp_d
        elif _is_black(c) and r.x0 >= x_jhp_lo - 3 and r.x1 <= x_jhp_hi + 3:
            qc_d = d if qc_d is None or len(d["items"]) > len(qc_d["items"]) else qc_d
        elif c is not None and not _is_black(c) and not _is_red(c) and not _is_pure_blue(c) and r.x0 >= x_fr_lo - 20 and r.x1 <= 540:
            fr_d = d if fr_d is None or len(d["items"]) > len(fr_d["items"]) else fr_d
    if qc_d is None or jhp_d is None:
        raise SondirError(f"Halaman {number}: kurva qc atau JHP tidak ditemukan")

    depths = np.arange(0.0, depth_max + 1e-9, STEP_M)
    y_s = ya * depths + yb
    qc_x = _centerline_solid(_points(qc_d), y_s, y_top, y_bot)
    jhp_x = _centerline_dashed(_points(jhp_d), y_s, y_top, y_bot)
    qc_v = np.clip(val(qc_x, qc_fit), 0, None)
    jhp_v = np.maximum.accumulate(np.clip(val(jhp_x, jhp_fit), 0, None))  # JHP kumulatif tidak turun
    fr_v = np.full(len(depths), np.nan)
    if fr_d is not None:
        fr_v = np.clip(val(_centerline_solid(_points(fr_d), y_s, y_top, y_bot), fr_fit), 0, None)

    head = _header(words)
    s = Sounding(
        no=head.get("sondir no", "").strip() or str(number),
        tanggal=id_date(head.get("tanggal", "")),
        kontraktor=head.get("dikerjakan oleh", ""),
        elevasi=head.get("elevasi", ""),
        mat=head.get("mat", ""),
        page=number,
    )
    # lokasi: teks pada baris "Lokasi" (kolom kiri) walau tidak diawali titik dua yang sama
    loc_y = next((w[1] for w in words if w[4] == "Lokasi"), None)
    if loc_y is not None:
        s.lokasi = " ".join(w[4] for w in sorted(words, key=lambda w: w[0]) if abs(w[1] - loc_y) < 3 and 140 < w[0] < 400 and w[4] != ":")
    for i, d in enumerate(depths):
        s.rows.append({
            "kedalaman": round(float(d), 2),
            "qc": round(float(qc_v[i]), 1),
            "jhp": round(float(jhp_v[i]), 1),
            "fr": None if np.isnan(fr_v[i]) else round(float(fr_v[i]), 1),
        })
    # ketelitian: satu poin PDF dalam satuan sumbu masing-masing
    s.resolusi = {
        "kedalaman_m": round(abs(1 / ya), 3),
        "qc_kg_cm2": round(abs(1 / qc_fit[0]), 2),
        "jhp_kg_cm": round(abs(1 / jhp_fit[0]), 1),
        "fr_persen": round(abs(1 / fr_fit[0]), 2),
    }
    if fr_d is None:
        s.warnings.append("Kurva FR tidak ditemukan; kolom FR dikosongkan.")

    # --- garis penanda biru (batas lapisan dan qc rata-rata lapisan menurut penyusun grafik) ---
    ticks, bars = [], []
    for d in drawings:
        if not _is_pure_blue(d.get("fill")):
            continue
        r = d["rect"]
        w, h = r.x1 - r.x0, r.y1 - r.y0
        if w > 2 * h and r.y0 >= y_top - 4 and r.y1 <= y_bot + 4:
            ticks.append((r.y0 + r.y1) / 2)
        elif h > 2 * w and r.x0 >= x_jhp_lo - 4 and r.x1 <= x_jhp_hi + 4:
            bars.append(((r.x0 + r.x1) / 2, r.y0, r.y1))
    if len(ticks) >= 2:
        bounds = sorted({round((t - yb) / ya, 1) for t in ticks})
        s.batas_lapisan = [b for b in bounds if 0 <= b <= depth_max + 0.01]
        for lo, hi in zip(s.batas_lapisan, s.batas_lapisan[1:]):
            mid_y = ya * (lo + hi) / 2 + yb
            cand = [x for x, y0, y1 in bars if y0 - 6 <= mid_y <= y1 + 6]
            s.qc_penanda.append(round(float(val(cand[0], qc_fit)), 1) if cand else None)
    return s


def parse_pdf(data: bytes) -> list[Sounding]:
    if len(data) > MAX_PDF_BYTES:
        raise SondirError("PDF terlalu besar (maksimal 15 MB)")
    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception:
        raise SondirError("Berkas bukan PDF yang bisa dibaca")
    if doc.page_count > MAX_PAGES:
        raise SondirError(f"PDF terlalu panjang (maksimal {MAX_PAGES} halaman)")
    out, errors = [], []
    for i in range(doc.page_count):
        try:
            out.append(parse_page(doc[i], i + 1))
        except SondirError as exc:
            errors.append(str(exc))
    if not out:
        raise SondirError(errors[0] if errors else "Tidak ada grafik sondir yang dikenali")
    for e in errors:
        out[0].warnings.append(e)
    out.sort(key=lambda s: (int(s.no) if s.no.isdigit() else 10**6, s.page))
    return out


# ---------- hitung: tabel hasil dan daya dukung tiang ----------

KG_TO_KN = 0.00980665
MAX_SOUNDINGS = 20
READ_NOTE = (
    "Nilai dibaca dari kurva grafik sondir (bukan data lapangan mentah); ketelitian pembacaan sekitar "
    "±{qc} kg/cm² untuk qc dan ±{jhp} kg/cm untuk JHP."
)


def _floatv(v, label: str) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise SondirError(f"{label} bukan angka")
    if x != x or x in (float("inf"), float("-inf")):
        raise SondirError(f"{label} bukan angka")
    return x


def clean_soundings(raw: list[dict]) -> list[dict]:
    """Validasi data titik sondir dari klien: hanya angka terbatas, kedalaman menaik, panjang dibatasi."""
    if not raw:
        raise SondirError("Belum ada titik sondir")
    if len(raw) > MAX_SOUNDINGS:
        raise SondirError(f"Maksimal {MAX_SOUNDINGS} titik sondir")
    out = []
    for s in raw:
        no = str(s.get("no", "")).strip()[:12]
        if not no:
            raise SondirError("Setiap titik sondir perlu nomor")
        rows = s.get("rows") or []
        if not 3 <= len(rows) <= 400:
            raise SondirError(f"Sondir {no}: jumlah baris tidak wajar ({len(rows)})")
        clean, last = [], -1.0
        for r in rows:
            d = _floatv(r.get("kedalaman"), f"Sondir {no} kedalaman")
            if d <= last or d < 0 or d > 100:
                raise SondirError(f"Sondir {no}: kedalaman harus menaik antara 0 dan 100 m")
            last = d
            qc = _floatv(r.get("qc"), f"Sondir {no} qc")
            jhp = _floatv(r.get("jhp"), f"Sondir {no} JHP")
            if qc < 0 or qc > 1000 or jhp < 0 or jhp > 100000:
                raise SondirError(f"Sondir {no}: nilai qc/JHP di luar kewajaran")
            fr = r.get("fr")
            fr = None if fr is None or fr == "" else _floatv(fr, f"Sondir {no} FR")
            clean.append({"kedalaman": d, "qc": qc, "jhp": jhp, "fr": fr})
        out.append({
            "no": no,
            "tanggal": str(s.get("tanggal", ""))[:40],
            "lokasi": str(s.get("lokasi", ""))[:120],
            "kontraktor": str(s.get("kontraktor", ""))[:120],
            "batas_lapisan": [max(0.0, _floatv(b, "Batas lapisan")) for b in (s.get("batas_lapisan") or [])][:20],
            "resolusi": s.get("resolusi") or {},
            "rows": clean,
        })
    nos = [s["no"] for s in out]
    if len(set(nos)) != len(nos):
        raise SondirError("Nomor titik sondir ada yang sama")
    return out


def _at(rows: list[dict], key: str, depth: float) -> float:
    xs = [r["kedalaman"] for r in rows]
    ys = [r[key] for r in rows]
    return float(np.interp(depth, xs, ys))


def _mean_between(rows: list[dict], key: str, lo: float, hi: float) -> float:
    pts = [r[key] for r in rows if lo - 1e-9 <= r["kedalaman"] <= hi + 1e-9 and r.get(key) is not None]
    if not pts:
        raise SondirError("Tidak ada data pada rentang kedalaman itu")
    return sum(pts) / len(pts)


def pile_geometry(params: dict) -> tuple[str, float, float, float] | None:
    """(bentuk, dimensi_cm, luas_ujung_cm2, keliling_cm); None bila bentuk atau dimensi tidak diisi."""
    bentuk = str(params.get("bentuk", "")).strip().lower()
    dim = str(params.get("dimensi_cm", "")).strip()
    if not bentuk and not dim:
        return None
    if bentuk not in ("bulat", "persegi"):
        raise SondirError("Bentuk tiang harus bulat atau persegi")
    d = num(dim, "Dimensi tiang (cm)")
    if not 10 <= d <= 300:
        raise SondirError("Dimensi tiang di luar kewajaran (10-300 cm)")
    if bentuk == "bulat":
        return bentuk, d, np.pi * d * d / 4, np.pi * d
    return bentuk, d, d * d, 4 * d


def pile_depths(params: dict) -> list[float]:
    raw = str(params.get("kedalaman_tiang", "")).replace(",", ";") if ";" in str(params.get("kedalaman_tiang", "")) else str(params.get("kedalaman_tiang", ""))
    out = []
    for part in re.split(r"[;\s]+", raw.strip()):
        if part:
            out.append(num(part, "Kedalaman tiang"))
    if len(out) > 12:
        raise SondirError("Maksimal 12 kedalaman tiang")
    return sorted(set(out))


def calculate(soundings: list[dict], params: dict | None = None) -> Result:
    params = params or {}
    S = clean_soundings(soundings)
    res = Result()
    sf_p = num(params.get("sf_ujung", "3"), "SF ujung")
    sf_s = num(params.get("sf_selimut", "5"), "SF selimut")
    if not 1 <= sf_p <= 10 or not 1 <= sf_s <= 10:
        raise SondirError("Faktor keamanan di luar kewajaran (1-10)")
    geo = pile_geometry(params)
    depths = pile_depths(params) if geo else []
    if geo and not depths:
        raise SondirError("Isi kedalaman tiang (m) untuk menghitung daya dukung, atau kosongkan bentuk dan dimensi tiang")

    lok = next((s["lokasi"] for s in S if s["lokasi"]), "")
    res.warnings.append("Nilai qc, JHP, dan FR dibaca dari kurva pada PDF grafik sondir, bukan dari data lapangan mentah. Cantumkan ini sebagai keterbatasan data.")

    # 1. ringkasan tiap titik
    sumrows = []
    for s in S:
        R = s["rows"]
        qmax = max(R, key=lambda r: r["qc"])
        frs = [r["fr"] for r in R if r["fr"] is not None]
        sumrows.append([
            s["no"], s["tanggal"] or "-", fmt(R[-1]["kedalaman"], 1),
            fmt(sum(r["qc"] for r in R) / len(R), 1), fmt(qmax["qc"], 1), fmt(qmax["kedalaman"], 1),
            fmt(R[-1]["jhp"], 0), fmt(sum(frs) / len(frs), 1) if frs else "-",
        ])
    res.tables.append({
        "title": "Ringkasan hasil sondir tiap titik" + (f" ({lok})" if lok else ""),
        "columns": ["Titik", "Tanggal", "Kedalaman akhir (m)", "qc rata-rata (kg/cm²)", "qc maks (kg/cm²)", "pada kedalaman (m)", "JHP akhir (kg/cm)", "FR rata-rata (%)"],
        "rows": sumrows,
        "note": READ_NOTE.format(qc=S[0]["resolusi"].get("qc_kg_cm2", "0,6"), jhp=S[0]["resolusi"].get("jhp_kg_cm", "6")).replace(".", ","),
    })

    # 2. profil tiap 1 m
    for s in S:
        R, rows = s["rows"], []
        top = int(R[-1]["kedalaman"] + 1e-9)
        for m in range(0, top + 1):
            rows.append([fmt(m, 1), fmt(_at(R, "qc", m), 1), fmt(_at(R, "jhp", m), 0), fmt(_at(R, "fr", m), 1) if all(r["fr"] is not None for r in R) else "-"])
        res.tables.append({"title": f"Nilai qc, JHP, dan FR tiap 1 m pada Sondir {s['no']}", "columns": ["Kedalaman (m)", "qc (kg/cm²)", "JHP (kg/cm)", "FR (%)"], "rows": rows,
                           "note": "Dibaca dari kurva grafik sondir; JHP kumulatif."})

    # 3. rata-rata qc per lapisan menurut batas yang ditandai pada grafik
    lay = []
    for s in S:
        b = sorted({round(x, 1) for x in s["batas_lapisan"] if x <= s["rows"][-1]["kedalaman"] + 1e-6})
        for lo, hi in zip(b, b[1:]):
            if hi - lo < 0.5:
                continue
            lay.append([s["no"], f"{fmt(lo, 1)} - {fmt(hi, 1)}", fmt(hi - lo, 1), fmt(_mean_between(s["rows"], "qc", lo, hi), 1)])
    if lay:
        res.tables.append({"title": "Rata-rata qc tiap lapisan menurut batas yang ditandai pada grafik sondir", "columns": ["Titik", "Lapisan (m)", "Tebal (m)", "qc rata-rata (kg/cm²)"], "rows": lay,
                           "note": "Batas lapisan diambil dari garis penanda biru pada grafik; rata-rata dihitung dari kurva qc."})

    # 4. daya dukung tiang tunggal (Meyerhof)
    if geo:
        bentuk, dim, ap, keliling = geo
        cap, skipped = [], []
        for s in S:
            R, zmax = s["rows"], s["rows"][-1]["kedalaman"]
            for z in depths:
                if z > zmax + 1e-9:
                    skipped.append(f"Sondir {s['no']} z={fmt(z, 1)} m (sondir berhenti {fmt(zmax, 1)} m)")
                    continue
                dm = dim / 100
                lo, hi = max(0.0, z - 8 * dm), min(zmax, z + 4 * dm)
                qc_tip = _mean_between(R, "qc", lo, hi)
                jhp = _at(R, "jhp", z)
                qp, qs = qc_tip * ap, jhp * keliling
                qult = (qp + qs) * KG_TO_KN
                qall = (qp / sf_p + qs / sf_s) * KG_TO_KN
                cap.append([s["no"], fmt(z, 1), fmt(qc_tip, 1), fmt(jhp, 0), fmt(qp * KG_TO_KN, 1), fmt(qs * KG_TO_KN, 1), fmt(qult, 1), fmt(qall, 1)])
        if not cap:
            raise SondirError("Semua kedalaman tiang melebihi kedalaman sondir")
        res.tables.append({
            "title": f"Daya dukung tiang tunggal {bentuk} {fmt(dim, 0)} cm dari data sondir (Meyerhof)",
            "columns": ["Titik", "Kedalaman tiang (m)", "qc ujung rata-rata (kg/cm²)", "JHP (kg/cm)", "Qp (kN)", "Qs (kN)", "Qult (kN)", "Qijin (kN)"],
            "rows": cap,
            "note": f"Qijin = Qp/{fmt(sf_p, 0)} + Qs/{fmt(sf_s, 0)}; qc ujung = rata-rata qc dari 8D di atas sampai 4D di bawah ujung tiang.",
        })
        z0, s0 = depths[0], next((s for s in S if depths[0] <= s["rows"][-1]["kedalaman"] + 1e-9), S[0])
        R0 = s0["rows"]
        dm = dim / 100
        lo, hi = max(0.0, z0 - 8 * dm), min(R0[-1]["kedalaman"], z0 + 4 * dm)
        qt, jh = _mean_between(R0, "qc", lo, hi), _at(R0, "jhp", z0)
        res.steps += [
            f"Luas ujung tiang Ap = {fmt(ap, 1)} cm²; keliling K = {fmt(keliling, 1)} cm ({bentuk}, dimensi {fmt(dim, 0)} cm).",
            f"Contoh Sondir {s0['no']}, kedalaman {fmt(z0, 1)} m: qc ujung rata-rata ({fmt(lo, 1)}-{fmt(hi, 1)} m) = {fmt(qt, 1)} kg/cm²; JHP = {fmt(jh, 0)} kg/cm.",
            f"Qp = qc x Ap = {fmt(qt, 1)} x {fmt(ap, 1)} = {fmt(qt * ap, 0)} kg = {fmt(qt * ap * KG_TO_KN, 1)} kN.",
            f"Qs = JHP x K = {fmt(jh, 0)} x {fmt(keliling, 1)} = {fmt(jh * keliling, 0)} kg = {fmt(jh * keliling * KG_TO_KN, 1)} kN.",
            f"Qijin = Qp/{fmt(sf_p, 0)} + Qs/{fmt(sf_s, 0)} = {fmt((qt * ap / sf_p + jh * keliling / sf_s) * KG_TO_KN, 1)} kN (1 kg = 9,80665 N).",
        ]
        if skipped:
            res.warnings.append("Dilewati karena melebihi kedalaman sondir: " + "; ".join(skipped[:6]))
        qall_vals = [float(r[7].replace(",", ".")) for r in cap]
        res.summary = {"qijin_min_kn": min(qall_vals), "qijin_maks_kn": max(qall_vals)}
    else:
        res.steps.append("Daya dukung tiang tidak dihitung: bentuk, dimensi, dan kedalaman tiang belum diisi.")
    res.summary.update({"titik": len(S), "qc_maks": max(r["qc"] for s in S for r in s["rows"])})
    return res
