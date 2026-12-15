"""Jurusan khusus di dalam kategori luas. Disimpan di kolom `discipline` (bukan `domain_category`) karena batasan CHECK
pada basis data lama tidak bisa diubah. Tiap jurusan membawa panduan yang dipakai penulis, perencana visual, dan ekstraksi judul.
"""

DISCIPLINES: dict[str, dict] = {
    "TEKNIK_SIPIL": {
        "label": "Teknik Sipil",
        "title_hint": "TEKNIK_SIPIL (struktur, beton, geoteknik/tanah, transportasi, hidrologi, manajemen konstruksi)",
        # Untuk Bab III dan IV penelitian laboratorium: tanpa mengarang nomor standar atau angka uji.
        "writer": (
            "Jurusan Teknik Sipil. Bab III: jelaskan benda uji (bentuk, ukuran, jumlah, umur uji), bahan dan variasi campuran, "
            "alat, dan prosedur pengujian secara runtut. Sebut nomor standar pengujian (SNI/ASTM) HANYA bila tertulis pada rujukan "
            "atau data pengguna; bila tidak, tulis [DATA: standar pengujian yang dipakai]. Bab IV: sajikan hasil uji per benda uji "
            "lalu rata-rata, standar deviasi, dan pembahasan mengapa nilai berubah terhadap variasi. Seluruh angka hasil uji WAJIB "
            "berasal dari data pengguna atau tabel hasil hitung; jangan mengarang nilai kuat tekan, CBR, gradasi, atau batas Atterberg."
        ),
        "visual": (
            "Civil engineering topic: Chapter 3 gets a research flow diagram and a table of test specimens (code | variation | number "
            "of specimens | test age | standard [DATA]). Chapter 4 gets result tables per test (specimen | load or reading | result) and a "
            "comparison chart across variations; every measured value is [DATA: ...]."
        ),
    },
}


def label(key: str) -> str:
    return DISCIPLINES.get(key, {}).get("label", key)
