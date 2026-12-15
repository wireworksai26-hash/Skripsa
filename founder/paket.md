# Paket Skripsa: Gratis, Basic, Premium

Menggantikan tangga harga empat tingkat di `pricing.md`. Semua fitur di bawah **sudah ada di aplikasi**, kecuali yang ditandai *beta* (ada, belum diuji pada data asli) atau *segera* (belum dibangun). Penguncian per paket dan pembayaran QRIS **sudah dibangun** (`backend/app/services/plans.py`, `routers/billing.py`); kuota dan angka ada di `plans.py`. Unggah PDF pedoman kampus tetap terbuka untuk semua paket karena dipakai sebelum proyek ada.

| | **Gratis** | **Basic** | **Premium** |
|---|---|---|---|
| Untuk siapa | Mau coba dulu dan lihat hasilnya | Sudah punya data, butuh Bab IV beres | Mau naskah utuh sampai siap sidang |
| Harga normal (sekali bayar per proyek, tanpa langganan) | Rp0 | **Rp50.000** | **Rp99.000** |
| **Promo perkenalan**, 50 pembeli pertama atau sampai 31 Jan 2027 | | **Rp40.000** (hemat Rp10.000) | **Rp79.000** (hemat Rp20.000) |
| Promo paket bundel: Basic dulu, naik ke Premium | | | bayar selisih saja: Rp49.000 normal, Rp39.000 saat promo, kapan saja |

Harga tertinggi Rp99.000 atas keputusanmu. Di sisi panel simulasi, Rp99.000 berada di bawah median "mulai mahal" (Rp100.000, `pricing-curve.md`), dan Rp50.000 berada di antara titik tanpa hambatan dan titik tawar-menawar. Harga pesaing Rp9.900 sampai Rp129.000 per akses (`competitors.md`). Promo harus nyata: harga naik sungguhan pada 1 Feb 2027, tanpa harga coret palsu dan tanpa promo berulang. Tidak diuji ulang.

## Gratis: rasakan hasilnya

Yang kamu dapat:
- **1 proyek** dengan formulir lengkap, ekstraksi otomatis variabel dari judul, dan pilihan jurusan (Informatika, Teknik Sipil, Pendidikan Bahasa Inggris, Umum).
- **Templat nasional** (kuantitatif, kualitatif, analisis dokumen, R&D, PTK, studi pustaka, S2) dan struktur bab yang bisa kamu sunting.
- **Rujukan jurnal nyata** dari OpenAlex, Crossref, DOAJ, ERIC, CORE, arXiv; **DOI dicek ke Crossref**, kutipan hanya kalimat asli dari abstrak. Sampai 15 rujukan terpilih.
- **3 pilihan judul** dari rujukan yang kamu pilih.
- **Draf 2 subbab** (mis. Latar Belakang dan Rumusan Masalah) dengan sitasi yang bisa diperiksa.
- **1 set data diolah sampai jadi tabel Bab IV**: salah satu uji statistik atau satu perhitungan Teknik Sipil, lengkap dengan rumus dan contoh hitung. Boleh dari ketikan atau CSV; foto tabel dibatasi 3 foto.
- **Ekspor Word** dari yang sudah ada.
- **Pemeriksa konsistensi sitasi** dan **mode gelap, PWA, dan antrean offline**.

Yang sengaja tidak ada: draf bab penuh, panel review, revisi, slide.
Manfaatnya: kamu tahu persis apakah rumusnya cocok dengan Excelmu sebelum membayar.

## Basic: Bab IV beres (data + hitungan + sitasi)

Semua yang ada di Gratis, ditambah:
- **Data tanpa batas** untuk satu proyek: CSV, Excel (.xlsx), atau **foto tabel/lembar uji** (sampai 30 foto). Sel yang tidak terbaca ditandai `?`, kamu mencocokkan dengan lembar asli sebelum dihitung.
- **Semua kalkulator Teknik Sipil**: kuat tekan beton (karakteristik, SD, CV), analisa saringan (FM, Cu, Cc), kadar air, batas Atterberg, CBR, dengan rumus dan contoh hitung langkah demi langkah.
- **Semua uji statistik** (numpy/scipy, bukan LLM): korelasi, regresi sederhana dan berganda, chi-square, Shapiro-Wilk, Cronbach's alpha, dengan kalimat pelaporan siap tempel.
- **Hitung ulang tanpa batas** untuk set data yang sama (benda uji bertambah, angka dikoreksi).
- **Teks wawancara dan observasi dikodekan menjadi tema** dengan kutipan yang diverifikasi persis.
- **Tabel, grafik, dan diagram** per bab, termasuk saran per jenis penelitian dan diagram UML/alur.
- **Draf Bab III dan IV penuh** dengan sitasi dari rujukanmu dan penanda `[DATA: …]` untuk apa pun yang belum kamu isi (tidak ada angka karangan).
- **Rujukan tanpa batas**, impor dan ekspor BibTeX dan RIS, cek konsistensi sitasi.
- **Ekspor Word lengkap** mengikuti templat kampus, termasuk sampul, halaman judul, daftar isi/tabel/gambar, dan lampiran.
- **Riwayat versi** dengan diff dan urungkan.
- **Garansi 7 hari**: salah hitung karena rumus atau kode kami, atau sitasi yang gagal diverifikasi, diperbaiki atau dikembalikan.
- **Data awal sejak proyek dimulai** untuk yang sudah lolos sempro dan langsung masuk Bab III-IV.

