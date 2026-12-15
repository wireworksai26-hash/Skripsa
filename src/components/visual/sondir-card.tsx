"use client";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { FieldHint, Input, Label, Select } from "@/components/ui/field";
import { Pill } from "@/components/ui/pill";
import { api } from "@/lib/api";
import { useProject } from "@/lib/store";
import type { CivilResult, ManuscriptFacts, SondirPoint } from "@/lib/types";
import { Calculator, FileText, ScanText, Trash2 } from "lucide-react";
import { useRef, useState } from "react";

const FIELD_LABEL: Record<string, string> = {
  lokasi: "Lokasi",
  jenis_pondasi: "Jenis pondasi",
  bentuk_tiang: "Bentuk tiang",
  dimensi_cm: "Dimensi tiang (cm)",
  kedalaman_tiang: "Kedalaman tiang (m)",
  beban_rencana_kn: "Beban rencana (kN)",
  standar_uji: "Standar uji",
  titik_sondir: "Jumlah titik sondir",
};

/** Grafik kecil qc dan JHP supaya pengguna bisa mencocokkan hasil bacaan dengan PDF aslinya. */
function MiniChart({ p }: { p: SondirPoint }) {
  const W = 260;
  const H = 200;
  const zmax = p.rows[p.rows.length - 1].kedalaman || 1;
  const qmax = Math.max(...p.rows.map((r) => r.qc), 1);
  const jmax = Math.max(...p.rows.map((r) => r.jhp), 1);
  const line = (key: "qc" | "jhp", max: number) => p.rows.map((r) => `${(r[key] / max) * (W - 10) + 5},${(r.kedalaman / zmax) * (H - 10) + 5}`).join(" ");
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="h-40 w-52 rounded border border-hairline bg-white" role="img" aria-label={`Kurva qc dan JHP Sondir ${p.no}`}>
      <polyline points={line("jhp", jmax)} fill="none" stroke="#d11" strokeWidth="1.5" strokeDasharray="4 3" />
      <polyline points={line("qc", qmax)} fill="none" stroke="#111" strokeWidth="1.8" />
    </svg>
  );
}

/**
 * Data sondir dari PDF grafik (bukan tabel). Kurva dibaca langsung dari vektor PDF tanpa model bahasa; pengguna memeriksa
 * hasilnya, lalu server menghitung tabel dan daya dukung tiang untuk Bab IV. Bab I-III tidak disentuh sama sekali.
 */
