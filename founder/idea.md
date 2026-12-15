# Skripsa (kode proyek: SkripsiPWA / SkripsiAI)

- What it is: PWA generator skripsi multi-agent: mahasiswa mengisi satu formulir, memilih judul, menarik rujukan jurnal nyata (DOI diverifikasi), lalu agen menulis draf per subbab dengan sitasi yang bisa diperiksa dan mengekspor `.docx` sesuai format kampus. Sudah jalan (Next.js + FastAPI), belum berbayar.
- Who it is for: mahasiswa S1 (dan sebagian S2) di Indonesia yang sedang mengerjakan skripsi. Rencana segmen baru: yang sudah lolos sempro dan lanjut ke Bab III dan IV, per jurusan (mulai Informatika, lalu Teknik lain dst).
- What it sells, at what price: HARGA BELUM DITETAPKAN, ini yang diputuskan. Pendekatan: Result as a Service (bayar untuk hasil: bab jadi, revisi beres, sitasi terverifikasi, bukan akses atau token). Harga dibuat per paket.
- Where and how: online (PWA), dipakai sendiri oleh mahasiswa; hasil diekspor `.docx` dan `.pptx`. Cara menemukan pelanggan belum ditentukan.
- Budget and constraints: pendiri tunggal (mahasiswa/pengembang), tanpa anggaran iklan yang disebut. Biaya LLM saat ini memakai endpoint gratis (NVIDIA NIM, Groq, Gemini) dengan antrean dan batas; sumber rujukan memakai API terbuka. Produk memposisikan diri "bahan bimbingan awal, bukan jasa joki". Prinsip: tanpa data karangan, galat jelas lebih baik daripada konten palsu, sitasi harus nyata.

## Ide tambahan yang sedang dipertimbangkan

1. Mode "Lanjut Bab 3-4" untuk yang sudah sempro: masukkan data proyek di awal, bukan hanya CSV tetapi juga gambar/scan (OCR) dan jenis data lain.
2. Multi-jurusan: Teknik lain dst, dibuat per jurusan (templat, rujukan, uji, istilah khusus tiap jurusan).
3. Mode revisi: unggah foto/scan revisi hardcopy (dosen mencoret-coret draf), chatbot menyorot bagian yang dicoret, lalu memperbaiki hasilnya.
4. Penetapan harga per paket dengan Result as a Service.

## Yang sudah ada di produk (dari README)

Alur 6 langkah, rujukan nyata dari 6+ sumber, templat kampus (termasuk unggah PDF pedoman), dua bahasa, data penelitian sendiri untuk Bab IV (statistik deterministik numpy/scipy, pengkodean tema wawancara), tabel/grafik/diagram, slide sidang (.pptx), pemeriksa konsistensi sitasi, komentar pembimbing yang bisa diterapkan sebagai revisi (teks), panel review kritis (Guardrail + Advisor + Examiner), simulasi sidang, tautan baca-saja untuk dosen, impor/ekspor BibTeX/RIS, PWA offline.
