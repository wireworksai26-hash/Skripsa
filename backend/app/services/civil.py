"""Perhitungan data uji Teknik Sipil (laboratorium) yang deterministik: rumus tetap, tanpa LLM.

Alurnya: angka dari foto/lembar data -> dikonfirmasi pengguna -> dihitung di sini -> tabel Bab IV beserta rumus dan
contoh hitungnya. LLM hanya boleh membaca angka dari gambar (lihat `extraction_prompt`); semua hasil dihitung kode ini,
jadi tidak ada angka yang dikarang. Rumus mengikuti praktik umum uji di laboratorium (SNI/ASTM yang setara); bagian yang
bergantung pada pedoman kampus (mis. faktor konversi kubus ke silinder) dibuat parameter, bukan dikunci.
"""

import math
import re
from dataclasses import dataclass, field
from typing import Callable

MAX_ROWS = 60


class CivilError(ValueError):
    """Masukan tidak bisa dihitung. Pesannya ditampilkan apa adanya ke pengguna."""


# ---------- util ----------

def num(raw, label: str = "nilai") -> float:
    """Baca angka gaya Indonesia (koma desimal, titik ribuan). Menolak kosong, '?' dan teks."""
    t = str(raw if raw is not None else "").strip().replace(" ", "")
    if not t or t == "?":
        raise CivilError(f"{label} belum diisi")
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", t):
        return float(t.replace(".", "").replace(",", "."))
    if re.fullmatch(r"-?\d+([.,]\d+)?", t):
        return float(t.replace(",", "."))
    raise CivilError(f"{label} bukan angka: '{str(raw)[:20]}'")


def fmt(x: float, nd: int = 2) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def mean_sd(values: list[float]) -> tuple[float, float]:
    m = sum(values) / len(values)
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1)) if len(values) > 1 else 0.0
    return m, sd


@dataclass
class Result:
    tables: list[dict] = field(default_factory=list)
    steps: list[str] = field(default_factory=list)  # contoh hitung dengan angka pengguna, urut
    warnings: list[str] = field(default_factory=list)
    summary: dict = field(default_factory=dict)

    def out(self) -> dict:
        return {"tables": self.tables, "steps": self.steps, "warnings": self.warnings, "summary": self.summary}


def _rows(rows: list[dict], keys: list[str], minimum: int) -> list[dict]:
    rows = [r for r in rows if any(str(r.get(k, "")).strip() for k in keys)]
    if len(rows) < minimum:
        raise CivilError(f"Minimal {minimum} baris data diperlukan (terisi {len(rows)})")
    if len(rows) > MAX_ROWS:
        raise CivilError(f"Maksimal {MAX_ROWS} baris")
    return rows


# ---------- 1. kuat tekan beton ----------

