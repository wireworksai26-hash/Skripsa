# Operasi: hari pertama

## Yang berjalan
| bagian | sekarang | catatan |
|---|---|---|
| Aplikasi web (Next.js) + API (FastAPI) + basis data | ada, jalan di Railway menurut riwayat commit | perkiraan Rp300.000/bulan (`cfo-sources.md`), belum ada tagihan |
| LLM baca foto | NIM gratis (utama), Groq, Gemini sebagai cadangan | **endpoint gratis tidak punya jaminan layanan**; waktu baca terukur 4 sampai 30 detik |
| Rumus hitung | kode deterministik, 21 tes | satu-satunya yang boleh menentukan angka |
| Pembayaran | **belum ada** | QRIS lewat agregator; MDR 0,7% (perkiraan) |
| Batas kuota coba gratis | **belum ada** | wajib sebelum buka, agar biaya LLM tidak tak terbatas |

## Rutinitas
- **Harian (10 menit):** cek `/health`, antrean error, jumlah baca-foto gagal (503), permintaan pengembalian baru.
- **Tiap permintaan pengembalian:** buka data pengguna hanya dengan izin; hitung ulang; bila salah karena rumus atau kode, perbaiki, uji, kembalikan; catat penyebabnya.
- **Mingguan:** hitung persen sel terbaca benar, waktu rata-rata, biaya token per paket dari `SKRIPSI_USAGE_LOG`, bandingkan dengan Rp8.244 di `cfo.md`.
- **Sebelum tiap rilis:** `pytest` penuh, `tsc`, dan satu uji ujung ke ujung memakai foto.

## Izin dan kepatuhan (periksa, bukan nasihat hukum)
- Perlindungan data pribadi: foto lembar data dan naskah dikirim ke penyedia LLM; sudah dijelaskan di halaman Review, perlu kebijakan privasi dan persetujuan eksplisit sebelum menagih. Foto tidak disimpan; konfirmasi bila log penyedia menyimpannya.
- Pembayaran dan pajak: badan usaha atau perorangan, NPWP, PPh final UMKM, PPN bila PKP; tanyakan akuntan.
- Syarat layanan: bukan layanan joki, tanpa jaminan nilai atau ACC; garansi hanya atas hal yang dikendalikan sistem.
- Sitasi: Crossref dan OpenAlex memiliki batas dan syarat penggunaan; periksa sebelum volume naik.

## Daftar risiko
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

## Yang belum ada sebelum menerima uang pertama
Pembayaran QRIS, batas kuota coba gratis, alur garansi/pengembalian, kebijakan privasi dan syarat layanan, lampiran metode perhitungan, uji akurasi baca foto pada foto asli.
