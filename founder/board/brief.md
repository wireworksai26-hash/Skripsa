# Brief untuk dewan: Skripsa

Anda tidak bisa melihat percakapan; ini seluruh bahan Anda. Bahasa Indonesia boleh, memo ditulis Inggris atau Indonesia sesuai kebiasaan lensa Anda, tetapi konsisten.

## Bisnisnya

- **Apa**: Skripsa, PWA generator skripsi multi-agent. Mahasiswa mengisi satu formulir, memilih judul, menarik rujukan jurnal nyata (DOI diverifikasi ke Crossref, kutipan stabilo selalu kalimat asli dari abstrak), lalu agen menulis draf per subbab dengan sitasi yang bisa diperiksa, dan hasilnya diekspor `.docx` sesuai format kampus. Produk sudah berjalan (Next.js 15 + FastAPI + SQLite, di-deploy ke Railway). Belum berbayar.
- **Untuk siapa**: mahasiswa S1 (dan sebagian S2) di Indonesia yang mengerjakan skripsi. Pendiri tunggal.
- **Sudah ada di produk**: alur 6 langkah (inisiasi, judul, rujukan, draf, visual & data, review & ekspor); rujukan dari OpenAlex/Crossref/DOAJ/ERIC/CORE/arXiv; templat nasional (kuantitatif, kualitatif, analisis dokumen, R&D, PTK, studi pustaka, S2) atau unggah PDF pedoman kampus; dua bahasa; data penelitian sendiri untuk Bab IV dengan uji statistik deterministik (korelasi, regresi, chi-square, Shapiro-Wilk, Cronbach alpha) dan pengkodean tema wawancara; tabel/grafik/diagram; slide sidang `.pptx`; pemeriksa konsistensi sitasi; komentar pembimbing yang bisa diterapkan sebagai revisi (input teks); panel review kritis (Guardrail deterministik, Advisor berbasis rubrik, Examiner) dengan skor yang sengaja ketat; simulasi pertanyaan sidang; tautan baca-saja untuk dosen pembimbing; impor/ekspor BibTeX/RIS; PWA dengan mode offline.
- **Prinsip produk**: tanpa data karangan; bila LLM atau sumber gagal, tampil galat yang jelas, bukan teks pengganti; angka yang tidak ada di draf ditolak; tempat data yang belum ada diberi penanda `[DATA: ...]`. Pernyataan resmi: "Draf adalah bahan bimbingan awal, bukan jasa joki."
- **Biaya yang diketahui**: LLM tugas berat memakai NVIDIA NIM endpoint gratis (beberapa model sering antre lebih dari 30 detik, model cadangan kurang andal), dengan cadangan Groq dan Gemini; sumber rujukan API terbuka. Belum ada angka biaya per skripsi. Belum ada angka pengguna, konversi, atau kesediaan membayar.

## Ide tambahan yang diajukan pendiri

1. **Mode "Lanjut Bab 3-4"** untuk mahasiswa yang sudah lolos seminar proposal: masukkan data proyek di awal, bukan hanya CSV tetapi juga gambar/scan lewat OCR dan jenis data lain.
2. **Multi-jurusan**: tambah Teknik lain dan jurusan lain; produk dibuat per jurusan (templat, rujukan, uji, dan istilah khusus tiap jurusan).
3. **Mode revisi**: mahasiswa memotret/memindai revisi hardcopy (dosen mencoret-coret draf); chatbot menyorot bagian yang dicoret, lalu memperbaiki hasilnya.
4. **Berbayar dengan pendekatan Result as a Service (RaaS)**: pelanggan membayar untuk hasil (bab jadi, revisi beres, sitasi terverifikasi), bukan untuk akses atau token. Harga dibuat per paket. Keputusan yang dicari: berapa harga tiap paket dan paket apa saja.

## Yang tidak diketahui (jangan dikarang)

Ukuran pasar, harga pesaing (joki skripsi, alat AI lain, layanan olah data SPSS), kesediaan membayar mahasiswa, biaya LLM per bab bila memakai endpoint berbayar, tingkat keberhasilan OCR tulisan tangan dosen, kebijakan kampus soal AI. Sebut sebagai pertanyaan terbuka dan sebut skill mana yang menjawabnya.
