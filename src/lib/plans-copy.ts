import type { PlanKey } from "@/lib/api";

export interface PlanCopy {
  key: PlanKey;
  name: string;
  for: string;
  outcome: string;
  /** Daftar fitur. `from` = "Semua fitur paket sebelumnya" ditampilkan sebagai baris pertama. */
  features: string[];
  highlight?: boolean;
}

export const PLAN_COPY: PlanCopy[] = [
  {
    key: "FREE",
    name: "Gratis",
    for: "Untuk yang mau lihat hasilnya dulu",
    outcome: "Cocokkan hasil hitungnya dengan Excelmu sebelum bayar.",
    features: [
      "1 proyek, dengan templat kampus nasional",
      "Rujukan jurnal asli (sampai 15), DOI dicek ke Crossref",
      "3 pilihan judul dari rujukanmu",
      "Draf 2 subbab (Latar Belakang dan Rumusan Masalah)",
      "1 set data diolah sampai jadi tabel Bab IV, lengkap dengan rumus dan contoh hitung",
      "Baca 3 foto lembar data",
      "Ekspor ke Word, pemeriksa konsistensi sitasi",
    ],
  },
  {
    key: "BASIC",
    name: "Basic",
    for: "Untuk yang sudah punya data dan butuh Bab IV beres",
    outcome: "Angka yang bisa kamu jelaskan ke dosen, langkah demi langkah.",
    features: [
      "Semua yang ada di Gratis",
      "Data tanpa batas: CSV, Excel, atau foto lembar uji (30 foto)",
      "Kuat tekan beton, analisa saringan, kadar air, Atterberg, CBR",
      "Korelasi, regresi, chi-square, normalitas, reliabilitas",
      "Hitung ulang tanpa batas saat data berubah",
      "Draf Bab III dan IV penuh, tanpa angka karangan",
      "Tabel, grafik, dan diagram per bab",
      "Rujukan tanpa batas, BibTeX dan RIS",
      "Ekspor Word lengkap dengan halaman depan",
      "Riwayat versi dan garansi 7 hari",
    ],
    highlight: true,
  },
  {
    key: "PREMIUM",
    name: "Premium",
    for: "Untuk yang mau naskah utuh sampai sidang",
    outcome: "Datang ke bimbingan dan sidang dengan naskah yang sudah terperiksa.",
    features: [
      "Semua yang ada di Basic",
      "Draf seluruh bab (I sampai V), Indonesia atau Inggris",
      "Panel review kritis: Guardrail dan Advisor",
      "Komentar pembimbing jadi revisi, bisa diurungkan",
      "Revisi dari foto coretan dosen (beta)",
      "Tautan baca-saja untuk dosen pembimbing",
      "Slide sidang, simulasi pertanyaan penguji, latihan menjawab",
      "Cek kemiripan terhadap rujukanmu",
      "Dukungan prioritas",
    ],
  },
];

export const rupiah = (n: number) => "Rp" + n.toLocaleString("id-ID");
