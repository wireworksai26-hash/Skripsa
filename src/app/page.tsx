import {
  ArrowDown,
  Bot,
  Calculator,
  Camera,
  FileText,
  FileCheck2,
  Quote,
  ScanSearch,
  ShieldCheck,
  Sparkles,
  TriangleAlert,
  Wallet,
} from "lucide-react";
import { PlanGrid } from "@/components/billing/plan-grid";
import { InstallButton } from "@/components/pwa/install-button";
import { ButtonLink } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Pill } from "@/components/ui/pill";
import { ProductPreview } from "@/components/landing/product-preview";
import { ResearchTabs } from "@/components/landing/research-tabs";
import { ThemeButton } from "@/components/pwa/theme-toggle";

const NAV_ANCHORS = [
  { href: "#kenapa", label: "Kenapa Skripsa" },
  { href: "#alur", label: "Cara kerja" },
  { href: "#paket", label: "Paket" },
  { href: "#tanya", label: "Pertanyaan" },
];

const PROOFS = [
  {
    icon: Calculator,
    heading: "Rumus tetap, bukan tebakan AI",
    body: "Kuat tekan beton, gradasi, Atterberg, CBR, dan uji statistik dihitung dengan rumus. Tiap hasil punya contoh hitung langkah demi langkah, jadi kamu bisa mencocokkannya dengan Excel sebelum bimbingan.",
  },
  {
    icon: ScanSearch,
    heading: "Sel yang ragu ditandai, bukan ditebak",
    body: "Foto lembar uji dibaca jadi tabel. Angka yang tidak terbaca ditandai ?, dan hitungan tidak jalan sampai kamu mengisinya dari lembar aslimu.",
  },
  {
    icon: Quote,
    heading: "Sitasi dari jurnal yang benar-benar ada",
    body: "Setiap DOI dicek ke Crossref. Kutipan diambil dari kalimat asli di abstrak, jadi tidak ada referensi karangan yang bikin kamu malu di depan penguji.",
  },
  {
    icon: ShieldCheck,
    heading: "Tidak ada angka karangan",
    body: "Bagian yang datanya belum ada diberi penanda [DATA: …], bukan diisi angka asal. Kalau sistem gagal, kamu melihat pesan galat, bukan teks pengganti.",
  },
  {
    icon: FileCheck2,
    heading: "Sampai ke Word, sesuai templat kampus",
    body: "Tabel, grafik, halaman depan, dan daftar isi diekspor ke .docx mengikuti templat nasional atau PDF pedoman kampusmu.",
  },
  {
    icon: Wallet,
    heading: "Bayar sekali per proyek",
    body: "Tanpa langganan dan tanpa tagihan tersembunyi. Bayar lewat QRIS, kirim bukti, paket langsung aktif. Salah hitung karena sistem kami diperbaiki gratis atau uangmu kembali.",
  },
];

const AGENTS_BAND = [
  {
    name: "Advisor Agent",
    role: "Dosen Pembimbing",
    color: "#ffb110",
    body: "Menilai urgensi latar belakang dan kebaruan, lalu memberi catatan yang bisa kamu terapkan.",
  },
  {
    name: "Examiner Agent",
    role: "Dosen Penguji",
    color: "#f64932",
    body: "Menebak pertanyaan sidang dan menyiapkan latihan menjawabnya.",
  },
  {
    name: "Academic Writer",
    role: "Penulis Akademik",
    color: "#62aef0",
    body: "Menulis draf per subbab dari rujukanmu, dalam bahasa baku, tanpa angka karangan.",
  },
  {
    name: "Quality Guardrail",
    role: "Validator Kualitas",
    color: "#cbcbef",
    body: "Memeriksa duplikasi, kelengkapan, dan memastikan semua DOI aktif di Crossref.",
  },
];