def kuat_tekan_beton(rows: list[dict], params: dict) -> Result:
    bentuk = str(params.get("bentuk", "silinder")).lower()
    if bentuk not in ("silinder", "kubus"):
        raise CivilError("Bentuk benda uji harus silinder atau kubus")
    convert = bentuk == "kubus" and str(params.get("konversi_ke_silinder", "ya")).lower() in ("ya", "true", "1")
    factor = num(params.get("faktor_konversi", "0,83"), "Faktor konversi") if convert else 1.0
    if not 0.5 <= factor <= 1.2:
        raise CivilError("Faktor konversi di luar kewajaran (0,5-1,2); periksa pedoman kampus Anda")
    rows = _rows(rows, ["kode", "beban_kn", "dimensi_mm"], 2)

    out_rows, fcs, first = [], [], None
    for i, r in enumerate(rows, 1):
        kode = str(r.get("kode", "")).strip() or f"B{i}"
        P = num(r.get("beban_kn"), f"Beban {kode}")
        d = num(r.get("dimensi_mm"), f"Dimensi {kode}")
        if P <= 0 or d <= 0:
            raise CivilError(f"{kode}: beban dan dimensi harus lebih dari nol")
        area = math.pi / 4 * d * d if bentuk == "silinder" else d * d
        fc = P * 1000 / area
        fc_eq = fc * factor
        fcs.append(fc_eq)
        out_rows.append([kode, fmt(P, 1), fmt(area, 0), fmt(fc, 2)] + ([fmt(fc_eq, 2)] if convert else []))
        if first is None:
            sym = "π/4 × d²" if bentuk == "silinder" else "s × s"
            first = f"{kode}: A = {sym} = {fmt(area, 0)} mm²; f'c = P / A = {fmt(P * 1000, 0)} N / {fmt(area, 0)} mm² = {fmt(fc, 2)} MPa" + (
                f"; × {fmt(factor, 2)} = {fmt(fc_eq, 2)} MPa (setara silinder)" if convert else "")
    fcm, sd = mean_sd(fcs)
    fck = fcm - 1.64 * sd
    cols = ["Kode", "Beban P (kN)", "Luas A (mm²)", "Kuat tekan (MPa)"] + (["Setara silinder (MPa)"] if convert else [])
    res = Result()
    res.tables.append({
        "title": "Hasil uji kuat tekan beton", "columns": cols, "rows": out_rows,
        "note": "Rumus: f'c = P / A. " + (f"Kubus dikonversi ke silinder dengan faktor {fmt(factor, 2)}. " if convert else "") + f"n = {len(fcs)}.",
    })
    res.tables.append({
        "title": "Rekapitulasi kuat tekan beton", "columns": ["Besaran", "Nilai", "Rumus"],
        "rows": [["Kuat tekan rata-rata f'cm (MPa)", fmt(fcm), "Σ f'c / n"],
                 ["Standar deviasi s (MPa)", fmt(sd), "√[Σ(f'c − f'cm)² / (n − 1)]"],
                 ["Kuat tekan karakteristik f'c (MPa)", fmt(fck), "f'cm − 1,64 s"],
                 ["Koefisien variasi (%)", fmt(100 * sd / fcm, 1) if fcm else "-", "s / f'cm × 100"]],
        "note": "Kuat tekan karakteristik memakai fraktil 5% (k = 1,64).",
    })
    res.steps = [first or "", f"f'cm = {fmt(fcm)} MPa; s = {fmt(sd)} MPa; f'c karakteristik = {fmt(fcm)} − 1,64 × {fmt(sd)} = {fmt(fck)} MPa"]
    if len(fcs) < 3:
        res.warnings.append("Kurang dari 3 benda uji: standar deviasi dan nilai karakteristik kurang bermakna.")
    res.summary = {"fcm": round(fcm, 3), "sd": round(sd, 3), "fck": round(fck, 3), "n": len(fcs)}
    return res


# ---------- 2. analisa saringan ----------

FINE_SIEVES = [4.75, 2.36, 1.18, 0.6, 0.3, 0.15]
COARSE_SIEVES = [76.0, 38.0, 19.0, 9.5, 4.75, 2.36, 1.18, 0.6, 0.3, 0.15]


def _sieve_size(raw, label: str) -> float:
    t = str(raw).strip().lower()
    if t in ("pan", "dasar", "0"):
        return 0.0
    return num(raw, label)


def _interp_size(sizes: list[float], passing: list[float], target: float) -> float | None:
    """Ukuran butir pada persen lolos tertentu, interpolasi linear pada skala log ukuran. sizes menurun."""
    pts = [(s, p) for s, p in zip(sizes, passing) if s > 0]
    for (s1, p1), (s2, p2) in zip(pts, pts[1:]):
        lo, hi = sorted((p1, p2))
        if lo <= target <= hi and p1 != p2:
            frac = (target - p2) / (p1 - p2)
            return 10 ** (math.log10(s2) + frac * (math.log10(s1) - math.log10(s2)))
    return None


