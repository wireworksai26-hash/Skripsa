# Skripsa (kode proyek: SkripsiPWA / SkripsiAI) · Business plan

**Verdict: Profitable**

- ✓ Each paket Bab IV lengkap earns $85113.00 before fixed costs (86% contribution).
- ✓ Year 1 operating profit: $4,187,840.
- ✓ Break-even is 1 paket Bab IV lengkaps a day against a capacity of 200.
- ✓ 8 of 20 simulated buyers buy (40%, the bar is 25%).

| key number | |
| --- | ---: |
| Price | $99000.00 a paket Bab IV lengkap |
| Profit margin at plan | 61% per paket Bab IV lengkap |
| Break-even | 1 paket Bab IV lengkaps a day |
| Year 1 operating profit | $4,187,840 |
| Startup spend | $1,000,000 |
| Cash needed before it pays for itself | $1,268,059 |
| Startup money earned back | month 8 |
| Buyer panel | 8 buy · 12 pass |

## The idea

- What it is: PWA generator skripsi multi-agent: mahasiswa mengisi satu formulir, memilih judul, menarik rujukan jurnal nyata (DOI diverifikasi), lalu agen menulis draf per subbab dengan sitasi yang bisa diperiksa dan mengekspor `.docx` sesuai format kampus. Sudah jalan (Next.js + FastAPI), belum berbayar.
- Who it is for: mahasiswa S1 (dan sebagian S2) di Indonesia yang sedang mengerjakan skripsi. Rencana segmen baru: yang sudah lolos sempro dan lanjut ke Bab III dan IV, per jurusan (mulai Informatika, lalu Teknik lain dst).
- What it sells, at what price: HARGA BELUM DITETAPKAN, ini yang diputuskan. Pendekatan: Result as a Service (bayar untuk hasil: bab jadi, revisi beres, sitasi terverifikasi, bukan akses atau token). Harga dibuat per paket.
- Where and how: online (PWA), dipakai sendiri oleh mahasiswa; hasil diekspor `.docx` dan `.pptx`. Cara menemukan pelanggan belum ditentukan.
- Budget and constraints: pendiri tunggal (mahasiswa/pengembang), tanpa anggaran iklan yang disebut. Biaya LLM saat ini memakai endpoint gratis (NVIDIA NIM, Groq, Gemini) dengan antrean dan batas; sumber rujukan memakai API terbuka. Produk memposisikan diri "bahan bimbingan awal, bukan jasa joki". Prinsip: tanpa data karangan, galat jelas lebih baik daripada konten palsu, sitasi harus nyata.

### Ide tambahan yang sedang dipertimbangkan

1. Mode "Lanjut Bab 3-4" untuk yang sudah sempro: masukkan data proyek di awal, bukan hanya CSV tetapi juga gambar/scan (OCR) dan jenis data lain.
2. Multi-jurusan: Teknik lain dst, dibuat per jurusan (templat, rujukan, uji, istilah khusus tiap jurusan).
3. Mode revisi: unggah foto/scan revisi hardcopy (dosen mencoret-coret draf), chatbot menyorot bagian yang dicoret, lalu memperbaiki hasilnya.
4. Penetapan harga per paket dengan Result as a Service.

### Yang sudah ada di produk (dari README)

Alur 6 langkah, rujukan nyata dari 6+ sumber, templat kampus (termasuk unggah PDF pedoman), dua bahasa, data penelitian sendiri untuk Bab IV (statistik deterministik numpy/scipy, pengkodean tema wawancara), tabel/grafik/diagram, slide sidang (.pptx), pemeriksa konsistensi sitasi, komentar pembimbing yang bisa diterapkan sebagai revisi (teks), panel review kritis (Guardrail + Advisor + Examiner), simulasi sidang, tautan baca-saja untuk dosen, impor/ekspor BibTeX/RIS, PWA offline.

## Summary

**Apa itu.** Alat bantu untuk mahasiswa Teknik Sipil (lalu statistik) pasca-sempro: foto lembar data uji, cocokkan angka, dihitung dengan rumus tetap menjadi tabel Bab IV dengan contoh hitung, plus sitasi yang diverifikasi. Mahasiswa tetap penulisnya.

**Vonis (dihitung `compile.py`): Profitable**, dengan syarat yang jujur di bawah. Margin kontribusi 86% (Rp85.113 per paket pada Rp99.000), impas 3,5 paket per bulan, laba operasi tahun 1 Rp4.187.840, 8 dari 20 pembeli simulasi membeli (40%).

**Mengapa vonis ini lemah.** Laba tahun 1 bergantung pada ramp 0,05 sampai 0,4 paket per hari (sekitar 92 paket setahun) yang **saya tebak**; belum ada pengguna nyata. Panel adalah pembeli simulasi (batas atas), setiap segmen kurang dari delapan orang, dan panel v2 memakai model berbeda dan harga yang dicantumkan di pitch (`offer.md`). Dengan volume 50% laba tahun 1 hanya Rp293.920 dan modal tidak kembali dalam setahun.

**Dewan dan panel sepakat:** tawaran lebar harus dipersempit ke satu hasil (Bab IV Teknik Sipil); jangan menjanjikan "bab jadi" atau ACC dosen; kepercayaan (bukti dosen menerima) adalah penghalang terbesar, bukan harga. **Tidak sepakat:** panel menerima Rp99.000 hanya bila coba gratis cocok dengan Excel; pesaing menjual akses semua fitur Rp9.900 sampai Rp129.000 sehingga harga akses tidak bisa dilawan.

**Risiko terbesar:** OCR coretan dosen dan foto lembar asli belum diuji pada foto nyata. Tindakan: uji 10 mahasiswa, ambang 90% sel terbaca benar sebelum menagih.

**Modal awal:** sekitar Rp1,3 juta sebelum balik modal (`cfo.md`); semuanya perkiraan.

**Yang dikerjakan minggu ini:** minta 10 mahasiswa Teknik Sipil membawa lembar uji asli dan foto; ukur akurasi dan kecocokan dengan Excel mereka. Tanpa itu tidak ada angka lain yang layak dipercaya.

## What the board said

### 1. Suara

**3 fund if, 0 pass. Skor rata-rata 5,0 / 10** (Offers 5, Monopoly 4, Product 6).

Tidak ada yang menolak, tetapi tidak ada yang bilang "danai sekarang". Semua menjawab: *produknya nyata, permintaannya belum terbukti, dan tawarannya terlalu lebar.*

### 2. Risiko yang disebut lebih dari satu anggota (paling atas)

1. **Tawaran melebar tanpa satu hal yang dikuasai** (Offers, Monopoly, Product). Empat ide tambahan ditumpuk di atas daftar fitur yang sudah panjang, dan tak satu pun diuji. Multi-jurusan berarti kerja linear per jurusan, bukan skala.
2. **"Bukan joki" bertabrakan dengan "bab jadi"** (Offers, Product). Paket RaaS yang dijual sebagai "bab jadi" terlihat seperti joki dengan nama lain. Kebijakan kampus soal AI belum diketahui (juga disebut Monopoly sebagai risiko distribusi).
3. **Hasil yang dijual bergantung pada dosen dan kampus** (Offers, Product): "revisi beres" dan "ACC" bukan hasil yang dikendalikan produk.
4. **OCR tulisan tangan dosen belum terbukti** (ketiganya). Model gratis antre lebih dari 30 detik dan model cadangan kurang andal. Janji "menyorot yang dicoret" yang gagal lebih buruk daripada tidak ada fitur.
5. **Tidak ada bukti permintaan dan distribusi** (Offers, Monopoly): belum ada pengguna, konversi, atau pembayaran; jalur ke 100 pelanggan pertama belum ada.
6. **Biaya per hasil tidak diketahui, sehingga jaminan tidak bisa dibiayai** (Offers; Monopoly dan Product menunjuk skill yang sama).

Risiko tambahan satu anggota: tidak ada penghalang peniru di bulan keenam karena verifikasi sitasi bertumpu pada API terbuka (Monopoly).

### 3. Syarat gabungan (daftar centang untuk skill berikutnya)