Manfaatnya: Bab IV yang angkanya bisa kamu jelaskan ke dosen langkah demi langkah.

## Premium: naskah utuh sampai sidang

Semua yang ada di Basic, ditambah:
- **Draf seluruh bab (I sampai V)** dalam bahasa Indonesia atau Inggris, lengkap dengan judul bab dan subbab, tanpa batas panjang subbab; tulis ulang bagianmu sendiri tanpa kehilangan versi lama.
- **Panel review kritis**: Guardrail (duplikasi, kelengkapan, rujukan, kejujuran data) dan Advisor berbasis rubrik dengan batas skor, plus daftar yang bisa diperbaiki satu klik per subbab.
- **Komentar pembimbing diterapkan sebagai revisi**, dapat diurungkan.
- **Revisi dari foto coretan dosen** *(beta)*: foto halaman, tanda dibaca dan dicocokkan ke subbab, kamu memilih mana yang dipakai. Belum diuji pada foto coretan asli, jadi dilabeli beta.
- **Tautan baca-saja untuk dosen pembimbing** dengan komentar per subbab.
- **Slide sidang (.pptx)** dari naskah.
- **Simulasi pertanyaan penguji dan latihan menjawab**.
- **Cek kemiripan** terhadap rujukanmu.
- **Tabel visual dan diagram otomatis** untuk semua bab, dengan rencana visual per jenis penelitian.
- **Dukungan prioritas** (balasan dalam 1 hari kerja, janji yang bisa kita tepati sendirian) dan akses lebih dulu ke fitur baru.
- **Lampiran metode perhitungan** *(segera)*: satu halaman rumus, langkah, dan asumsi untuk dibawa ke bimbingan.

Manfaatnya: kamu datang ke bimbingan dan sidang dengan naskah, data, review, dan slide yang sudah terperiksa.

## Mengapa pembagiannya begini

| Prinsip | Penerapan |
|---|---|
| Gratis harus membuktikan hasil, bukan memberi semuanya | Satu set data selesai sampai tabel; draf bab penuh berbayar |
| Biaya LLM terbesar ada di draf bab dan review, bukan di rumus | Rumus dan hitung ulang (murah) ada di Basic; draf seluruh bab dan review ada di Premium |
| Pembeli utama pasca-sempro butuh Bab IV | Basic dibangun di sekitar data, hitungan, dan sitasi |
| Takut ditolak dosen | Premium memuat review, revisi, tautan dosen, dan sidang |
| Tidak menjanjikan hal yang tak bisa dikendalikan | Garansi hanya untuk hitungan dan sitasi; tidak ada janji ACC |

## Biaya dan margin per paket (perkiraan, belum ada tagihan nyata)

Dasar: biaya terukur per subbab dan per foto, serta tarif dan kurs perkiraan (`cfo.md`, `cfo-sources.md`). Angka di bawah memakai biaya langsung yang dibekukan, sehingga harga rendah terlihat sedikit lebih buruk dari kenyataan (biaya QRIS dan cadangan garansi aslinya ikut mengecil).

| paket | harga | biaya langsung | kontribusi per paket |
|---|---:|---:|---:|
| Basic normal | Rp50.000 | Rp13.887 | **Rp36.113 (72%)** |
| Basic promo | Rp40.000 | Rp13.887 | Rp26.113 (65%) |
| Premium normal | Rp99.000 | Rp30.600 sampai Rp45.600* | **Rp53.400 sampai Rp68.400 (54% sampai 69%)** |
| Premium promo | Rp79.000 | Rp30.600 sampai Rp45.600* | Rp33.400 sampai Rp48.400 (42% sampai 61%) |

\* Biaya LLM Rp25.000 sampai Rp40.000 (draf 20 sampai 30 subbab, panel review, revisi, dengan cadangan 100%; **tebakan terbuka**, ukur satu proyek penuh dengan `SKRIPSI_USAGE_LOG`) ditambah Rp5.643 untuk QRIS dan cadangan garansi.

Dampaknya: titik impas biaya tetap Rp300.000 per bulan menjadi sekitar **9 paket Basic** atau **5 sampai 6 paket Premium** per bulan (hitungan kasar dari kontribusi di atas). Premium promo masih untung, tetapi marginnya tipis bila biaya LLM mendekati Rp40.000; kalau pengukuran menunjukkan itu, naikkan promo Premium ke Rp89.000 atau pangkas kuota draf. Dengan harga tertinggi Rp99.000, kontribusi satu paket lebih kecil dari rencana awal paket Bab IV tunggal (Rp85.113), jadi pendapatan tahun 1 di `cfo.md` tidak berlaku lagi; ulangi `/founder-cfo` setelah biaya Premium terukur.

## Yang belum ada untuk menjalankannya

Penagihan QRIS; kunci fitur dan kuota per paket di server dan UI; halaman harga di aplikasi; alur garansi; kebijakan privasi dan syarat layanan; lampiran metode perhitungan; uji akurasi foto asli (tertulis di `launch.md`).