def analisa_saringan(rows: list[dict], params: dict) -> Result:
    rows = _rows(rows, ["ayakan_mm", "massa_tertahan_g"], 3)
    data = sorted(((_sieve_size(r.get("ayakan_mm"), "Ukuran ayakan"), num(r.get("massa_tertahan_g"), "Massa tertahan")) for r in rows), key=lambda x: -x[0])
    if len({s for s, _ in data}) != len(data):
        raise CivilError("Ada ukuran ayakan yang muncul dua kali")
    if any(m < 0 for _, m in data):
        raise CivilError("Massa tertahan tidak boleh negatif")
    total = sum(m for _, m in data)
    if total <= 0:
        raise CivilError("Total massa tertahan nol")
    res = Result()
    initial = str(params.get("massa_awal_g", "")).strip()
    if initial:
        w0 = num(initial, "Massa awal")
        loss = (w0 - total) / w0 * 100
        res.steps.append(f"Selisih massa awal {fmt(w0, 1)} g dan total tertahan {fmt(total, 1)} g = {fmt(loss, 2)}%")
        if abs(loss) > 1:
            res.warnings.append(f"Selisih massa {fmt(loss, 2)}% melebihi 1%: umumnya hasil perlu diulang atau massa dikoreksi.")

    cum, out_rows, passing, sizes = 0.0, [], [], []
    for s, m in data:
        pct = m / total * 100
        cum += pct
        lolos = max(0.0, 100 - cum)
        sizes.append(s)
        passing.append(lolos)
        out_rows.append(["Pan" if s == 0 else fmt(s, 2).rstrip("0").rstrip(","), fmt(m, 1), fmt(pct, 2), fmt(cum, 2), fmt(lolos, 2)])
    res.tables.append({
        "title": "Hasil analisa saringan", "columns": ["Ayakan (mm)", "Massa tertahan (g)", "Tertahan (%)", "Tertahan kumulatif (%)", "Lolos (%)"],
        "rows": out_rows, "note": f"Total massa = {fmt(total, 1)} g. Tertahan (%) = massa tertahan / total × 100; lolos = 100 − tertahan kumulatif.",
    })
    cum_by_size = {s: 100 - p for s, p in zip(sizes, passing)}
    std = COARSE_SIEVES if str(params.get("jenis_agregat", "halus")).lower() == "kasar" else FINE_SIEVES
    top = max(sizes)
    cums, missing = [], []
    for s in std:
        hit = next((c for x, c in cum_by_size.items() if abs(x - s) < 1e-6), None)
        if hit is not None:
            cums.append(hit)
        elif s > top:
            cums.append(0.0)  # ayakan lebih besar dari ukuran terbesar yang dipakai: tak ada yang tertahan
        else:
            missing.append(s)
    rows2 = []
    if not missing:
        fm = sum(cums) / 100
        rows2.append(["Modulus kehalusan (FM)", fmt(fm), "Σ tertahan kumulatif ayakan standar / 100"])
        res.summary["fm"] = round(fm, 3)
        res.steps.append(f"FM = {fmt(sum(cums), 2)} / 100 = {fmt(fm)}")
    else:
        res.warnings.append("Modulus kehalusan tidak dihitung: ayakan standar " + ", ".join(fmt(m, 2) for m in missing) + " mm belum ada pada data.")
    d10, d30, d60 = (_interp_size(sizes, passing, t) for t in (10, 30, 60))
    if d10 and d30 and d60:
        cu, cc = d60 / d10, d30 ** 2 / (d10 * d60)
        rows2 += [["D10 (mm)", fmt(d10, 3), "ukuran butir pada 10% lolos"], ["D30 (mm)", fmt(d30, 3), "ukuran butir pada 30% lolos"],
                  ["D60 (mm)", fmt(d60, 3), "ukuran butir pada 60% lolos"], ["Koefisien keseragaman Cu", fmt(cu), "D60 / D10"],
                  ["Koefisien kelengkungan Cc", fmt(cc), "D30² / (D10 × D60)"]]
        res.summary.update({"d10": round(d10, 4), "d30": round(d30, 4), "d60": round(d60, 4), "cu": round(cu, 3), "cc": round(cc, 3)})
        res.steps.append(f"Cu = D60 / D10 = {fmt(d60, 3)} / {fmt(d10, 3)} = {fmt(cu)}; Cc = D30² / (D10 × D60) = {fmt(cc)}")
    else:
        res.warnings.append("D10/D30/D60 tidak dihitung: data lolos tidak mencakup 10-60% pada ayakan yang diberikan.")
    if rows2:
        res.tables.append({"title": "Parameter gradasi", "columns": ["Besaran", "Nilai", "Rumus"], "rows": rows2, "note": "D diinterpolasi linear pada skala log ukuran butir."})
    return res


# ---------- 3. kadar air ----------