export function SondirCard() {
  const project = useProject((s) => s.project);
  const reload = useProject((s) => s.reload);
  const [open, setOpen] = useState(true);
  const [points, setPoints] = useState<SondirPoint[]>([]);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [checked, setChecked] = useState(false);
  const [params, setParams] = useState<Record<string, string>>({ bentuk: "", dimensi_cm: "", kedalaman_tiang: "", sf_ujung: "3", sf_selimut: "5" });
  const [facts, setFacts] = useState<ManuscriptFacts | null>(null);
  const [result, setResult] = useState<CivilResult | null>(null);
  const [busy, setBusy] = useState<"read" | "facts" | "calc" | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  if (!project) return null;
  const id = project.id;
  const set = (k: string, v: string) => setParams((s) => ({ ...s, [k]: v }));

  async function readPdf(file: File) {
    setBusy("read");
    setMsg(null);
    setResult(null);
    setChecked(false);
    try {
      const r = await api.sondirRead(id, file);
      setPoints(r.soundings);
      setWarnings(r.warnings);
      setMsg({ ok: true, text: `${r.soundings.length} titik sondir terbaca dari PDF. Periksa kurvanya sebelum menghitung.` });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof Error ? e.message : "PDF gagal dibaca" });
    } finally {
      setBusy(null);
      if (fileRef.current) fileRef.current.value = "";
    }
  }

  async function fromManuscript() {
    setBusy("facts");
    setMsg(null);
    try {
      const f = await api.manuscriptFacts(id);
      setFacts(f);
      setParams((s) => ({
        ...s,
        ...(f.fields.bentuk_tiang ? { bentuk: f.fields.bentuk_tiang.nilai } : {}),
        ...(f.fields.dimensi_cm ? { dimensi_cm: f.fields.dimensi_cm.nilai } : {}),
        ...(f.fields.kedalaman_tiang ? { kedalaman_tiang: f.fields.kedalaman_tiang.nilai } : {}),
      }));
      const n = Object.keys(f.fields).length;
      setMsg({ ok: n > 0, text: n > 0 ? `${n} isian ditemukan di naskah Bab I-III. Cek kutipannya; naskah tidak diubah.` : "Tidak ada fakta yang tertulis jelas di naskah untuk kolom ini. Isi manual." });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof Error ? e.message : "Naskah gagal dibaca" });
    } finally {
      setBusy(null);
    }
  }

  async function run() {
    setBusy("calc");
    setMsg(null);
    try {
      const r = await api.sondirCalculate(id, { title: "Data sondir", soundings: points, params, data_id: result?.dataId });
      setResult(r);
      await reload();
      setMsg({ ok: true, text: `${r.tables.length} tabel tersimpan di Bab IV. Bab I-III tidak diubah.` });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof Error ? e.message : "Perhitungan gagal" });
    } finally {
      setBusy(null);
    }
  }

  const hasPile = params.bentuk !== "" || params.dimensi_cm.trim() !== "";

  return (
    <Card className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-[17px] font-semibold">Data sondir dari PDF</h2>
          <p className="text-[13px] text-black/60">Grafik sondir (qc, JHP, FR) dari PDF jadi tabel Bab IV dan daya dukung tiang. Bab I-III tidak diubah.</p>
        </div>
        <Button variant="ghost" onClick={() => setOpen((o) => !o)}>
          {open ? "Tutup" : "Buka"}
        </Button>
      </div>

      {open && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            <input ref={fileRef} type="file" accept="application/pdf" className="sr-only" aria-label="PDF grafik sondir" onChange={(e) => { const f = e.target.files?.[0]; if (f) void readPdf(f); }} />
            <Button onClick={() => fileRef.current?.click()} loading={busy === "read"} disabled={busy !== null}>
              {busy !== "read" && <FileText size={15} />} Pilih PDF sondir
            </Button>
            <Button variant="ghost" onClick={fromManuscript} loading={busy === "facts"} disabled={busy !== null}>
              {busy !== "facts" && <ScanText size={15} />} Isi dari naskah Bab I-III
            </Button>
          </div>
          <FieldHint>PDF harus hasil ekspor grafik (kurvanya vektor), bukan hasil pindai. Nilai dibaca dari kurva, jadi cantumkan itu sebagai keterbatasan data.</FieldHint>

          {warnings.length > 0 && (
            <ul className="space-y-1 rounded-card border border-marigold bg-marigold/20 p-3 text-[13px] text-black/80">
              {warnings.map((w, i) => (
                <li key={i}>{w}</li>
              ))}
            </ul>
          )}

          {points.length > 0 && (
            <div className="grid gap-3 sm:grid-cols-2">
              {points.map((p) => (
                <div key={p.no} className="flex gap-3 rounded-card border border-hairline p-3">
                  <MiniChart p={p} />
                  <div className="min-w-0 flex-1 text-[13px]">
                    <div className="flex items-center justify-between gap-2">
                      <Pill>Sondir {p.no}</Pill>
                      <button type="button" aria-label={`Hapus Sondir ${p.no}`} className="rounded p-1 text-black/40 hover:text-vermillion" onClick={() => setPoints((ps) => ps.filter((x) => x.no !== p.no))}>
                        <Trash2 size={14} />
                      </button>
                    </div>
                    <p className="mt-1 text-black/70">{p.tanggal || "-"}</p>
                    <p className="text-black/70">qc maks {Math.max(...p.rows.map((r) => r.qc)).toFixed(1)} kg/cm²</p>
                    <p className="text-black/70">JHP akhir {p.rows[p.rows.length - 1].jhp.toFixed(0)} kg/cm</p>
                    <p className="text-black/70">Kedalaman {p.rows[p.rows.length - 1].kedalaman.toFixed(1)} m</p>
                  </div>
                </div>
              ))}
            </div>
          )}

          {points.length > 0 && (
            <>
              <div>
                <p className="mb-1 text-[13px] font-semibold">Tiang yang dihitung (opsional)</p>
                <div className="grid gap-3 sm:grid-cols-3">
                  <div>
                    <Label htmlFor="sd-bentuk">Bentuk tiang</Label>
                    <Select id="sd-bentuk" value={params.bentuk} onChange={(e) => set("bentuk", e.target.value)}>
                      <option value="">Tidak dihitung</option>
                      <option value="bulat">bulat</option>
                      <option value="persegi">persegi</option>
                    </Select>
                  </div>
                  <div>
                    <Label htmlFor="sd-dim">Diameter / sisi (cm)</Label>
                    <Input id="sd-dim" inputMode="decimal" value={params.dimensi_cm} onChange={(e) => set("dimensi_cm", e.target.value)} />
                  </div>
                  <div>
                    <Label htmlFor="sd-z">Kedalaman tiang (m)</Label>
                    <Input id="sd-z" placeholder="mis. 6;10;15" value={params.kedalaman_tiang} onChange={(e) => set("kedalaman_tiang", e.target.value)} />
                  </div>
                  <div>
                    <Label htmlFor="sd-sfp">SF ujung</Label>
                    <Input id="sd-sfp" inputMode="decimal" value={params.sf_ujung} onChange={(e) => set("sf_ujung", e.target.value)} />
                  </div>
                  <div>
                    <Label htmlFor="sd-sfs">SF selimut</Label>
                    <Input id="sd-sfs" inputMode="decimal" value={params.sf_selimut} onChange={(e) => set("sf_selimut", e.target.value)} />
                  </div>
                </div>
                <FieldHint>Kosongkan bentuk dan dimensi bila hanya butuh tabel qc, JHP, dan FR. Metode Meyerhof; SF mengikuti pedoman kampus Anda.</FieldHint>
              </div>

              {facts && Object.keys(facts.fields).length > 0 && (
                <div className="rounded-card border border-hairline p-3 text-[13px]">
                  <p className="mb-1 font-semibold">Diambil dari naskah (kutipan asli)</p>
                  <ul className="space-y-1">
                    {Object.entries(facts.fields).map(([k, v]) => (
                      <li key={k}>
                        <span className="font-medium">{FIELD_LABEL[k] ?? k}: {v.nilai}</span> <span className="text-black/55">&ldquo;{v.kutipan}&rdquo;</span>
                      </li>
                    ))}
                  </ul>
                  {facts.dibuang.length > 0 && <p className="mt-1 text-[12px] text-black/50">{facts.dibuang.length} isian dibuang karena kutipannya tidak cocok dengan naskah.</p>}
                </div>
              )}

              <label className="flex items-start gap-2 text-[13px] text-black/75">
                <input type="checkbox" className="mt-0.5" checked={checked} onChange={(e) => setChecked(e.target.checked)} />
                Saya sudah mencocokkan kurva di atas dengan PDF asli{hasPile ? " dan data tiang dengan rencana penelitian saya" : ""}.
              </label>
              <Button onClick={run} loading={busy === "calc"} disabled={busy !== null || !checked}>
                {busy !== "calc" && <Calculator size={15} />} {result ? "Hitung ulang" : "Hitung dan simpan ke Bab IV"}
              </Button>
            </>
          )}

          {msg && <p className={msg.ok ? "text-[13px] text-[#0a5f1e]" : "text-[13px] text-vermillion"}>{msg.text}</p>}

          {result && (
            <div className="space-y-4">
              {result.warnings.length > 0 && (
                <ul className="space-y-1 rounded-card border border-marigold bg-marigold/20 p-3 text-[13px] text-black/80">
                  {result.warnings.map((w, i) => (
                    <li key={i}>{w}</li>
                  ))}
                </ul>
              )}
              {result.tables.slice(0, 1).concat(result.tables.filter((t) => t.title.startsWith("Daya dukung"))).map((t) => (
                <div key={t.title} className="overflow-x-auto">
                  <p className="mb-1.5 text-[13px] font-semibold">{t.title}</p>
                  <table className="w-full border-collapse text-[13px]">
                    <thead>
                      <tr>{t.columns.map((c) => <th key={c} className="border border-hairline bg-black/[0.03] px-2 py-1.5 text-left font-medium">{c}</th>)}</tr>
                    </thead>
                    <tbody>
                      {t.rows.map((r, i) => (
                        <tr key={i}>{r.map((cell, j) => <td key={j} className="border border-hairline px-2 py-1.5">{cell}</td>)}</tr>
                      ))}
                    </tbody>
                  </table>
                  {t.note && <p className="mt-1 text-[12px] text-black/50">{t.note}</p>}
                </div>
              ))}
              <p className="text-[12.5px] text-black/55">Tabel profil per 1 m dan rata-rata per lapisan juga tersimpan; lihat di daftar tabel Bab IV.</p>
              {result.steps.length > 0 && (
                <ol className="list-decimal space-y-1 pl-5 text-[13px] text-black/75">
                  {result.steps.map((s, i) => <li key={i}>{s}</li>)}
                </ol>
              )}
            </div>
          )}
        </div>
      )}
    </Card>
  );
}
