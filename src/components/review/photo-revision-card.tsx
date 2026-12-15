"use client";

import { Button } from "@/components/ui/button";
import { askConfirm } from "@/components/ui/confirm";
import { Card } from "@/components/ui/card";
import { Pill } from "@/components/ui/pill";
import { api } from "@/lib/api";
import { useProject } from "@/lib/store";
import type { RevisionMark, ThesisProject } from "@/lib/types";
import { countWords } from "@/lib/utils";
import { AlertTriangle, Camera, Loader2, Wrench } from "lucide-react";
import { useRef, useState } from "react";

const KIND_LABEL: Record<string, string> = {
  coret: "dicoret",
  garis_bawah: "digaris bawahi",
  lingkaran: "dilingkari",
  catatan_margin: "catatan di margin",
  catatan_umum: "catatan umum",
  lainnya: "tanda",
};

interface Row extends RevisionMark {
  use: boolean;
  section: string; // kode subbab tujuan ("" = belum dipilih)
}

/** Mode revisi dari foto: coretan dosen dibaca, dicocokkan ke subbab, DITINJAU pengguna, lalu diterapkan lewat alur perbaikan yang sama. */
export function PhotoRevisionCard({ project }: { project: ThesisProject }) {
  const reviseSection = useProject((s) => s.reviseSection);
  const fileRef = useRef<HTMLInputElement>(null);
  const [reading, setReading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [rows, setRows] = useState<Row[] | null>(null);
  const [note, setNote] = useState("");
  const [allowImported, setAllowImported] = useState(false);
  const [running, setRunning] = useState<string | null>(null);
  const [done, setDone] = useState<Record<string, string>>({});

  const writable = project.sections.filter((s) => countWords(s.content) >= 10);

  const read = async (file: File) => {
    setReading(true);
    setError(null);
    setDone({});
    try {
      const r = await api.readRevisionPhoto(project.id, file);
      setRows(r.marks.map((m) => ({ ...m, use: !!m.location && m.note !== "tak_terbaca", section: m.location?.section_code ?? "" })));
      setNote(r.catatan);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Foto gagal dibaca");
    } finally {
      setReading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const update = (id: string, patch: Partial<Row>) => setRows((rs) => rs?.map((r) => (r.id === id ? { ...r, ...patch } : r)) ?? null);

  const chosen = (rows ?? []).filter((r) => r.use && r.section);
  const bySection = new Map<string, Row[]>();
  chosen.forEach((r) => bySection.set(r.section, [...(bySection.get(r.section) ?? []), r]));
  const needsConsent = [...bySection.keys()].some((c) => project.sections.find((s) => s.sectionCode === c)?.origin === "IMPORTED");
  const canRun = !running && chosen.length > 0 && (!needsConsent || allowImported) && project.selectedRefIds.length > 0;

  const feedbackFor = (rs: Row[]) => rs.map((r) => r.feedback).slice(0, 14);

  const run = async () => {
    if (needsConsent && !(await askConfirm("Perbaikan juga akan mengubah subbab tulisan Anda sendiri. Versi lama disimpan dan bisa diurungkan. Lanjutkan?", { danger: false }))) return;
    setDone({});
    for (const [code, rs] of bySection) {
      setRunning(code);
      try {
        const r = await reviseSection(code, feedbackFor(rs), allowImported);
        setDone((d) => ({ ...d, [code]: `${r.beforeWords} → ${r.wordCount} kata (urungkan dari panel perbaikan di bawah bila perlu)` }));
      } catch (e) {
        setDone((d) => ({ ...d, [code]: `Gagal: ${e instanceof Error ? e.message : "perbaikan gagal"}` }));
      }
    }
    setRunning(null);
  };

  return (
    <Card>
      <div className="flex flex-wrap items-center gap-2">
        <Camera size={17} className="text-brand" />
        <h2 className="t-heading-sm">Revisi dari foto coretan dosen</h2>
        <Pill tone="midnight">Anda yang menentukan</Pill>
      </div>
      <p className="mt-2 text-[13px] leading-relaxed text-graphite">
        Foto halaman cetak yang dicoret dosen (lurus, terang, satu halaman per foto). Skripsa hanya <strong>membaca</strong> tanda dan tulisan tangan, mencocokkannya ke subbab, lalu menampilkannya untuk Anda periksa.
        Tulisan tangan yang ragu ditandai, dan tidak ada yang diterapkan sebelum Anda memilih.
      </p>
      <input ref={fileRef} type="file" accept="image/jpeg,image/png,image/webp" capture="environment" className="sr-only" aria-label="Foto halaman revisi" onChange={(e) => e.target.files?.[0] && void read(e.target.files[0])} />
      <div className="mt-3">
        <Button variant="ghost" onClick={() => fileRef.current?.click()} disabled={reading || !!running}>
          {reading ? <Loader2 size={15} className="animate-spin" /> : <Camera size={15} />} {rows ? "Foto halaman lain" : "Unggah atau foto halaman"}
        </Button>
      </div>
      {error && <p className="mt-3 text-[13px] text-vermillion">{error}</p>}

      {rows && (
        <div className="mt-4 space-y-3">
          <p className="text-[12.5px] text-black/60">
            {rows.length} tanda terbaca; {rows.filter((r) => r.location).length} cocok dengan naskah. Cocokkan dengan kertas aslinya.
            {note && ` Catatan pembaca: ${note}`}
          </p>
          <ul className="space-y-2">
            {rows.map((r) => (
              <li key={r.id} className="rounded-btn border border-hairline bg-white p-2.5 text-[12.5px] leading-relaxed">
                <label className="flex cursor-pointer items-start gap-2">
                  <input type="checkbox" className="mt-1" checked={r.use} onChange={(e) => update(r.id, { use: e.target.checked })} />
                  <span className="min-w-0 flex-1">
                    <span className="mr-1.5 rounded-pill bg-black/5 px-1.5 py-0.5 text-[10.5px] font-medium text-black/55">{KIND_LABEL[r.kind] ?? r.kind}</span>
                    {r.printed && <span className="text-black/80">&ldquo;{r.printed}&rdquo;</span>}
                    {r.note === "tak_terbaca" ? (
                      <span className="mt-1 flex items-center gap-1 text-vermillion">
                        <AlertTriangle size={12} /> Tulisan tangan tidak terbaca. Ketik catatan dosen di bawah sebelum dipakai.
                      </span>
                    ) : (
                      r.note && <span className="mt-1 block text-brand">Catatan: {r.note}</span>
                    )}
                  </span>
                </label>
                <div className="mt-2 flex flex-wrap items-center gap-2 pl-6">
                  <select className="rounded-btn border border-hairline bg-white px-2 py-1 text-[12px]" aria-label="Subbab tujuan" value={r.section} onChange={(e) => update(r.id, { section: e.target.value })}>
                    <option value="">Pilih subbab…</option>
                    {writable.map((s) => (
                      <option key={s.sectionCode} value={s.sectionCode}>
                        {s.sectionCode} {s.title}
                      </option>
                    ))}
                  </select>
                  {r.location ? <span className="text-black/45">cocok {Math.round(r.location.score * 100)}%</span> : <span className="text-black/45">tidak ditemukan di naskah; pilih sendiri</span>}
                  {r.note === "tak_terbaca" && (
                    <input
                      className="min-w-48 flex-1 rounded-btn border border-hairline px-2 py-1 text-[12px]"
                      placeholder="Ketik catatan dosen"
                      aria-label="Catatan dosen"
                      onChange={(e) => update(r.id, { feedback: `${r.printed ? `Pada bagian "${r.printed.slice(0, 200)}": ` : ""}catatan dosen: "${e.target.value}". Perbaiki sesuai catatan tanpa menambah klaim atau angka baru.`, use: e.target.value.trim().length > 1 && !!r.section })}
                    />
                  )}
                </div>
              </li>
            ))}
          </ul>
          {needsConsent && (
            <label className="flex items-start gap-2 text-[12.5px] text-black/70">
              <input type="checkbox" className="mt-0.5" checked={allowImported} onChange={(e) => setAllowImported(e.target.checked)} />
              Izinkan agen memperbaiki subbab tulisan saya (versi lama tetap disimpan).
            </label>
          )}
          <div className="flex flex-wrap items-center gap-3">
            <Button onClick={run} disabled={!canRun}>
              {running ? <Loader2 size={15} className="animate-spin" /> : <Wrench size={15} />}
              {running ? `Memperbaiki ${running}…` : `Perbaiki ${bySection.size} subbab dari ${chosen.length} tanda`}
            </Button>
            {project.selectedRefIds.length === 0 && <span className="text-[12.5px] text-vermillion">Pilih rujukan di Langkah 3 dulu.</span>}
          </div>
          {Object.entries(done).map(([code, t]) => (
            <p key={code} className="text-[12.5px] text-black/70">
              <strong>{code}</strong>: {t}
            </p>
          ))}
        </div>
      )}
    </Card>
  );
}