def kadar_air(rows: list[dict], params: dict) -> Result:
    rows = _rows(rows, ["kode", "massa_cawan_g", "massa_basah_g", "massa_kering_g"], 1)
    out, ws, first = [], [], None
    for i, r in enumerate(rows, 1):
        kode = str(r.get("kode", "")).strip() or f"S{i}"
        wc = num(r.get("massa_cawan_g"), f"Massa cawan {kode}")
        wb = num(r.get("massa_basah_g"), f"Massa cawan+tanah basah {kode}")
        wk = num(r.get("massa_kering_g"), f"Massa cawan+tanah kering {kode}")
        if not wc <= wk <= wb or wk == wc:
            raise CivilError(f"{kode}: urutan massa harus cawan < cawan+kering ≤ cawan+basah")
        w = (wb - wk) / (wk - wc) * 100
        ws.append(w)
        out.append([kode, fmt(wb - wk, 2), fmt(wk - wc, 2), fmt(w, 2)])
        if first is None:
            first = f"{kode}: w = (Wbasah − Wkering) / (Wkering − Wcawan) × 100 = ({fmt(wb, 2)} − {fmt(wk, 2)}) / ({fmt(wk, 2)} − {fmt(wc, 2)}) × 100 = {fmt(w, 2)}%"
    m = sum(ws) / len(ws)
    res = Result(steps=[first or "", f"Rata-rata kadar air = {fmt(m)}% (n = {len(ws)})"], summary={"w_mean": round(m, 3), "n": len(ws)})
    res.tables.append({"title": "Hasil pengujian kadar air", "columns": ["Sampel", "Massa air (g)", "Massa tanah kering (g)", "Kadar air w (%)"], "rows": out + [["Rata-rata", "", "", fmt(m)]],
                       "note": "Rumus: w = massa air / massa tanah kering × 100."})
    return res


# ---------- 4. batas Atterberg ----------

def atterberg(rows: list[dict], params: dict) -> Result:
    rows = _rows(rows, ["tes", "pukulan", "kadar_air_pct"], 4)
    bc, bp = [], []
    for r in rows:
        t = str(r.get("tes", "")).strip().upper()
        w = num(r.get("kadar_air_pct"), "Kadar air")
        if t in ("BC", "LL"):
            bc.append((num(r.get("pukulan"), "Jumlah pukulan"), w))
        elif t in ("BP", "PL"):
            bp.append(w)
        else:
            raise CivilError(f"Kolom 'tes' harus BC (batas cair) atau BP (batas plastis), bukan '{t[:10]}'")
    if len(bc) < 3 or any(n <= 0 for n, _ in bc):
        raise CivilError("Batas cair butuh minimal 3 titik (pukulan > 0, kadar air)")
    if len(bp) < 2:
        raise CivilError("Batas plastis butuh minimal 2 benda uji")
    xs = [math.log10(n) for n, _ in bc]
    ys = [w for _, w in bc]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        raise CivilError("Jumlah pukulan semua titik sama; kurva alir tidak bisa dibuat")
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    ss_tot = sum((y - my) ** 2 for y in ys)
    r2 = 1 - sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys)) / ss_tot if ss_tot else 1.0
    ll = a + b * math.log10(25)
    pl = sum(bp) / len(bp)
    pi = ll - pl
    res = Result(summary={"ll": round(ll, 3), "pl": round(pl, 3), "pi": round(pi, 3), "r2": round(r2, 4)})
    res.steps = [f"Kurva alir: w = {fmt(a)} + ({fmt(b)}) × log N, R² = {fmt(r2, 3)}", f"LL = w pada N = 25 = {fmt(a)} + ({fmt(b)}) × log 25 = {fmt(ll)}%",
                 f"PL = rata-rata {len(bp)} benda uji = {fmt(pl)}%", f"PI = LL − PL = {fmt(ll)} − {fmt(pl)} = {fmt(pi)}%"]
    res.tables.append({"title": "Hasil batas-batas Atterberg", "columns": ["Besaran", "Nilai (%)", "Cara"],
                       "rows": [["Batas cair (LL)", fmt(ll), "w pada 25 pukulan, regresi w terhadap log N"], ["Batas plastis (PL)", fmt(pl), "rata-rata kadar air benda uji"], ["Indeks plastisitas (PI)", fmt(pi), "LL − PL"]],
                       "note": f"Regresi kurva alir: w = {fmt(a)} + ({fmt(b)}) log N; R² = {fmt(r2, 3)}; {len(bc)} titik batas cair, {len(bp)} benda uji batas plastis."})
    if r2 < 0.9:
        res.warnings.append(f"R² kurva alir {fmt(r2, 2)} rendah (< 0,90): periksa titik data atau ulangi pengujian.")
    if not any(15 <= n <= 35 for n, _ in bc):
        res.warnings.append("Tidak ada titik dengan 15-35 pukulan; LL diekstrapolasi.")
    if pi < 0:
        res.warnings.append("PI negatif: LL lebih kecil dari PL, periksa data.")
    return res