- [ ] Pilih **satu jurusan dan satu tahap** sebagai pasar pertama; multi-jurusan ditunda sampai terbukti (Monopoly, Offers, Product). → keputusan pendiri
- [ ] Tulis **pitch satu kalimat** dan pilih satu momen sebelum membangun (Product).
- [ ] **Uji satu paket yang hasilnya bisa diverifikasi** (sitasi terverifikasi atau Bab IV dari data sendiri) pada pembeli nyata dengan harga nyata. Tahan paket "bab jadi" dan "revisi beres" (Offers). → /founder-launch
- [ ] **Jaminan hanya atas hal yang dikendalikan produk** (misalnya sitasi yang gagal diverifikasi diperbaiki gratis atau dikembalikan per item), ditetapkan setelah biaya dihitung (Offers). → /founder-cfo
- [ ] **Harga berpatokan pada harga jasa pengganti dan kesediaan membayar, bukan biaya akses**; uji dengan harga dua kali lipat sebelum diturunkan (Offers). → /founder-competitors, /founder-consumer, /founder-pricing
- [ ] **Uji OCR dengan foto coretan dosen asli** dari beberapa mahasiswa sebelum menjanjikan "menyorot". Versi minimal: mahasiswa mengonfirmasi teks coretan, lalu alur revisi yang ada berjalan (Product, Monopoly, Offers).
- [ ] **Integritas sebagai alur**, bukan kalimat: penanda `[DATA: ...]`, jejak bagian yang ditulis mesin, konfirmasi mahasiswa; nama paket tanpa kata "bab jadi" (Product, Offers).
- [ ] **Uji perbandingan tertulis melawan chatbot generik** pada tugas yang sama, ambang "10x" ditetapkan sebelum uji (Monopoly). → /founder-consumer
- [ ] **Satu jalur distribusi nyata** dengan pelanggan pertama yang membayar, sebelum menambah fitur (Monopoly). → /founder-marketing, /founder-launch
- [ ] Catat **data per disiplin sebagai aset**, termasuk izin penggunaannya (Monopoly).
- [ ] Tentukan posisi terhadap **kebijakan kampus soal AI** dan kata "joki" di setiap kemasan (Offers).

Pertanyaan terbuka yang belum bisa dijawab dewan: harga pesaing dan jasa pengganti (/founder-competitors); kesediaan membayar dan hasil yang paling dihargai (/founder-consumer); biaya LLM/OCR per bab dan margin per paket (/founder-cfo).

### 4. Perbedaan pendapat yang dipertahankan

- **Apakah mode revisi adalah intinya atau ditunda.** Product melihat momen revisi (malam setelah bimbingan, hardcopy dicoret) sebagai momen terkuat dan menawarkan pitch "mengubah coretan revisi dosen menjadi perbaikan draf yang sitasinya bisa kamu periksa", dengan versi minimal tanpa OCR otomatis. Monopoly dan Offers menunda mode revisi sampai OCR teruji pada coretan nyata dan lebih dulu menjual paket yang hasilnya bisa diverifikasi.
- **Bab 3-4 sebagai pasar atau sebagai fitur yang dibekukan.** Monopoly menjadikan mahasiswa pasca-sempro Bab 3-4 sebagai pasar pertama yang wajar; Product membekukan *OCR data* Bab 3-4 (CSV sudah ada) dan tetap pada satu jenis input. Keduanya bisa benar bersama: pasarnya pasca-sempro, inputnya CSV dulu.
- **Apa yang dijual per hasil.** Offers: sitasi terverifikasi dan Bab IV dari data sendiri. Product: revisi dan sitasi terverifikasi. Irisannya sitasi terverifikasi, dan itu juga yang oleh Monopoly dinilai satu-satunya kandidat keunggulan yang bisa diukur.
- **Seberapa kuat keunggulannya.** Product menyebutnya kerajinan yang sulit ditiru cepat; Monopoly menyebut chatbot generik dengan pencarian bisa meniru sebagian besar. Itu sebabnya skor Monopoly terendah (4) dan uji perbandingan masuk syarat.

### 5. Versi terkuat yang bisa dilihat dewan

Bukan "generator skripsi untuk semua jurusan dengan harga per bab". Versi yang bisa didanai: **satu jurusan, satu tahap (pasca-sempro, Bab 3-4), satu hasil yang bisa diperiksa pembeli sendiri**: sitasi terverifikasi dan Bab IV dari data sendiri (CSV dulu), dengan jaminan terbatas pada hal yang dikendalikan produk (sitasi yang gagal diverifikasi diperbaiki atau dikembalikan per item). Mode revisi lewat foto coretan dosen adalah kandidat paket kedua dan, bila OCR terbukti, kandidat pitch utama, tetapi dimulai dari versi minimal (mahasiswa mengonfirmasi teks coretan). Integritas ("bukan joki") dirancang sebagai alur yang terlihat, dan nama paket menjual hasil yang diperiksa, bukan "bab jadi". Ini lebih sempit daripada yang diajukan, dan dewan mengatakannya terus terang: RaaS tetap dipakai, tetapi sebagai cara mengemas dan menjamin hasil, bukan sebagai alasan melebarkan fitur. Harga per paket belum bisa ditetapkan dari memo dewan; itu butuh /founder-competitors, /founder-consumer, /founder-cfo, lalu /founder-pricing.

## The competition

Dibaca 15 Des 2026 dari sumber publik. Setiap angka ada tautannya di `competitors.csv`. Yang tidak ditemukan ditulis tidak ditemukan.

### Temuan terpenting

**Ada pesaing langsung dengan fitur hampir sama, harga sangat murah, dan memakai nama yang nyaris sama dengan nama kerja proyek ini.**

