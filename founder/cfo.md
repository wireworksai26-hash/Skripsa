# CFO: Skripsa, Paket Bab IV

Dihitung 15 Des 2026 dengan `unit_economics.py` dari `founder/numbers.json`. Rupiah, sebelum pajak. Bukan nasihat keuangan, pajak, atau hukum; akuntan perlu memeriksa struktur usaha dan pajak sebelum uang bergerak.

## Catatan CFO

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

## Keluaran alat (angka rupiah; kolom "a day" pembulatan alat, lihat catatan)

### Unit economics: Skripsa: Paket Bab IV (olah data uji + sitasi terverifikasi), rupiah

Every number below comes from the input file. Nothing is looked up or guessed.

## One paket Bab IV lengkap

| line | per paket Bab IV lengkap |
| --- | ---: |
| Price | Rp99,000 |
| LLM: baca foto lembar data (20 panggilan, ukuran terukur 15 Des 2026, harga Groq berbayar) | -Rp1,003 |
| LLM: draf 6 subbab Bab IV (token terukur per subbab, harga Groq berbayar) | -Rp3,119 |
| LLM: cadangan 100% untuk panggilan ulang, gagal, dan panel review (perkiraan) | -Rp4,122 |
| QRIS: biaya MDR 0,7% dari harga | -Rp693 |
| Cadangan garansi: 5% penjualan diperbaiki atau dikembalikan (perkiraan) | -Rp4,950 |
| **Contribution** (what each paket Bab IV lengkap leaves to pay the fixed costs) | **Rp85,113** (86%) |

## The margin that matters

Fixed costs: Rp300,000 a month (Hosting server, basis data, domain, email (perkiraan) Rp300,000).

- **Break-even: 1 paket Bab IV lengkaps a day.** Below that you lose money every month.
- **Profit margin at your plan** (0 a day): **61%** of every sale, after every cost.
- Capacity: 200 a day.

## Year 1, month by month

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

## What if

| scenario | margin at plan | break-even a day | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | 61% | 1 | Rp4,187,840 |
| Price -10% | 56% | 1 | Rp3,281,990 |
| Volume -20% | 54% | 1 | Rp2,630,272 |
| Unit costs +15% | 59% | 1 | Rp3,997,240 |

No red flags in these numbers. They are only as good as the inputs: check every cost against a real quote.