# ---------- 5. CBR ----------

STD_LOAD_LBF = {2.54: 3000.0, 5.08: 4500.0}
TO_LBF = {"lb": 1.0, "lbf": 1.0, "kg": 2.2046226, "kgf": 2.2046226, "kn": 224.80894}


def _load_at(pts: list[tuple[float, float]], x: float) -> tuple[float, bool]:
    for p, l in pts:
        if abs(p - x) < 1e-6:
            return l, False
    for (p1, l1), (p2, l2) in zip(pts, pts[1:]):
        if p1 < x < p2:
            return l1 + (l2 - l1) * (x - p1) / (p2 - p1), True
    raise CivilError(f"Data penetrasi tidak mencakup {fmt(x, 2)} mm")


def cbr(rows: list[dict], params: dict) -> Result:
    unit = str(params.get("satuan_beban", "kg")).strip().lower()
    if unit not in TO_LBF:
        raise CivilError("Satuan beban harus kg, lb, atau kN")
    rows = _rows(rows, ["penetrasi_mm", "beban"], 3)
    pts = sorted((num(r.get("penetrasi_mm"), "Penetrasi"), num(r.get("beban"), "Beban")) for r in rows)
    res, vals, interp = Result(), {}, []
    for pen, std in STD_LOAD_LBF.items():
        load, was = _load_at(pts, pen)
        lbf = load * TO_LBF[unit]
        vals[pen] = lbf / std * 100
        if was:
            interp.append(pen)
        res.steps.append(f"CBR {fmt(pen, 2)} mm = beban {fmt(load, 1)} {unit} ({fmt(lbf, 0)} lbf) / {fmt(std, 0)} lbf × 100 = {fmt(vals[pen], 2)}%")
    c1, c2 = vals[2.54], vals[5.08]
    design = c1
    res.summary = {"cbr_254": round(c1, 3), "cbr_508": round(c2, 3), "cbr": round(design, 3)}
    res.tables.append({"title": "Hasil pengujian CBR", "columns": ["Penetrasi (mm)", "Beban standar (lbf)", "CBR (%)"],
                       "rows": [["2,54 (0,1 inci)", "3000", fmt(c1)], ["5,08 (0,2 inci)", "4500", fmt(c2)]],
                       "note": "CBR = beban terukur / beban standar × 100. Nilai CBR dipakai dari penetrasi 2,54 mm."
                               + (" Beban pada " + ", ".join(fmt(p, 2) for p in interp) + " mm diinterpolasi linear antara dua pembacaan terdekat." if interp else "")})
    if c2 > c1:
        res.warnings.append("CBR 5,08 mm lebih besar dari CBR 2,54 mm: standar meminta pengujian diulang; bila hasil sama, pakai CBR 5,08 mm. Koreksi kurva (titik awal cekung) belum dihitung otomatis.")
    return res


# ---------- katalog ----------

@dataclass(frozen=True)
class Calculator:
    key: str
    title: str
    purpose: str
    columns: list[tuple[str, str, str]]  # (kunci, label, satuan)
    params: list[tuple[str, str, str, list[str]]]  # (kunci, label, bawaan, pilihan)
    fn: Callable[[list[dict], dict], Result]
    read_hint: str