function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-hairline bg-canvas/85 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center px-4">
        <a href="#" className="flex items-center gap-2">
          <span className="grid h-8 w-8 place-items-center rounded-btn bg-brand text-white">
            <FileText size={17} />
          </span>
          <span className="text-[17px] font-bold tracking-tight">Skripsa</span>
        </a>
        <nav className="ml-8 hidden items-center gap-1 lg:flex">
          {NAV_ANCHORS.map((a) => (
            <a
              key={a.href}
              href={a.href}
              className="rounded-btn px-3 py-1.5 text-[14px] text-black/80 transition-colors hover:bg-black/5"
            >
              {a.label}
            </a>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-1 sm:gap-2">
          <InstallButton quiet />
          <ThemeButton />
          <ButtonLink variant="primary" href="/proyek">
            Mulai Proyek
          </ButtonLink>
        </div>
      </div>
    </header>
  );
}

function Hero() {
  return (
    <section className="mx-auto max-w-6xl px-4 pt-20">
      <div className="mx-auto max-w-3xl text-center">
        <Pill tone="sky">
          <Camera size={12} /> Foto lembar uji, jadi tabel Bab IV
        </Pill>
        <h1 className="t-display mt-6">
          Data labmu jadi Bab IV.{" "}
          <span className="rounded-card bg-marigold/30 px-3 text-ink dark:bg-[#fbbf24]/15 dark:text-[#fbbf24]">Rumusnya kelihatan.</span>
        </h1>
        <p className="t-serif-lede mx-auto mt-6 max-w-xl text-graphite">
          Foto lembar datamu, cocokkan angkanya, lalu Skripsa menghitungnya dengan rumus tetap dan menyiapkan sitasi dari jurnal asli. Kamu tetap penulisnya.
        </p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <ButtonLink variant="primary" size="lg" href="/proyek/1-inisiasi">
            <Sparkles size={16} /> Coba gratis dengan datamu
          </ButtonLink>
          <ButtonLink variant="text" size="lg" href="#paket">
            Lihat paket <ArrowDown size={15} />
          </ButtonLink>
        </div>
        <p className="mt-4 text-[13px] text-black/60">
          Gratis 1 proyek, tanpa kartu · Basic mulai Rp50.000 sekali bayar · Siap untuk Teknik Sipil dan uji statistik
        </p>
      </div>
      <ProductPreview />
    </section>
  );
}

const SOURCES_MONO = ["OpenAlex", "Crossref", "DOAJ", "ERIC", "CORE", "arXiv"];
const STATS = [
  { value: "5", label: "uji lab Teknik Sipil dengan contoh hitung" },
  { value: "6", label: "basis data jurnal terbuka" },
  { value: "Rp0", label: "untuk mencoba 1 set datamu" },
  { value: "1x", label: "bayar per proyek, tanpa langganan" },
];

function LogoWall() {
  return (
    <section className="mx-auto max-w-6xl px-4 pt-20 pb-2">
      <p className="text-center text-[13px] font-medium uppercase tracking-widest text-black/55">
        Rujukan ditarik dari basis data jurnal terbuka
      </p>
      <ul className="mt-6 flex flex-wrap items-center justify-center gap-x-10 gap-y-4" aria-label="Sumber rujukan">
        {SOURCES_MONO.map((name) => (
          <li key={name} className="text-[18px] font-bold tracking-tight text-black/40 grayscale transition-colors hover:text-black/70">
            {name}
          </li>
        ))}
      </ul>
      <dl className="mx-auto mt-12 grid max-w-4xl grid-cols-2 gap-6 border-y border-hairline py-8 md:grid-cols-4">
        {STATS.map((s) => (
          <div key={s.label} className="text-center">
            <dt className="t-heading text-brand">{s.value}</dt>
            <dd className="mt-1 text-[13px] leading-snug text-black/65">{s.label}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function Proofs() {
  return (
    <section id="kenapa" className="mx-auto max-w-6xl px-4 pt-24">
      <div className="max-w-2xl">
        <h2 className="t-heading-lg">Takut angka salah atau sitasi palsu ketahuan dosen?</h2>
        <p className="t-serif-lede mt-3 text-graphite">
          Itu yang paling sering bikin Bab IV tertunda. Skripsa dibuat supaya setiap angka dan setiap kutipan bisa kamu periksa sendiri.
        </p>
      </div>
      <div className="mt-8 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {PROOFS.map((f) => (
          <Card key={f.heading} className="flex flex-col">
            <span className="grid h-9 w-9 place-items-center rounded-btn bg-sky-tint text-brand">
              <f.icon size={18} />
            </span>
            <h3 className="t-heading-sm mt-4">{f.heading}</h3>
            <p className="mt-2 text-[14.5px] leading-relaxed text-graphite">{f.body}</p>
          </Card>
        ))}
      </div>
    </section>
  );
}

function PipelineRow() {
  const FLOW = [
    { n: 1, label: "Foto lembar uji", detail: "atau unggah CSV dan Excel" },
    { n: 2, label: "Cocokkan angka", detail: "sel ragu bertanda ?" },
    { n: 3, label: "Hitung", detail: "rumus tetap, ada contoh hitung" },
    { n: 4, label: "Susun Bab IV", detail: "tabel, grafik, sitasi asli" },
    { n: 5, label: "Periksa", detail: "review dan komentar pembimbing" },
    { n: 6, label: "Ekspor ke Word", detail: "sesuai templat kampus" },
  ];
  return (
    <section id="alur" className="mx-auto max-w-6xl px-4 pt-24">
      <h2 className="t-heading">Dari lembar uji ke Bab IV dalam enam langkah</h2>
      <p className="t-serif-lede mt-3 max-w-xl text-graphite">
        Kamu memegang keputusan di setiap langkah. Skripsa membaca, menghitung, dan menyusun; kamu mencocokkan, menilai, dan menulis.
      </p>
      <div className="mt-8 grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-6">
        {FLOW.map((s) => (
          <Card key={s.n} className="p-4">
            <span className="grid h-7 w-7 place-items-center rounded-full bg-midnight text-[12px] font-bold text-white">
              {s.n}
            </span>
            <p className="mt-3 text-[14px] font-semibold">{s.label}</p>
            <p className="text-[12px] text-black/50">{s.detail}</p>
          </Card>
        ))}
      </div>
    </section>
  );
}

function AgentsBand() {
  return (
    <section id="agen" className="mt-24 bg-[#0d0d12] py-20 text-white">
      <div className="mx-auto max-w-6xl px-4">
        <div className="max-w-2xl">
          <p className="text-[12px] font-semibold uppercase tracking-widest text-[#9a9cc0]">
            Di paket Premium
          </p>
          <h2 className="t-heading-lg mt-3">
            Empat pemeriksa menjaga naskahmu sebelum dosen membacanya.
          </h2>
          <p className="t-serif-lede mt-4 text-white/70">
            Kamu datang ke bimbingan dengan catatan penguji yang sudah kamu baca lebih dulu. Kalau satu penyedia AI gagal, pekerjaan pindah otomatis ke yang lain.
          </p>
        </div>
        <div className="mt-10 grid gap-3 md:grid-cols-2">
          {AGENTS_BAND.map((a) => (
            <div
              key={a.name}
              className="rounded-card border border-white/10 bg-white/[0.04] p-5 transition-colors hover:bg-white/[0.07]"
            >
              <div className="flex items-center gap-3">
                <span
                  className="grid h-10 w-10 place-items-center rounded-full"
                  style={{ background: `${a.color}22`, color: a.color }}
                >
                  <Bot size={18} />
                </span>
                <div>
                  <p className="font-semibold">{a.name}</p>
                  <p className="text-[12px] text-white/55">{a.role}</p>
                </div>
              </div>
              <p className="mt-3 text-[14.5px] leading-relaxed text-white/75">
                {a.body}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function UseCaseCards() {
  return (
    <section id="desain-penelitian" className="mx-auto max-w-6xl px-4 pt-24">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="t-heading-lg">Sesuai metode penelitianmu.</h2>
          <p className="t-serif-lede mt-3 max-w-xl text-graphite">
            Kuantitatif, kualitatif, R&amp;D, PTK, sampai studi pustaka. Templat menyesuaikan heading, margin, dan gaya sitasi dengan metode dan jenjangmu.
          </p>
        </div>
        <ButtonLink variant="ghost" href="/proyek/1-inisiasi">
          Pilih metode →
        </ButtonLink>
      </div>
      <ResearchTabs />
    </section>
  );
}

function Pricing() {
  return (
    <section id="paket" className="mx-auto max-w-6xl px-4 pt-24">
      <div className="max-w-2xl">
        <h2 className="t-heading-lg">Mulai gratis. Bayar hanya kalau hasilnya cocok.</h2>
        <p className="t-serif-lede mt-3 text-graphite">
          Satu kali bayar per proyek, tanpa langganan. Pesaing menjual akses per hari atau per bulan; Skripsa menjual hasil yang bisa kamu periksa. Jangan bayar sebelum hitungannya cocok dengan Excelmu.
        </p>
      </div>
      <div className="mt-10">
        <PlanGrid />
      </div>
      <p className="mx-auto mt-6 max-w-2xl text-center text-[13px] leading-relaxed text-black/60">
        Bayar lewat QRIS (GoPay, OVO, DANA, ShopeePay, m-banking). Setelah bukti bayar terkirim, paket langsung aktif. Dari Basic ke Premium cukup bayar selisihnya.
        Garansi 7 hari berlaku untuk hitungan yang salah karena rumus atau kode kami dan untuk sitasi yang gagal diverifikasi. Skripsa tidak menjanjikan dosen menerima hasilnya.
      </p>
    </section>
  );
}

const FAQ = [
  {
    q: "Ini joki?",
    a: "Bukan. Skripsa menghitung datamu dan menyusun bahan; kamu yang menilai, menulis ulang, dan bertanggung jawab atas isinya. Setiap bagian yang datanya belum ada diberi penanda [DATA: …] supaya kamu yang mengisinya.",
  },
  {
    q: "Bagaimana kalau foto lembar ujiku salah terbaca?",
    a: "Angka yang tidak terbaca ditandai ?, dan hitungan baru berjalan setelah kamu mencocokkan semua angka dengan lembar aslimu. Modelnya hanya membaca; semua hitungan dikerjakan rumus tetap.",
  },
  {
    q: "Apakah dosen pasti menerima hasilnya?",
    a: "Tidak ada yang bisa menjanjikan itu, dan kami tidak menjanjikannya. Yang kami jamin: hitungannya benar menurut rumus yang tertulis, dan kamu bisa menjelaskan tiap langkahnya.",
  },
  {
    q: "Jurusan apa yang sudah siap?",
    a: "Saat ini paling siap untuk Teknik Sipil (kuat tekan beton, analisa saringan, kadar air, Atterberg, CBR) dan uji statistik untuk jurusan lain. Penulisan Bab I sampai V tersedia untuk Informatika, Pendidikan Bahasa Inggris, dan umum.",
  },
  {
    q: "Kapan paketku aktif, dan bagaimana kalau ada masalah pembayaran?",
    a: "Paket aktif begitu bukti bayar QRIS terkirim dan cocok dengan tagihan. Bukti dibaca otomatis: nominal, status berhasil, dan nama merchant. Kalau pembaca otomatis sedang tidak tersedia, paket tetap aktif dan pembayaranmu dicocokkan kemudian.",
  },
  {
    q: "Apa yang terjadi dengan foto dan datanya?",
    a: "Foto tidak disimpan di server kami; foto dikirim sekali ke penyedia pembaca gambar untuk dibaca. Gambar bukti bayar juga tidak disimpan. Kamu bisa mengekspor atau menghapus semua datamu kapan saja dari profil.",
  },
];

function Faq() {
  return (
    <section id="tanya" className="mx-auto max-w-3xl px-4 pt-24">
      <h2 className="t-heading-lg">Pertanyaan yang sering muncul</h2>
      <div className="mt-8 divide-y divide-hairline rounded-card border border-hairline bg-white">
        {FAQ.map((f) => (
          <details key={f.q} className="group p-5">
            <summary className="flex cursor-pointer list-none items-center justify-between gap-4 text-[15px] font-semibold">
              {f.q}
              <span className="text-black/40 transition-transform group-open:rotate-45">+</span>
            </summary>
            <p className="mt-3 text-[14.5px] leading-relaxed text-graphite">{f.a}</p>
          </details>
        ))}
      </div>
    </section>
  );
}

function FinalCta() {
  return (
    <section className="mx-auto max-w-6xl px-4 pt-24 pb-24">
      <div className="flex flex-col items-center gap-5 rounded-card border border-hairline bg-white py-14 text-center">
        <Pill tone="blue">
          <Camera size={12} /> Gratis untuk 1 set datamu
        </Pill>
        <h2 className="t-heading-lg max-w-2xl">
          Bawa lembar ujimu. Pulang dengan tabel Bab IV yang bisa kamu jelaskan.
        </h2>
        <ButtonLink variant="primary" size="lg" href="/proyek/1-inisiasi">
          Coba gratis sekarang →
        </ButtonLink>
        <p className="flex max-w-lg items-start gap-2 text-left text-[12px] text-black/45">
          <TriangleAlert size={13} className="mt-0.5 shrink-0" />
          Skripsa membantu menghitung dan menyusun bahan bimbingan; kamu yang menulis, menilai, dan bertanggung jawab atas isinya. Bukan jasa joki skripsi.
        </p>
      </div>
    </section>
  );
}

function SiteFooter() {
  const columns = [
    {
      title: "Produk",
      links: [
        { label: "Kenapa Skripsa", href: "#kenapa" },
        { label: "Cara kerja", href: "#alur" },
        { label: "Paket", href: "#paket" },
        { label: "Mulai proyek", href: "/proyek" },
      ],
    },
    {
      title: "Sumber data",
      links: [
        { label: "OpenAlex", href: "https://openalex.org" },
        { label: "Crossref", href: "https://www.crossref.org" },
        { label: "DOAJ", href: "https://doaj.org" },
        { label: "ERIC", href: "https://eric.ed.gov" },
      ],
    },
    {
      title: "Standar ilmiah",
      links: [
        { label: "APA 7th", href: "#fitur" },
        { label: "EYD V", href: "#fitur" },
      ],
    },
  ];
  return (
    <footer className="border-t border-hairline bg-white">
      <div className="mx-auto grid max-w-6xl gap-8 px-4 py-12 md:grid-cols-[2fr_1fr_1fr_1fr]">
        <div>
          <div className="flex items-center gap-2">
            <span className="grid h-8 w-8 place-items-center rounded-btn bg-brand text-white">
              <FileText size={17} />
            </span>
            <span className="text-[17px] font-bold tracking-tight">Skripsa</span>
          </div>
          <p className="t-serif-lede mt-3 max-w-xs text-[14px] text-graphite">
            Hitungan yang bisa kamu jelaskan ke dosen, dan sitasi dari jurnal yang benar-benar ada.
          </p>
        </div>
        {columns.map((col) => (
          <div key={col.title}>
            <p className="text-[13px] font-semibold">{col.title}</p>
            <ul className="mt-3 space-y-2">
              {col.links.map((l) => (
                <li key={l.label}>
                  <a
                    href={l.href}
                    className="text-[13px] text-black/60 hover:text-black"
                  >
                    {l.label}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
      <div className="border-t border-hairline">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-5 text-[12px] text-black/45">
          <span>© 2026 Skripsa</span>
          <span>OpenAlex · Crossref · DOAJ · ERIC · arXiv</span>
        </div>
      </div>
    </footer>
  );
}

export default function HomePage() {
  return (
    <div className="overflow-x-hidden">
      <SiteHeader />
      <main>
        <Hero />
        <LogoWall />
        <Proofs />
        <PipelineRow />
        <Pricing />
        <AgentsBand />
        <UseCaseCards />
        <Faq />
        <FinalCta />
      </main>
      <SiteFooter />
    </div>
  );
}