[SkripsiAI (skripsiai.com)](https://skripsiai.com/harga) menjual akses lewat harga: gratis, **Kilat Rp9.900 (24 jam), Bulanan Rp39.000 (30 hari), Semester Rp129.000 (6 bulan)**. Semua paket berbayar membuka semua fitur; bedanya hanya lama aktif. Halaman itu menyatakan harga ini berlaku sejak 4 Desember 2026 (harga lama Rp69.000/bulan dan Rp299.000/semester sudah tidak berlaku, jadi mereka sedang menurunkan harga). Tidak ada perpanjangan otomatis.

Fiturnya mencakup BAB 1-5, ekspor Word sesuai format kampus, olah data (SPSS, SEM-PLS, EViews), transkrip wawancara, cek sitasi, cek kemiripan, **revisi dari catatan dosen**, PPT, latihan sidang dengan penguji AI, dan artikel jurnal Sinta. Referensi disebut diambil dari Crossref dan OpenAlex, sama seperti Skripsa. Nama kerja proyek ini di memori kita juga "SkripsiAI"; nama dagang README-nya "Skripsa". Pakai nama "SkripsiAI" untuk produk berbayar akan membingungkan dan berisiko sengketa nama; cek merek sebelum itu (`/founder-brand`).

### Tabel (urut dari yang paling langsung bersaing)

| Pesaing | Tipe | Harga barang yang sebanding | Sumber, tanggal |
|---|---|---|---|
| [SkripsiAI](https://skripsiai.com/harga) | Langsung | Gratis; Rp9.900/24 jam; Rp39.000/30 hari; Rp129.000/6 bulan | situs resmi, dibaca 15 Des 2026 |
| [Skripsita AI](https://www.skripsita.com/en) | Langsung | Paket Flash, Bulanan, Semester, Tahunan; **harga rupiah tidak terbaca** (dimuat skrip); gratis 5 chat AI | situs resmi, dibaca 15 Des 2026 |
| [SkripsiBagus, SEVIMA](https://sevima.com/?p=31521) | Tidak langsung (hanya persiapan sidang) | Rp100.000 / Rp300.000 / Rp500.000 per bulan | tanggal halaman tidak tampil |
| Joki, Tasikmalaya ([JPNN](https://www.jpnn.com/news/bayar-rp-1-juta-skripsi-beres)) | Pengganti hasil | Rp1 juta - Rp3,5 juta per skripsi | 4 Nov 2014 |
| Joki daring ([Antara](https://jogja.antaranews.com/berita/348937/skripsi-pesanan-bisa-dibeli-lewat-online)) | Pengganti hasil | Rp4,5 juta per skripsi; bab 1 dan 2 Rp800 ribu, bab 3 sampai 5 Rp700 ribu | 10 Okt 2017 |
| Joki, Bandung ([detik](https://news.detik.com/spotlight/d-6365931/di-balik-dapur-bisnis-joki-skripsi)) | Pengganti hasil | Rp1 juta per bab, tambah Rp500 ribu bila dikebut | 24 Okt 2022 |
| Fastwork ([Republika](https://ekonomi.republika.co.id/berita/sh7zvm370/jasa-joki-tugas-sekolah-dan-kuliah-marak-seberapa-cuan)) | Pengganti hasil | Rp350 ribu "jasa pengerjaan skripsi dan tugas akhir" (cakupan tidak disebut) | 26 Jul 2024 |
| Jasa edit format ([Mojok](https://mojok.co/terminal/jasa-edit-skripsi-solusi-cuan-tanpa-melanggar-aturan/)) | Tidak langsung | Rp35 ribu - Rp100 ribu | 30 Jul 2024 |
| Bimbingan personal ([Mojok](https://mojok.co/liputan/kampus/jasa-bimbingan-penyelamat-mahasiswa-depresi-karena-skripsi/)) | Tidak langsung | sekitar Rp100 ribu per jam (satu pembimbing) | tanggal tidak diperiksa |
| Lab uji ([UPT Lab Bina Marga](https://sippn.menpan.go.id/images/article/temp/SK%20Standar%20Pelayanan%20UPT%20Lab%20Bina%20Marga%202024-20240620092029.pdf)) | Bukan pesaing; biaya pembeli Sipil | kuat tekan kubus Rp120.000, silinder Rp135.000 per benda (min 3); CBR Rp221.000 per uji | 2024 |

Tidak ditemukan: harga rupiah jasa olah data skripsi (hanya dolar di Fiverr/Khamsat, tidak dipakai), tarif Thesistant BINUS (halaman tidak terbaca), harga Skripsita, dan ulasan pelanggan SkripsiAI atau Skripsita.

### Rentang harga

- **Akses AI (benda yang sama dengan produk saat ini):** terendah Rp9.900, tengah Rp39.000, tertinggi Rp129.000 (tiga paket SkripsiAI; Skripsita tidak diketahui). Per bulan efektifnya sekitar Rp21.500 pada paket semester.
- **Hasil lewat manusia (joki), skripsi utuh:** Rp1 juta sampai Rp4,5 juta, tetapi sumbernya 2014-2022. Per bab Rp700 ribu sampai Rp1 juta. Harga hari ini tidak terverifikasi.
- **Layanan sempit:** edit format Rp35 ribu-Rp100 ribu; simulasi sidang Rp100 ribu-Rp500 ribu per bulan; bimbingan sekitar Rp100 ribu per jam.

Jurangnya besar: akses AI berharga puluhan ribu, hasil lewat manusia jutaan. Harga berbasis hasil bisa berada di antaranya, tetapi hanya bila pembeli melihat hasilnya sebagai lebih dekat ke manusia daripada ke langganan.

### Peta posisi (teks)

Sumbu: **harga bagi pembeli** (rendah ke tinggi) dan **siapa yang menanggung hasil** (pembeli sendiri ke penyedia).

- Rendah, pembeli yang menanggung: SkripsiAI, Skripsita (akses murah, "kamu tetap penulisnya"; tidak ada jaminan hasil, refund hanya untuk salah tagih atau layanan tak bisa diakses).
- Menengah, pembeli yang menanggung: SkripsiBagus (Rp100-500 ribu/bulan), bimbingan per jam.
- Tinggi, penyedia yang menanggung: joki (Rp1-4,5 juta). Ini satu-satunya yang menjual hasil, tetapi melanggar integritas akademik.
- **Kuadran kosong dari yang saya baca: harga menengah, penyedia menanggung sebagian hasil yang bisa diperiksa, dengan cara yang sah.** Ini bukan jaminan tidak ada pemain di sana; saya hanya tidak menemukannya.

### Keluhan

Tidak ada ulasan pelanggan SkripsiAI atau Skripsita yang bisa saya baca (tidak ditemukan di halaman publik yang dibuka). Yang ada hanya keluhan pada kategori, bukan pada produk tertentu, dari blog kampus (bukan studi): referensi AI sering fiktif dan baru ketahuan saat dosen memeriksa daftar pustaka, dengan risiko sidang dan hilangnya kepercayaan pembimbing ([Masoem University](https://masoemuniversity.ac.id/?p=173089), [Masoem University](https://masoemuniversity.ac.id/?p=183525), [BINUS Malang](https://binus.ac.id/malang/?p=14797)). Tema ini **tipis**: sumber blog, tanpa hitungan, tanpa kutipan pelanggan. Pesaing langsung sudah menjawabnya dengan klaim "daftar pustaka dari sumber yang bisa dicek" dan "cek sitasi", jadi sitasi terverifikasi saja bukan pembeda lagi.

### Celah

Berdasarkan yang saya baca, tiga kandidat, dari yang paling kuat buktinya:

1. **Bukti hasil, bukan klaim.** SkripsiAI dan Skripsita sama-sama mengklaim sitasi bisa dicek, tetapi tidak ada yang dari halaman yang saya baca menjual jaminan atas hasilnya; refund SkripsiAI hanya untuk salah tagih atau gangguan layanan. Skripsa sudah punya buku bukti sitasi, DOI diverifikasi, kutipan stabilo dari abstrak, dan pemeriksa konsistensi. Itu bisa dijadikan jaminan per item (sitasi yang gagal diverifikasi diperbaiki atau dikembalikan). Bukti: halaman harga SkripsiAI. Kelemahan: ini klaim posisi yang harus dibuktikan dengan uji, dan pesaing bisa menambah jaminan serupa.
2. **Data teknik dari foto.** Olah data pesaing yang tersurat adalah SPSS, SEM-PLS, EViews, kuesioner, asumsi klasik, regresi: alat ilmu sosial dan ekonomi. Dari halaman yang dibaca, tidak ada hitungan uji laboratorium Teknik Sipil (kuat tekan, gradasi, Atterberg, CBR) dan tidak ada pembacaan foto lembar data. Skripsa sudah punya itu untuk lima uji. Kelemahan: pasar satu jurusan lebih kecil dan pesaing bisa menambah.
3. **Revisi dari foto coretan hardcopy.** SkripsiAI memberi "revisi dari catatan dosen" dan mengujinya dengan "file Word (2 catatan)"; Skripsita menyebut revisi dari catatan dosen. Tidak ada yang menyebut membaca foto hardcopy. Kelemahan: belum ada bukti OCR coretan asli bekerja; ini masih hipotesis.

Kesimpulan jujur: **bersaing pada harga akses tidak mungkin.** Pesaing sudah di Rp9.900-Rp129.000 dan baru menurunkan harga. Satu-satunya jalan yang terlihat adalah harga berbasis hasil yang lebih tinggi per transaksi di segmen sempit (satu jurusan, satu tahap), dengan jaminan yang bisa diperiksa.

### Ancaman

- **SkripsiAI**: sudah punya pengguna, harga rendah, dan fitur sebagian besar sama. Ia bisa menambah jaminan sitasi atau modul jurusan paling cepat, karena infrastrukturnya (Crossref, OpenAlex, format kampus) sama. Cara mencegah: tidak ada yang permanen; keunggulan harus datang dari jurusan yang dikuasai dan data uji yang tidak mudah ditiru.
- **Chatbot umum dengan pencarian**: gratis dan tahu bahasa Indonesia; jawaban atas "kenapa bayar" harus berupa bukti dan jaminan, bukan kemampuan menulis.
- **Kebijakan kampus soal AI**: satu larangan menutup saluran; belum diketahui.

### Yang belum diketahui dan skill penjawabnya

- Harga Skripsita, tarif olah data rupiah, dan harga joki hari ini: perlu penelusuran manual (Instagram, marketplace) yang tidak bisa saya buka.
- Kesediaan membayar per hasil: `/founder-consumer` (simulasi, bukan bukti nyata).
- Biaya per hasil: `/founder-cfo`.

## The buyer panel

**8 buy · 12 pass** (40% buy) out of 20 simulated buyers. Seed 773419, so the same cards can be dealt again.

These are simulated buyers, not customers. Use this to find objections and weak spots, then confirm the big ones with real people before you spend.

### By segment

| group | buyers | buy rate |
| --- | ---: | ---: |
| Mahasiswa yang sambil bekerja paruh waktu atau penuh | 4 | 50%  (thin) |
| Mahasiswa dengan beasiswa atau uang saku ketat | 4 | 50%  (thin) |
| Mahasiswa Informatika atau teknik lain pasca-sempro (uang saku bulanan) | 5 | 40%  (thin) |
| Mahasiswa Teknik Sipil pasca-sempro (uang saku bulanan) | 7 | 29%  (thin) |

### By buying behaviour

| group | buyers | buy rate |
| --- | ---: | ---: |
| Pernah mempertimbangkan joki | 2 | 100%  (thin) |
| Dikejar tenggat | 4 | 75%  (thin) |
| Hemat ketat | 3 | 67%  (thin) |
| Takut ditolak dosen | 3 | 33%  (thin) |
| Baca ulasan dan tanya teman angkatan | 3 | 0%  (thin) |
| Pemburu gratisan | 5 | 0%  (thin) |

### By income

| group | buyers | buy rate |
| --- | ---: | ---: |
| Rp1,970,000 and up | 7 | 43%  (thin) |
| Rp1,478,000 to Rp1,970,000 | 7 | 43%  (thin) |
| under Rp1,478,000 | 6 | 33%  (thin) |

### Why they pass

| reason | buyers | in their words |
| --- | ---: | --- |
| trust | 6 | "Saya belum pernah dengar ada teman angkatan yang pakai Skripsa dan lulus dengan hasil ini. Layanannya baru, jadi saya tidak mau bayar sebelum ada bukti dari orang yang sudah sidang, meski harganya murah." (P005) · "Aku masih bisa hitung pakai Excel dan minta bantuan teman di grup angkatan. Bayar Rp99.000 untuk angka yang tetap harus aku cocokkan ulang di Excel terasa percuma, apalagi dari alat baru yang belum aku kenal." (P009) |
| price | 5 | "Uang saku saya pas-pasan dan saya biasa minta tolong teman atau senior dulu. Saya cuma akan pakai versi gratisnya; kalau buntu baru saya pikir bayar, itu pun cuma sekali." (P006) · "Uang saku saya sekitar Rp1.058.000 sebulan dan sudah habis untuk kos, makan, dan fotokopi. Paket Rp99.000 atau Rp49.000 per uji terasa berat, apalagi saya belum tahu apakah hasilnya cocok dengan Excel saya sebelum bayar." (P010) |
| need | 1 | "Kayaknya berguna, tapi saya sudah bisa pakai ChatGPT dan Excel buat ngecek hitungan, dan uang saku saya tidak banyak. Lagi pula paket ini paling siap untuk Teknik Sipil dan uji statistik, sedangkan saya Informatika, jadi saya belum tahu apakah ini cocok buat saya." (P004) |

### Why they buy

| reason | buyers | in their words |
| --- | ---: | --- |
| need | 4 | "Aku lagi di Bab 4 dan data uji beton sudah ada, jadi butuh hitungan yang bisa aku cocokkan dengan Excel. Harga Rp79.000 sekali bayar masih lebih murah dari nanya joki, dan hitung ulang tanpa batas itu yang bikin aku mau coba dulu." (P002) · "Data saya masih di kertas lab dan sidang sudah dekat, jadi menghitung ulang berhari-hari itu yang bikin pusing. Kalau Rp79.000 bisa memangkas itu dan hitungannya bisa saya cocokkan dengan Excel, saya rasa worth it, apalagi sudah ada coba gratis dulu." (P007) |
| trust | 2 | "Yang bikin saya takut itu angka salah di Bab IV dan dosen menolak. Kalau hasil hitungnya bisa saya cocokkan dengan Excel sebelum bimbingan, Paket Bab IV Rp99.000 masih terasa wajar dibanding risiko revisi berulang." (P001) · "Saya sudah kapok sama ChatGPT yang bikin referensi fiktif, jadi yang saya cari itu rumus yang bisa saya cocokkan sendiri di Excel dan DOI yang benar-benar ada. Kalau uji gratisnya beneran jalan untuk data uji beton saya, Rp79.000 sekali bayar masih masuk akal dibanding saya nyewa joki." (P003) |
| timing | 2 | "Bab 4 saya harus masuk bimbingan dalam dua minggu dan datanya masih di lembar tulisan tangan dan Excel, jadi menghemat berhari-hari itu lebih berharga buat saya. Harga perkenalan Rp79.000 untuk satu paket masih bisa saya sisihkan dari uang saku, tapi saya cuma mau beli setelah hasil coba gratis saya cocok dengan Excel." (P015) · "Bab 4 saya sudah harus jadi sebelum bimbingan dan jadwal sidang makin dekat, jadi kalau hitungan Excel-nya bisa saya cocokkan sendiri dan hemat berhari-hari, Rp79.000 masih terasa wajar. Saya cuma mau mencoba satu paket dulu, tidak langsung berlangganan." (P018) |

### What would flip a no

- Kalau jurusan Informatika sudah didukung dan hasil uji coba gratisnya bisa dicocokkan dengan Excel tanpa ribet.
- Ada teman atau senior angkatan yang sudah pakai untuk datanya sendiri dan lulus sidang dengan tabel dari sini.
- Kalau gratisnya cukup untuk seluruh Bab IV, atau kalau saya sudah mentok dan tidak ada teman yang bisa membantu sebelum deadline bimbingan.
- Kalau hasil coba gratisnya cocok persis dengan hitunganku di Excel dan rujukannya bisa aku cek sendiri ke jurnal aslinya.
- Hasil dari satu set data gratis cocok persis dengan hitungan Excel saya dan dosen pembimbing saya tidak keberatan memakai hasil dari aplikasi ini; baru kemudian saya mau bayar harga perkenalan Rp79.000.
- Hasil uji gratis saya cocok dengan Excel, dan ada contoh tertulis bahwa tabel seperti ini sudah diterima dosen di kampus.
- Seorang senior atau teman seangkatan yang sudah memakainya untuk data sipil seperti kuat tekan atau CBR, dan Bab IV-nya sudah lolos sidang dengan hasil dari alat ini.
- Kalau jurusan Informatika sudah didukung dan saya bisa memakai coba gratis untuk data saya sendiri sampai jadi tabel sebelum bayar.
- Ada senior atau teman yang sudah lulus memakai Paket Bab IV ini dan dosen pembimbingnya menerima tabelnya tanpa revisi besar.
- Kalau dosen pembimbing saya secara tertulis menerima hasil hitung dari alat ini dan saya bisa membayar satu jenis uji saja sesuai kebutuhan Bab 4.
- Kalau ada contoh nyata mahasiswa yang sudah dipakai di bimbingan dan dosennya tidak mempermasalahkan, atau hasil uji gratis saya cocok persis dengan Excel saya.
- Kalau hasil satu set data gratis saya ternyata cocok dengan Excel dan rumusnya bisa saya tunjukkan di bimbingan, dan saya memang sudah mentok di Bab 4 dengan data yang tidak bisa saya olah sendiri.

Buyers say they would buy **1.0 times** in the first month on average.

20 buyers gave all four price answers. Run founder-pricing's van_westendorp.py on the answers folder.

## Pricing

Berdasarkan `competitors.md`, panel pembeli simulasi (20 pembeli, bukan pelanggan nyata), `pricing-curve.md`, dan `cfo.md`. Semua rupiah.

### Keputusan

**Dasar penetapan harga: hasil per paket, sekali bayar per proyek, bukan akses per bulan.** Pesaing langsung sudah menjual akses semua fitur seharga Rp9.900 sampai Rp129.000 (SkripsiAI), jadi bersaing di harga akses tidak mungkin. Skripsa menjual hasil yang bisa diperiksa dan dijamin.

| Paket | Harga uji | Hasil yang dibeli | Ada di produk hari ini |
|---|---:|---|---|
| **Coba** | Rp0 | 1 set data diolah sampai tabel Bab IV, dengan rumus dan contoh hitung, dan 1 tabel bisa diekspor ke Word | Ya (perlu batas kuota di server) |
| **Paket Uji** | **Rp49.000** | 1 set data uji (satu jenis uji, mis. kuat tekan beton atau gradasi) menjadi tabel Bab IV lengkap rumus, contoh hitung, ekspor Word, hitung ulang tanpa batas untuk set itu | Ya (5 uji Sipil, statistik) |
| **Paket Bab IV** | **Rp99.000** | Semua set data satu proyek, sitasi terverifikasi untuk Bab IV (DOI dicek, kutipan dari abstrak asli), hitung ulang tanpa batas sampai sidang, garansi hasil | Ya, kecuali penagihan dan garansi |
| **Paket Sampai Sidang** | **Rp149.000** | Paket Bab IV + draf Bab III dan IV dengan sitasi + slide sidang + latihan pertanyaan sidang. Mode revisi dari foto coretan dosen ditambahkan hanya setelah lolos uji akurasi | Sebagian; mode revisi foto belum ada |

Harga utama yang diuji dengan pembeli nyata adalah **Paket Bab IV Rp99.000**. Nama paket sengaja tidak memakai "bab jadi": yang dijual adalah hasil hitung dan sitasi yang bisa diperiksa.

**Garansi** (hanya atas hal yang dikendalikan produk, sesuai syarat dewan): hasil hitung yang salah karena rumus atau kode Skripsa diperbaiki gratis atau dikembalikan; sitasi yang gagal diverifikasi diganti atau dikembalikan per item, dalam 7 hari. Tidak menjanjikan ACC dosen atau lulus. Panel menunjukkan garansi tidak cukup melawan ketakutan "dosen sudah mencoret": yang menolong adalah bukti nyata (lihat di bawah).

### Mengapa Rp99.000

- **Rentang yang bisa diterima (panel):** Rp29.550 sampai Rp149.400. Titik tanpa hambatan terkecil (OPP) Rp29.550; titik tawar-menawar seimbang (IPP) **Rp75.450**; batas atas (PME) **Rp149.400**. Median jawaban: terlalu murah Rp25.000, bagus Rp59.000, mulai mahal **Rp100.000**, terlalu mahal Rp175.000.
- **Rp99.000** berada di atas IPP dan tepat di bawah median "mulai mahal". Rp149.000 yang diuji di panel berada di batas atas (PME): hanya 4 dari 20 pembeli simulasi membeli, semuanya dengan syarat "coba gratis dulu".
- **Pesaing:** akses AI Rp9.900 sampai Rp129.000 per 24 jam sampai 6 bulan; joki Rp700 ribu sampai Rp1 juta per bab (data 2017-2022, tidak diverifikasi hari ini); olah data rupiah tidak ditemukan; lab uji Rp120.000 sampai Rp135.000 per benda uji. Rp99.000 berada jauh di bawah hasil lewat manusia dan di atas langganan, yang masuk akal hanya bila hasilnya terbukti lebih terpercaya, bukan lebih banyak fiturnya.
- **Margin (CFO):** kontribusi Rp85.113 per paket (86%); impas 3,5 paket per bulan. Pada Rp79.000 kontribusi Rp65.113 (82%); pada Rp49.000 Rp35.113 (72%).
- **Rp49.000 untuk Paket Uji** menjawab keberatan "tidak cukup uang saku" dan keinginan bayar per bagian; ia berada di antara OPP dan IPP. Bayar per hasil kecil juga menjadi jalan masuk ke Paket Bab IV.

### Peringatan jujur

- Panel menolak: **16 dari 20 menolak** pada Rp149.000. Alasan teratas: harga terhadap uang saku (8), kepercayaan (5), kebiasaan memakai Excel/ChatGPT gratis (3). Tidak ada pembeli dengan uang saku di bawah Rp1,48 juta yang membeli. Panel condong setuju, jadi angka ini batas atas permintaan.
- Informatika dan teknik lain: **0 dari 5 membeli**, sebagian karena contoh uji (beton, CBR) tidak cocok bidangnya. Pasar pertama yang masuk akal tetap Teknik Sipil sampai ada alasan lain.
- Pesaing bisa menurunkan harga atau menambah jaminan kapan saja.

### Tawaran pembukaan

**Harga perkenalan Rp79.000 untuk Paket Bab IV, untuk 50 pembeli pertama atau sampai 31 Januari 2027 (mana yang lebih dulu); naik ke Rp99.000 pada 1 Februari 2027.** Tidak ada harga "dulu Rp...": Rp99.000 adalah harga yang akan ditagih. Tidak ada diskon berulang. Tujuannya mengumpulkan bukti pertama (lulus dosen), bukan melatih orang menunggu diskon.

### Yang diuji dengan pembeli nyata

Tujuan: dua harga di dalam rentang, pada pembeli Teknik Sipil sungguhan.

1. Dua halaman daftar tunggu yang identik kecuali harga Paket Bab IV: **Rp79.000** dan **Rp99.000**; pembagian acak lewat dua tautan berbeda yang dibagikan ke grup angkatan yang berbeda.
2. Lalu pra-penjualan (QRIS, bisa dikembalikan penuh) hanya bagi yang menyelesaikan percobaan gratis.
3. **Aturan keputusan, ditetapkan sebelum uji:** harga dianggap lolos bila minimal **5 dari 30 pengguna yang menyelesaikan percobaan gratis** membayar. Bila kedua harga lolos, pakai Rp99.000. Bila hanya Rp79.000 lolos, pakai Rp79.000 dan uji ulang Rp89.000. Bila keduanya gagal, jangan turunkan harga dulu: periksa apakah alasannya kepercayaan (bukti dosen menerima) atau uang saku.
4. Ukur juga: berapa persen foto yang terbaca benar tanpa koreksi; berapa persen hasil diterima dosen pembimbing. Dua angka ini lebih penting daripada harga.

### Keberatan harga teratas dari panel (kata pembeli simulasi, bukan testimoni)

1. "Rp149.000 itu hampir sepersepuluh uang saku sebulan saya, dan data kuesioner saya di Excel masih bisa saya olah sendiri atau minta tolong teman pakai SPSS gratis. Saya paling cuma coba yang gratis dulu satu set data." (P007)
2. "Rp149 ribu itu hampir seperlima uang bulananku, padahal Excel dan ChatGPT gratis sudah bisa hitung kuat tekan atau CBR. Aku coba gratis satu set data dulu, tapi belum tentu bayar." (P008)
3. "Hitung kuat tekan atau CBR bisa saya lakukan sendiri pakai Excel dan ChatGPT, dan itu gratis. Alat baru yang minta Rp149 ribu, saya belum percaya." (P009)

Yang membalik jawaban "tidak" (diulang paling sering): percobaan gratis yang benar-benar menghitung data sendiri sampai selesai dan cocok dengan Excel; teman atau senior sejurusan yang sudah memakai dan lulus; format tabel yang terbukti diterima dosen; harga di bawah Rp75.000 sampai Rp100.000; bayar patungan atau per bagian. Semua ini sudah tercermin dalam tangga di atas.

### Syarat sebelum menagih sungguhan

- Uji akurasi baca foto pada foto lembar data asli (belum dilakukan).
- Batas kuota Coba di server, penagihan (QRIS), dan alur garansi belum dibangun.
- Cek nama dagang "SkripsiAI": pesaing memakai nama itu (`/founder-brand`).

## The offer

Metode: lensa Offers (ringkasan kerangka terbitan, bukan kata penulisnya). Bahan mentah: keberatan panel (`panel/results.md`), celah pesaing (`competitors.md`), biaya (`cfo.md`).

### 1. Daftar masalah pembeli (dari kata mereka)

| # | Masalah | Fase | Sumber |
|---|---|---|---|
| 1 | Rp149.000 terasa besar terhadap uang saku (8 dari 16 penolak) | sebelum | panel |
| 2 | "Excel dan ChatGPT gratis sudah bisa hitung" | sebelum | panel |
| 3 | Belum percaya alat baru; belum ada senior yang pakai dan lulus (5) | sebelum | panel |
| 4 | Takut angka salah atau sitasi palsu ketahuan saat bimbingan | sebelum | panel |
| 5 | Tidak tahu hasilnya cocok dengan hitungan manual atau tidak | sebelum | panel |
| 6 | Daftar uji terkesan khusus Sipil, tidak cocok data jurusan lain (Informatika 0 dari 5) | sebelum | panel |
| 7 | Tulisan tangan di lembar lab sulit diketik ulang | selama | panel |
| 8 | AI salah baca angka dan tidak ketahuan | selama | masuk akal, uji sendiri |
| 9 | Format tabel tidak sama dengan format kampus | selama | panel |
| 10 | Data berubah (benda uji ditambah): hitung ulang dari nol | selama | idea |
| 11 | Dosen bertanya "rumusnya dari mana" | sesudah | panel |
| 12 | ChatGPT mengarang rujukan | sebelum | panel + pesaing |
| 13 | Dosen mencoret dan minta revisi sesudah paket dibeli | sesudah | board |
| 14 | Bila sistem salah hitung, siapa yang bertanggung jawab | sesudah | board |
| 15 | Belum tentu punya data siap, baru mau coba | sebelum | panel |
| 16 | Pembayaran: tidak punya kartu, mahasiswa memakai QRIS dan e-wallet | selama | umum |
| 17 | Takut dituduh joki | sesudah | board |
| 18 | Lab menolak hitungan yang tidak mengikuti standar | sesudah | masuk akal, belum diuji |

### 2. Solusi, nilai bagi pembeli dan biaya kami (1 sampai 5)

| masalah | solusi | nilai | biaya | status |
|---|---|---:|---:|---|
| 1, 15 | Coba gratis 1 set data sampai tabel; paket per jenis uji Rp49.000 | 5 | 2 | produk ada; batas kuota belum |
| 2, 5 | Contoh hitung langkah demi langkah dan rumus pada tiap hasil, agar bisa dicocokkan dengan Excel | 5 | 1 | ada |
| 3 | Bukti nyata: uji dengan 10 mahasiswa, tampilkan hasilnya hanya dengan izin tertulis mereka | 5 | 3 | belum ada, bukan karangan |
| 4, 12 | Setiap DOI dicek ke Crossref, kutipan dari abstrak asli; sitasi gagal diganti | 5 | 2 | ada |
| 7, 8 | Foto dibaca, sel ragu bertanda ?, pengguna wajib mencocokkan dengan lembar asli | 4 | 2 | ada |
| 9 | Ekspor tabel ke Word mengikuti templat kampus | 3 | 1 | sebagian ada |
| 10 | Hitung ulang tanpa batas untuk set data itu | 4 | 1 | ada |
| 11 | "Lampiran metode perhitungan" satu halaman: rumus, langkah, asumsi, dari mana setiap angka | 4 | 2 | belum dibangun (bahan sudah ada) |
| 13 | Revisi dari foto coretan dosen, hanya dibuka setelah lulus uji akurasi | 4 | 3 | dibangun, belum diuji pada foto asli |
| 14 | Garansi atas hal yang kami kendalikan (lihat di bawah) | 5 | 2 | belum ada alurnya |
| 16 | QRIS | 3 | 1 | belum ada |
| 17 | Jejak yang kelihatan: bagian mana dari mesin dan mana dari penulis, penanda [DATA: ...] | 4 | 1 | sebagian ada |
| 6 | Katakan terang-terangan: mulai dari Teknik Sipil dan statistik; jurusan lain belum | 3 | 0 | pesan, bukan fitur |
| 18 | Standar pengujian tidak dikarang; ditulis [DATA: standar pengujian] sampai pengguna mengisi | 3 | 0 | ada |

Dipangkas karena nilai rendah atau biaya tinggi: konsultasi pribadi, jaminan ACC dosen, "bab jadi", cek kemiripan sendiri (pesaing sudah punya).

### 3. Susunan tawaran

**Nama:** *Paket Bab IV: hitungan yang bisa kamu jelaskan ke dosen.*

**Inti (hasil, bukan bahan):** data ujimu menjadi tabel Bab IV dengan rumus dan contoh hitung yang bisa dicek, plus sitasi yang diverifikasi. Kamu tetap penulisnya.

**Bonus (masing-masing mematahkan satu keberatan):**
1. *Lampiran metode perhitungan* (masalah 11). **Perlu dibangun; jangan dijanjikan sebelum ada.**
2. *Hitung ulang tanpa batas* sampai sidang (masalah 10). Ada.
3. *Cek silang Excel*: ekspor lembar langkah yang bisa ditempel ke Excel untuk membandingkan hasil (masalah 2, 5). **Belum ada**; tahap awal cukup contoh hitung di layar.

**Garansi** (hanya hal yang dikendalikan produk): kesalahan hitung akibat rumus atau kode kami diperbaiki gratis atau dikembalikan; sitasi yang gagal diverifikasi diganti atau dikembalikan per item; berlaku 7 hari setelah pembayaran. Tidak menjanjikan ACC dosen atau kelulusan. Syaratnya jelas: berlaku bila angka yang kamu cocokkan dengan lembar asli sama dengan yang masuk.

Biaya garansi (CFO, `cfo.md`): cadangan 5% = Rp4.950 per paket pada Rp99.000. Bila 15% pembeli mengklaim pengembalian penuh, kontribusi turun sekitar Rp9.900 per paket (86% menjadi sekitar 76%). Masih untung. Bila 40% mengklaim, kontribusi turun sekitar Rp34.650 per paket; masih positif tetapi itu tanda produk bermasalah, bukan model bisnis.

**Urgensi (yang benar):** harga perkenalan Rp79.000 untuk 50 pembeli pertama atau sampai 31 Januari 2027; setelah itu Rp99.000. Tanggal itu nyata dan harga naik sungguhan. Tidak ada hitung mundur palsu.

### 4. Persamaan nilai (1 sampai 10; perkiraan saya, bukan data)

| unsur | sebelum (pitch-v1) | sesudah | yang menggerakkan |
|---|---:|---:|---|
| Hasil yang diimpikan | 6 | 7 | Paket menyebut hasil: tabel Bab IV yang bisa dijelaskan ke dosen |
| Keyakinan akan berhasil | 4 | 6 | Cek silang dengan hitungan manual, coba gratis dengan datamu, garansi per hal; masih rendah sampai ada bukti dosen menerima |
| Waktu sampai hasil | 6 | 7 | Foto lembar dibaca dalam detik sampai menit; pembeli masih harus mencocokkan sel |
| Usaha dan pengorbanan | 5 | 6 | Harga Rp79.000 sampai Rp99.000 dan harga per uji Rp49.000; masih ada kerja mencocokkan angka |

### 5. Uji ulang dengan panel kecil

Lihat bagian "Hasil uji ulang" di bawah (ditulis setelah panel dijalankan).

### Hasil uji ulang (panel kecil, seed sama 773419)

| | pitch v1 (Rp149.000, tanpa tangga harga) | pitch v2 (tangga Rp49k/Rp99k, perkenalan Rp79k, cek Excel, garansi per hal) |
|---|---:|---:|
| Membeli | 4 dari 20 (20%) | **8 dari 20 (40%)** |
| Teknik Sipil (7) | 29% | 29% |
| Informatika/teknik lain (5) | 0% | 40% |
| Uang saku ketat (4) | 0% | 50% |
| Pemburu gratisan (5) | 0% | 0% |
| Baca ulasan/tanya teman (3) | 0% | 0% |

Alasan menolak berubah: harga turun dari alasan terbesar (8) ke 5; **kepercayaan naik ke alasan terbesar (6)**. Semua pembeli yang menolak karena kepercayaan meminta hal yang sama: teman atau senior yang sudah memakai dan lulus, atau dosen yang menerima formatnya. Itu tidak bisa dijawab dengan tawaran; hanya dengan bukti nyata.

**Batas kejujuran angka ini.** (1) Pitch v2 mencantumkan harga Rp49.000, Rp79.000, dan Rp99.000, sehingga jawaban harga panel menempel pada angka itu (median "mulai mahal" Rp99.000, "bagus" Rp49.000): kurva Van Westendorp v2 (`pricing-curve-v2.md`: PME sekitar Rp99.270, IPP sekitar Rp78.994) **tidak boleh dipakai sebagai bukti harga**, hanya v1 yang tidak terjangkar oleh harga yang ditawarkan. (2) Panel v2 dijalankan dengan model sub-agen "haiku" sedangkan model panel v1 tidak tercatat, jadi perbandingan 20% ke 40% bisa sebagian berasal dari perbedaan model dan harga yang lebih rendah, bukan hanya tawaran. (3) Dua puluh pembeli simulasi, setiap segmen kurang dari delapan orang, dan model cenderung setuju: ini batas atas. Gerakannya (harga turun sebagai penghalang, kepercayaan naik) lebih bisa dipercaya daripada angka 40%.

## The numbers

Dihitung 15 Des 2026 dengan `unit_economics.py` dari `founder/numbers.json`. Rupiah, sebelum pajak. Bukan nasihat keuangan, pajak, atau hukum; akuntan perlu memeriksa struktur usaha dan pajak sebelum uang bergerak.

### Catatan CFO

**Margin.** Pada harga Rp99.000, satu paket menyisakan **Rp85.113 (86%)** setelah biaya langsungnya sendiri. Biaya langsung hanya Rp13.887: LLM Rp8.244 (Rp1.003 baca foto + Rp3.119 draf + Rp4.122 cadangan), QRIS Rp693, cadangan garansi Rp4.950. Margin tinggi karena hitungan memakai rumus tetap, bukan LLM. Ini sebab "hasil dihitung kode" juga murah.

**Titik impas.** Biaya tetap Rp300.000/bulan, jadi impas **3,5 paket per bulan** (0,12 per hari). Alat menampilkan "1 a day" karena membulatkan pecahan; angka rupiah per bulan di tabel tahun pertama benar.

**Garis yang harus diawasi: volume, bukan harga.** Semua hasil tahun pertama bertumpu pada ramp 0,05 ke 0,4 paket per hari (total sekitar 92 paket dalam 12 bulan). **Ramp ini tebakan saya, bukan data**: belum ada pengguna atau lalu lintas. Bukti dari panel hanya: 4 dari 20 pembeli simulasi membeli pada Rp149.000 (20%), masing-masing 1 pembelian di bulan pertama. Panel simulasi condong setuju, jadi 20% adalah batas atas, dan kelompok yang membeli hanya 4 orang. Dengan konversi nyata sekian persen dari pengguna coba gratis (belum diketahui), 92 paket berarti kira-kira 460 pengguna coba bila konversi 20%, 920 bila 10%, atau 4.600 bila 2% (hitungan, bukan perkiraan permintaan).

Hasil bila volume berubah, harga Rp99.000 (alat, `--volume`):

| skenario | laba operasi tahun 1 | modal kembali | kas yang dibutuhkan |
|---|---:|---|---:|
| Rencana | Rp4.187.840 | bulan 8 | Rp1.268.059 |
| Volume 50% | Rp293.920 | tidak dalam tahun 1 | Rp1.721.216 |
| Volume 150% | Rp8.081.759 | bulan 6 | Rp1.108.496 |

**Harga (volume rencana sama, hanya harga yang berubah; ini mengabaikan bahwa harga lebih rendah biasanya menambah volume):**

| harga | kontribusi/paket | laba operasi tahun 1 | modal kembali |
|---|---:|---:|---|
| Rp49.000 | Rp35.113 (72%) | -Rp387.160 | tidak dalam tahun 1 |
| Rp79.000 | Rp65.113 (82%) | Rp2.357.840 | bulan 10 |
| Rp99.000 | Rp85.113 (86%) | Rp4.187.840 | bulan 8 |
| Rp149.000 | Rp135.113 (91%) | Rp8.762.840 | bulan 6 |

**Kas.** Sebelum balik modal dibutuhkan sekitar **Rp1,3 juta** pada Rp99.000 (Rp1 juta startup plus kerugian dua bulan awal). Itu kecil; risiko sebenarnya bukan uangnya melainkan apakah ada pembeli.

**Tiga cara memperbaiki margin atau hasil** (angka dari alat, bukan tebakan):
1. Naikkan harga dari Rp79.000 ke Rp99.000: laba tahun 1 naik dari Rp2.357.840 ke Rp4.187.840 (+Rp1.830.000) pada volume sama. Kendalanya permintaan; panel menaruh "mulai mahal" di median Rp100.000.
2. Naikkan volume 50%: laba tahun 1 dari Rp4.187.840 ke Rp8.081.759. Satu-satunya jalur adalah distribusi (lihat marketing), bukan biaya.
3. Hilangkan cadangan LLM 100% (Rp4.122) bila pengukuran biaya nyata dari penagihan berbayar menunjukkan panggilan ulang kecil: menambah kontribusi Rp4.122 per paket (hitungan langsung, belum diuji).

**Biaya LLM, penting.** Saat ini model utama memakai endpoint NVIDIA NIM gratis; angka biaya di atas memakai harga **Groq berbayar** sebagai acuan (Qwen3.8-27B: $0,80 per juta token masukan, $4,00 per juta keluaran, dari laporan pihak ketiga, tidak diverifikasi di situs Groq). Kurs Rp16.500 per dolar adalah perkiraan saya. Bila memakai Gemini 3.8 Flash: tarif perkenalan $0,75 / $3,75 berlaku hanya sampai 31 Des 2026, lalu menjadi dua kali lipat per 1 Jan 2027 menurut sumber yang sama; dengan itu biaya LLM kira-kira dua kali lipat, tetap di bawah Rp17.000 per paket dan tidak mengubah kesimpulan.

**Syarat dewan soal uang** (`founder/board.md`): jaminan hanya atas hal yang dikendalikan produk dan dibiayai CFO: **terpenuhi secara angka** (cadangan 5% = Rp4.950 per paket; jika refund 15% maka kontribusi turun sekitar Rp9.900, masih 76%). Syarat "harga berpatokan pada pesaing dan konsumen, diuji dua kali lipat": belum terpenuhi (lihat `pricing.md`). Syarat "satu paket terjual berulang pada pembeli nyata": belum.

**Yang tidak dihitung:** waktu pendiri (tidak dibayar), pajak, pemasaran berbayar, dukungan pelanggan, biaya lab (ditanggung pembeli), kemungkinan pindah ke server lebih besar, dan PPN bila usaha menjadi PKP.

### Keluaran alat (angka rupiah; kolom "a day" pembulatan alat, lihat catatan)

#### Unit economics: Skripsa: Paket Bab IV (olah data uji + sitasi terverifikasi), rupiah

Every number below comes from the input file. Nothing is looked up or guessed.

### One paket Bab IV lengkap

| line | per paket Bab IV lengkap |
| --- | ---: |
| Price | Rp99,000 |
| LLM: baca foto lembar data (20 panggilan, ukuran terukur 15 Des 2026, harga Groq berbayar) | -Rp1,003 |
| LLM: draf 6 subbab Bab IV (token terukur per subbab, harga Groq berbayar) | -Rp3,119 |
| LLM: cadangan 100% untuk panggilan ulang, gagal, dan panel review (perkiraan) | -Rp4,122 |
| QRIS: biaya MDR 0,7% dari harga | -Rp693 |
| Cadangan garansi: 5% penjualan diperbaiki atau dikembalikan (perkiraan) | -Rp4,950 |
| **Contribution** (what each paket Bab IV lengkap leaves to pay the fixed costs) | **Rp85,113** (86%) |

### The margin that matters

Fixed costs: Rp300,000 a month (Hosting server, basis data, domain, email (perkiraan) Rp300,000).

- **Break-even: 1 paket Bab IV lengkaps a day.** Below that you lose money every month.
- **Profit margin at your plan** (0 a day): **61%** of every sale, after every cost.
- Capacity: 200 a day.

### Year 1, month by month

| month | paket Bab IV lengkaps a day | revenue | profit | cumulative (after Rp1,000,000 startup) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | Rp148,500 | -Rp172,330 | -Rp1,172,330 |
| 2 | 0 | Rp237,600 | -Rp95,729 | -Rp1,268,059 |
| 3 | 0 | Rp356,400 | Rp6,407 | -Rp1,261,652 |
| 4 | 0 | Rp475,200 | Rp108,542 | -Rp1,153,110 |
| 5 | 0 | Rp594,000 | Rp210,678 | -Rp942,432 |
| 6 | 0 | Rp742,500 | Rp338,348 | -Rp604,085 |
| 7 | 0 | Rp891,000 | Rp466,017 | -Rp138,068 |
| 8 | 0 | Rp980,100 | Rp542,619 | Rp404,551 |
| 9 | 0 | Rp1,069,200 | Rp619,220 | Rp1,023,771 |
| 10 | 0 | Rp1,188,000 | Rp721,356 | Rp1,745,128 |
| 11 | 0 | Rp1,188,000 | Rp721,356 | Rp2,466,484 |
| 12 | 0 | Rp1,188,000 | Rp721,356 | Rp3,187,840 |

- **Year 1 operating profit: Rp4,187,840** on Rp9,058,500 of revenue.
- After the Rp1,000,000 startup spend: Rp3,187,840.
- Startup money earned back: month 8.
- Cash you need before it pays for itself: **Rp1,268,059**.

### What if

| scenario | margin at plan | break-even a day | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | 61% | 1 | Rp4,187,840 |
| Price -10% | 56% | 1 | Rp3,281,990 |
| Volume -20% | 54% | 1 | Rp2,630,272 |
| Unit costs +15% | 59% | 1 | Rp3,997,240 |

No red flags in these numbers. They are only as good as the inputs: check every cost against a real quote.

## Marketing

### Posisi
**Untuk mahasiswa Teknik Sipil yang data labnya sudah ada dan Bab IV belum jadi:** angka dihitung dengan rumus tetap, ada contoh hitung yang bisa dicocokkan dengan Excel sebelum bimbingan, dan setiap sitasi diperiksa ke Crossref. Bukan "AI menulis skripsimu".
Tidak bersaing di akses murah (pesaing Rp9.900 sampai Rp129.000, `competitors.md`); bersaing di **hasil yang bisa dipertanggungjawabkan**.

### Keberatan panel dan jawabannya (pesan harus menjawab satu per satu)
| keberatan (panel v2) | jawaban dalam pesan | bukti yang dibutuhkan |
|---|---|---|
| Belum ada senior yang pakai dan lulus (6 penolak) | Tunjukkan contoh hitung terbuka yang bisa dicek; jangan klaim "sudah dipakai" sebelum benar | 10 pengguna awal + izin tertulis untuk dikutip |
| Excel dan ChatGPT gratis sudah cukup | "Cocokkan dengan Excelmu sendiri": hasil yang sama, plus tabel Bab IV dan sitasi terverifikasi | halaman demo tanpa daftar |
| Uang saku terbatas | Rp0 untuk 1 set data; Rp49.000 per jenis uji | tangga harga di `pricing.md` |
| Dosen belum tentu menerima | Katakan terang: kami tidak menjanjikan itu; rumus dan langkah bisa dijelaskan sendiri | lampiran metode perhitungan (belum dibangun) |
| Jurusan saya bukan Sipil | Katakan: sekarang siap Teknik Sipil dan uji statistik | tidak perlu bukti, cukup jujur |

### Saluran (tempat target benar-benar ada; semua perlu dicek, belum ada data jangkauan)
1. Grup WhatsApp dan Telegram angkatan Teknik Sipil (satu orang dari tiap kampus sebagai pengguna awal).
2. TikTok dan Instagram Reels: video "foto lembar uji tekan, jadi tabel Bab IV dalam 3 menit" dengan layar nyata (tanpa data karangan).
3. Pencarian: "cara hitung kuat tekan beton karakteristik", "analisa saringan agregat Excel", "hitung CBR" dengan halaman panduan gratis yang berujung ke coba gratis.
4. Himpunan mahasiswa Teknik Sipil dan laboratorium kampus (tawarkan sesi pelatihan hitung, bukan iklan).
Tidak dipilih dulu: iklan berbayar (belum ada biaya per pembeli terukur; uang tidak ditaruh sebelum ada konversi dari uji gratis).

### 30 hari
| minggu | kegiatan | angka yang dicatat |
|---|---|---|
| 1 | Bangun halaman dengan dua harga (Rp79.000 dan Rp99.000) dan formulir daftar tunggu; 10 mahasiswa menguji foto lembar asli | persen sel terbaca benar; waktu sampai tabel |
| 2 | 4 video pendek dan 3 panduan hitung gratis; sebar ke 8 grup angkatan | kunjungan, pendaftar coba gratis |
| 3 | Pra-penjualan QRIS (bisa dikembalikan penuh) bagi yang menyelesaikan coba gratis | pembeli per 30 pengguna coba (target 5) |
| 4 | Kumpulkan izin kutipan dan hasil dosen; revisi harga sesuai aturan di `pricing.md` | keputusan lanjut atau berhenti |

### 10 hook pertama
1. "Lembar uji tekanmu masih tulisan tangan? Foto, cocokkan angkanya, tabel Bab IV jadi."
2. "Rumusnya kelihatan. Cocokkan dengan Excelmu."
3. "ChatGPT mengarang jurnal. Ini mengecek DOI-nya ke Crossref."
4. "Kuat tekan karakteristik: f'c = fcm − 1,64·s, dihitung dengan langkahnya."
5. "Gratis untuk 1 set datamu. Bayar hanya kalau hasilnya cocok."
6. "Rp49.000 per jenis uji, bukan langganan."
7. "Kami tidak menulis skripsimu. Kami menghitung datamu."
8. "Sel yang tidak terbaca ditandai ?, bukan ditebak."
9. "Hitungan salah karena sistem kami? Diperbaiki atau uangmu kembali."
10. "Sekarang siap untuk Teknik Sipil dan uji statistik. Jurusan lain menyusul."

### Anggaran
Rp0 untuk 30 hari pertama selain kompensasi uji Rp500.000 (sudah di `cfo.md` startup). Uang iklan baru dipertimbangkan bila ada konversi nyata dan biaya per pembeli bisa dihitung.

### Angka yang diawasi
Pendaftar coba gratis; persen yang menyelesaikan; persen sel terbaca benar tanpa koreksi; pembeli per 30 pengguna coba; permintaan pengembalian.

## Brand

### Nama
Nama kerja: **Skripsa** (dipakai di aplikasi dan README). Nama lama "SkripsiAI" **tidak dipakai**: pesaing langsung memakai skripsiai.com dengan harga Rp9.900 sampai Rp129.000 (`competitors.md`), jadi nama itu membingungkan dan berisiko hukum.

**Pemeriksaan yang HARUS dijalankan sebelum nama dipakai berbayar (belum dijalankan):**
1. Pangkalan Data Kekayaan Intelektual DJKI: cari "Skripsa" dan varian untuk kelas 9, 41, 42.
2. Domain skripsa.id / skripsa.com / skripsa.app; nama pengguna Instagram, TikTok, YouTube.
3. Pencarian Google dan Play Store untuk "Skripsa" dan "Skripsia".
4. Satu orang non-teknis dibacakan namanya: apakah paham itu untuk skripsi dan bisa mengejanya.
Jika ada konflik, cadangan: "Hitung Bab" atau "Bab Empat" (belum diperiksa juga). Bukan nasihat hukum; konsultasikan konsultan kekayaan intelektual sebelum mendaftarkan merek.

### Janji dan tagline
Janji satu kalimat: **"Hitungan yang bisa kamu jelaskan ke dosen."**
Tagline: *Datamu. Rumusnya kelihatan. Kamu penulisnya.*

### Suara
Tenang, konkret, memakai "kamu". Menyebut angka dan batas. Tidak berkata "AI revolusioner", "sekali klik", "dijamin lulus", "bebas plagiat". Mengakui batas: "Skripsa tidak menjanjikan dosen menerima." Kalimat pendek, kata kerja aktif. Gunakan panduan `copywriting` yang terpasang untuk setiap halaman penjualan.

### Tampilan (arahan, bukan desain jadi)
- Rasa: lembar lab dan buku catatan teknik: putih hangat, garis kisi tipis, satu warna aksen biru tinta untuk tindakan, merah tomat hanya untuk sel yang harus diperiksa.
- Huruf: satu huruf sans yang terbaca di HP untuk teks, huruf mono untuk angka dan rumus (angka sejajar).
- Logo: monogram huruf S yang memotong garis kisi; harus terbaca 24 piksel dan hitam-putih.
- Hal pertama yang dilihat pelanggan: foto lembar data → tabel hasil berdampingan, dengan rumus di bawahnya. Bukan gambar robot, bukan gradien ungu.
- Kebijakan: tidak ada testimoni, logo kampus, atau angka "terpakai oleh N mahasiswa" sebelum nyata.

### Bahasa untuk jaringan integritas
Setiap halaman memuat satu kalimat tetap: "Skripsa membantu menghitung dan menyusun; kamu yang menulis, menilai, dan bertanggung jawab atas isinya."

## Operations

### Yang berjalan
| bagian | sekarang | catatan |
|---|---|---|
| Aplikasi web (Next.js) + API (FastAPI) + basis data | ada, jalan di Railway menurut riwayat commit | perkiraan Rp300.000/bulan (`cfo-sources.md`), belum ada tagihan |
| LLM baca foto | NIM gratis (utama), Groq, Gemini sebagai cadangan | **endpoint gratis tidak punya jaminan layanan**; waktu baca terukur 4 sampai 30 detik |
| Rumus hitung | kode deterministik, 21 tes | satu-satunya yang boleh menentukan angka |
| Pembayaran | **belum ada** | QRIS lewat agregator; MDR 0,7% (perkiraan) |
| Batas kuota coba gratis | **belum ada** | wajib sebelum buka, agar biaya LLM tidak tak terbatas |

### Rutinitas
- **Harian (10 menit):** cek `/health`, antrean error, jumlah baca-foto gagal (503), permintaan pengembalian baru.
- **Tiap permintaan pengembalian:** buka data pengguna hanya dengan izin; hitung ulang; bila salah karena rumus atau kode, perbaiki, uji, kembalikan; catat penyebabnya.
- **Mingguan:** hitung persen sel terbaca benar, waktu rata-rata, biaya token per paket dari `SKRIPSI_USAGE_LOG`, bandingkan dengan Rp8.244 di `cfo.md`.
- **Sebelum tiap rilis:** `pytest` penuh, `tsc`, dan satu uji ujung ke ujung memakai foto.

### Izin dan kepatuhan (periksa, bukan nasihat hukum)
- Perlindungan data pribadi: foto lembar data dan naskah dikirim ke penyedia LLM; sudah dijelaskan di halaman Review, perlu kebijakan privasi dan persetujuan eksplisit sebelum menagih. Foto tidak disimpan; konfirmasi bila log penyedia menyimpannya.
- Pembayaran dan pajak: badan usaha atau perorangan, NPWP, PPh final UMKM, PPN bila PKP; tanyakan akuntan.
- Syarat layanan: bukan layanan joki, tanpa jaminan nilai atau ACC; garansi hanya atas hal yang dikendalikan sistem.
- Sitasi: Crossref dan OpenAlex memiliki batas dan syarat penggunaan; periksa sebelum volume naik.

### Daftar risiko
| risiko | dampak | tindakan |
|---|---|---|
| Endpoint LLM gratis mati atau dibatasi | baca foto gagal | cadangan Groq/Gemini sudah ada; siapkan anggaran berbayar (biaya sudah di CFO) |
| Model salah membaca angka lalu pengguna tidak memeriksa | hitungan salah, nama rusak | wajib centang "sudah mencocokkan"; sel ragu `?` memblokir hitung; uji akurasi pada foto asli |
| Tulisan tangan dosen tak terbaca | revisi tidak terpakai | tanda "tak_terbaca" memaksa pengguna mengetik; jangan buka fitur sebagai paket sebelum uji akurasi |
| Pengguna menyalahgunakan sebagai joki | reputasi | jejak mesin vs penulis, penanda `[DATA: ...]`, bahasa janji di `brand.md` |
| Biaya LLM naik (Gemini ganda per 1 Jan 2027) | margin turun | masih di bawah Rp17.000 per paket (`cfo.md`) |
| Pesaing menurunkan harga atau menambah jaminan | volume turun | bersaing di bukti, bukan harga |
| Satu pendiri | semua terlambat | batasi cakupan: Teknik Sipil dan statistik saja |
| Nama bertabrakan | ganti nama | pemeriksaan di `brand.md` |

### Yang belum ada sebelum menerima uang pertama
Pembayaran QRIS, batas kuota coba gratis, alur garansi/pengembalian, kebijakan privasi dan syarat layanan, lampiran metode perhitungan, uji akurasi baca foto pada foto asli.

## Launch plan

Tanggal acuan: hari ini 15 Des 2026. Semua tanggal adalah rencana, bukan komitmen.

### Uji nyata dulu (sebelum membangun lebih jauh)
**Tujuan:** pembeli nyata mengkonfirmasi apa yang dikatakan panel simulasi.
1. **16 sampai 31 Des 2026:** 10 mahasiswa Teknik Sipil membawa lembar data asli (foto). Ukur persen sel terbaca benar, waktu, dan apakah hasil cocok dengan Excel mereka. Kompensasi sudah di `cfo.md` (Rp500.000 total, perkiraan). Dapatkan izin tertulis sebelum mengutip siapa pun.
2. **Awal Jan 2027:** dua halaman daftar tunggu dengan harga Rp79.000 dan Rp99.000; bagikan ke grup angkatan berbeda.
3. **Jan 2027:** pra-penjualan QRIS (bisa dikembalikan penuh) hanya untuk yang menyelesaikan coba gratis.
**Aturan keputusan (ditetapkan sekarang):** lanjut bila minimal **5 dari 30** pengguna yang menyelesaikan coba gratis membayar **dan** minimal 90% sel terbaca benar pada foto asli. Bila akurasi di bawah itu, jangan menagih: perbaiki dulu. Bila akurasi baik tetapi pembayaran di bawah 5 dari 30, selidiki kepercayaan (bukti dosen) sebelum menurunkan harga.

### Hitung mundur ke hari pembukaan (bila lolos)
| tanggal | tugas | pemilik |
|---|---|---|
| 18 Des | Batas kuota coba gratis di server | pendiri |
| 22 Des | QRIS lewat agregator, uji transaksi kecil | pendiri |
| 26 Des | Alur garansi dan pengembalian + kebijakan privasi dan syarat | pendiri |
| 29 Des | Pemeriksaan nama dan merek (`brand.md`) | pendiri |
| 5 Jan | Lampiran metode perhitungan (bonus) | pendiri |
| 10 Jan | Uji akurasi foto asli selesai; keputusan lanjut atau tunda | pendiri |
| 15 Jan | Pembukaan terbatas: harga perkenalan Rp79.000 | pendiri |
| 31 Jan | Harga perkenalan berakhir (atau 50 pembeli pertama) | |
| 1 Feb | Rp99.000 | |

### Hari pembukaan (run sheet)
Pagi: cek `/health`, uji bayar Rp1 sendiri, aktifkan kuota. Kirim ke 8 grup yang sudah dipersiapkan. Siang: balas setiap pesan; catat tiap keberatan kata demi kata. Malam: hitung pendaftar, penyelesaian, pembeli, kegagalan baca foto.

### 30 hari pertama
Mingguan: pembeli per 30 pengguna coba; persen sel benar; waktu ke tabel; permintaan pengembalian dan penyebabnya; biaya token per paket vs Rp8.244. Ubah harga hanya menurut aturan `pricing.md`. Mode revisi foto dibuka sebagai paket hanya bila akurasi pada foto coretan asli ≥ 85% tanda terdeteksi dan tak ada bagian yang diterapkan tanpa dipilih pengguna.

_The panel is simulated buyers and the numbers are projections from your inputs. Confirm demand with real customers and costs with real quotes before you spend. Not financial, legal or tax advice._