CALCULATORS: dict[str, Calculator] = {c.key: c for c in [
    Calculator("kuat_tekan_beton", "Kuat tekan beton", "f'c, rata-rata, standar deviasi, dan kuat tekan karakteristik dari beban hancur benda uji.",
               [("kode", "Kode benda uji", ""), ("beban_kn", "Beban hancur", "kN"), ("dimensi_mm", "Diameter (silinder) / sisi (kubus)", "mm")],
               [("bentuk", "Bentuk benda uji", "silinder", ["silinder", "kubus"]), ("konversi_ke_silinder", "Konversi kubus ke silinder", "ya", ["ya", "tidak"]), ("faktor_konversi", "Faktor konversi kubus ke silinder", "0,83", [])],
               kuat_tekan_beton, "Satu baris per benda uji. Beban hancur dalam kN (bila di lembar data dalam kg atau ton, tulis apa adanya di kolom catatan dan ubah ke kN sebelum dihitung)."),
    Calculator("analisa_saringan", "Analisa saringan (gradasi)", "Persen tertahan dan lolos, modulus kehalusan, D10/D30/D60, Cu dan Cc.",
               [("ayakan_mm", "Ukuran ayakan", "mm"), ("massa_tertahan_g", "Massa tertahan", "g")], [("jenis_agregat", "Jenis agregat", "halus", ["halus", "kasar"]), ("massa_awal_g", "Massa awal contoh (opsional)", "", [])],
               analisa_saringan, "Satu baris per ayakan, termasuk pan (tulis 'pan'). Ayakan nomor (No. 4, No. 8, ...) harus diubah ke mm sesuai lembar data."),
    Calculator("kadar_air", "Kadar air tanah", "Kadar air tiap sampel dan rata-ratanya.",
               [("kode", "Kode sampel", ""), ("massa_cawan_g", "Massa cawan", "g"), ("massa_basah_g", "Massa cawan + tanah basah", "g"), ("massa_kering_g", "Massa cawan + tanah kering", "g")], [],
               kadar_air, "Satu baris per sampel."),
    Calculator("atterberg", "Batas-batas Atterberg", "Batas cair (kurva alir pada 25 pukulan), batas plastis, dan indeks plastisitas.",
               [("tes", "Jenis tes (BC/BP)", ""), ("pukulan", "Jumlah pukulan (hanya BC)", ""), ("kadar_air_pct", "Kadar air", "%")], [],
               atterberg, "BC = batas cair (isi jumlah pukulan), BP = batas plastis (pukulan dikosongkan). Minimal 3 titik BC dan 2 benda uji BP."),
    Calculator("cbr", "CBR laboratorium", "Nilai CBR pada penetrasi 2,54 mm dan 5,08 mm.",
               [("penetrasi_mm", "Penetrasi", "mm"), ("beban", "Beban pembacaan", "")], [("satuan_beban", "Satuan beban", "kg", ["kg", "lb", "kN"])],
               cbr, "Satu baris per pembacaan penetrasi. Beban sudah dalam kg/lb/kN (bukan pembacaan dial)."),
]}


def catalog() -> list[dict]:
    return [{"key": c.key, "title": c.title, "purpose": c.purpose, "hint": c.read_hint,
             "columns": [{"key": k, "label": l, "unit": u} for k, l, u in c.columns],
             "params": [{"key": k, "label": l, "default": d, "options": o} for k, l, d, o in c.params]} for c in CALCULATORS.values()]


def calculate(kind: str, rows: list[dict], params: dict | None = None) -> dict:
    calc = CALCULATORS.get(kind)
    if not calc:
        raise CivilError("Jenis perhitungan tidak dikenal")
    p = {k: d for k, _, d, _ in calc.params if d}
    p.update({k: v for k, v in (params or {}).items() if str(v).strip()})
    return calc.fn(rows, p).out()


def extraction_prompt(kind: str) -> str:
    calc = CALCULATORS[kind]
    cols = ", ".join(f'"{k}" ({l}{", " + u if u else ""})' for k, l, u in calc.columns)
    return (
        f"Gambar ini adalah foto/pindaian lembar data uji laboratorium Teknik Sipil: {calc.title}.\n"
        f"Salin ANGKA yang tertulis pada gambar ke baris-baris tabel dengan kolom: {cols}.\n"
        "Aturan wajib:\n"
        "1. Salin apa adanya. JANGAN menghitung, membulatkan, mengoreksi, atau melengkapi angka yang tidak tertulis.\n"
        '2. Bila sebuah sel tidak terbaca, ragu, atau tidak ada, isi dengan "?" (jangan menebak).\n'
        "3. Satu baris tabel untuk satu baris data pada gambar; abaikan baris hasil hitung yang sudah ditulis (rata-rata, total) dan judul.\n"
        "4. Pertahankan satuan seperti yang tertulis di \"unit_terbaca\" bila ada petunjuknya (mis. kg, kN, mm), selain itu null.\n"
        'Tanggapi HANYA JSON: {"rows":[{' + ", ".join(f'"{k}":""' for k, _, _ in calc.columns) + '}],"unit_terbaca":null,"catatan":""}'
    )
