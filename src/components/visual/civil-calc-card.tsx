"use client";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { FieldHint, Input, Label, Select } from "@/components/ui/field";
import { Pill } from "@/components/ui/pill";
import { api } from "@/lib/api";
import { useProject } from "@/lib/store";
import type { CivilCalculator, CivilResult } from "@/lib/types";
import { Calculator, Camera, Plus, Trash2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";

type Row = Record<string, string>;

const blankRow = (c: CivilCalculator): Row => Object.fromEntries(c.columns.map((col) => [col.key, ""]));

/**
 * Perhitungan data uji laboratorium (Teknik Sipil). Foto lembar data hanya dibaca menjadi angka untuk DIPERIKSA pengguna;
 * semua hasil dihitung di server dengan rumus tetap. Hasilnya menjadi tabel Bab IV beserta rumus dan contoh hitungnya.
 */
export function CivilCalcCard() {
  const project = useProject((s) => s.project);
  const reload = useProject((s) => s.reload);
  const [open, setOpen] = useState(project?.form.domain === "TEKNIK_SIPIL");
  const [catalog, setCatalog] = useState<CivilCalculator[]>([]);
  const [kind, setKind] = useState("");
  const [title, setTitle] = useState("");
  const [rows, setRows] = useState<Row[]>([]);
  const [params, setParams] = useState<Record<string, string>>({});
  const [fromPhoto, setFromPhoto] = useState(false);
  const [checked, setChecked] = useState(false);
  const [dataId, setDataId] = useState<string | undefined>();
  const [result, setResult] = useState<CivilResult | null>(null);
  const [busy, setBusy] = useState<"read" | "calc" | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const calc = catalog.find((c) => c.key === kind);

  useEffect(() => {
    if (!open || catalog.length > 0) return;
    api
      .civilCalculators()
      .then((c) => {
        setCatalog(c);
        if (c[0]) choose(c[0].key, c);
      })
      .catch((e) => setMsg({ ok: false, text: e instanceof Error ? e.message : "Daftar perhitungan gagal dimuat" }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  if (!project) return null;

  function choose(key: string, list: CivilCalculator[] = catalog) {
    const c = list.find((x) => x.key === key);
    if (!c) return;
    setKind(key);
    setTitle(c.title);
    setRows([blankRow(c), blankRow(c), blankRow(c)]);
    setParams(Object.fromEntries(c.params.map((p) => [p.key, p.default])));
    setFromPhoto(false);
    setChecked(false);
    setDataId(undefined);
    setResult(null);
    setMsg(null);
  }

  const setCell = (r: number, key: string, v: string) => setRows((rs) => rs.map((row, i) => (i === r ? { ...row, [key]: v } : row)));

  const readPhoto = async (file: File) => {
    if (!calc) return;
    setBusy("read");
    setMsg(null);
    try {
      const r = await api.civilExtract(project.id, calc.key, file);
      setRows(r.rows);
      setFromPhoto(true);
      setChecked(false);
      setResult(null);
      const extra = [r.unit_terbaca ? `Satuan terbaca: ${r.unit_terbaca}.` : "", r.catatan].filter(Boolean).join(" ");
      setMsg({
        ok: true,
        text: `${r.rows.length} baris dibaca (${r.provider}). ${r.unreadable_cells > 0 ? `${r.unreadable_cells} sel tidak terbaca, isi sendiri. ` : ""}Cocokkan setiap angka dengan lembar aslinya. ${extra}`.trim(),
      });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof Error ? e.message : "Gambar gagal dibaca" });
    } finally {
      setBusy(null);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const run = async () => {
    if (!calc) return;
    setBusy("calc");
    setMsg(null);
    try {
      const r = await api.civilCalculate(project.id, { kind: calc.key, title: title.trim() || calc.title, rows, params, data_id: dataId });
      setResult(r);
      setDataId(r.dataId);
      await reload();
      setMsg({ ok: true, text: "Selesai. Tabel hasil masuk ke Bab IV. Buat ulang subbab Bab IV di Langkah 4 agar penulis memakai hasil ini." });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof Error ? e.message : "Perhitungan gagal" });
    } finally {
      setBusy(null);
    }
  };

  const hasUnknown = rows.some((r) => Object.values(r).some((v) => v.trim() === "?"));

  return (
    <Card>
      <div className="flex flex-wrap items-center gap-2">
        <Pill tone="blue">
          <Calculator size={12} /> Teknik Sipil
        </Pill>
        {project.form.domain === "TEKNIK_SIPIL" && <Pill tone="green">Jurusan proyek ini</Pill>}
        <Button size="sm" variant="ghost" className="ml-auto" onClick={() => setOpen((o) => !o)} aria-expanded={open}>
          {open ? "Tutup" : "Buka"}
        </Button>
      </div>
      <h2 className="t-heading-sm mt-3">Perhitungan uji laboratorium</h2>
      <p className="mt-1 text-[13px] leading-relaxed text-graphite">
        Foto lembar data uji Anda, periksa angka yang terbaca, lalu hitung. Foto hanya dibaca menjadi angka; hasil dihitung dengan rumus tetap, lengkap dengan rumus dan contoh hitungnya.
      </p>

      {open && (
        <div className="mt-4 space-y-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label htmlFor="ckind">Jenis uji</Label>
              <Select id="ckind" value={kind} onChange={(e) => choose(e.target.value)}>
                {catalog.map((c) => (
                  <option key={c.key} value={c.key}>
                    {c.title}
                  </option>
                ))}
              </Select>
              {calc && <FieldHint>{calc.purpose}</FieldHint>}
            </div>
            <div>
              <Label htmlFor="ctitle">Nama data</Label>
              <Input id="ctitle" value={title} onChange={(e) => setTitle(e.target.value)} />
            </div>
          </div>

          {calc && (
            <>
              {calc.params.length > 0 && (
                <div className="grid gap-3 sm:grid-cols-3">
                  {calc.params.map((p) => (
                    <div key={p.key}>
                      <Label htmlFor={`cp-${p.key}`}>{p.label}</Label>
                      {p.options.length > 0 ? (
                        <Select id={`cp-${p.key}`} value={params[p.key] ?? ""} onChange={(e) => setParams((s) => ({ ...s, [p.key]: e.target.value }))}>
                          {p.options.map((o) => (
                            <option key={o} value={o}>
                              {o}
                            </option>
                          ))}
                        </Select>
                      ) : (
                        <Input id={`cp-${p.key}`} value={params[p.key] ?? ""} onChange={(e) => setParams((s) => ({ ...s, [p.key]: e.target.value }))} />
                      )}
                    </div>
                  ))}
                </div>
              )}

              <div className="flex flex-wrap items-center gap-2">
                <input
                  ref={fileRef}
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  capture="environment"
                  className="sr-only"
                  aria-label="Foto lembar data"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) void readPhoto(f);
                  }}
                />
                <Button variant="ghost" onClick={() => fileRef.current?.click()} loading={busy === "read"} disabled={busy !== null}>
                  {busy !== "read" && <Camera size={15} />} Baca dari foto
                </Button>
                <span className="text-[12.5px] text-black/50">{calc.hint}</span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full min-w-[420px] border-collapse text-[13px]">
                  <thead>
                    <tr>
                      {calc.columns.map((c) => (
                        <th key={c.key} className="px-1.5 pb-1.5 text-left font-medium text-black/70">
                          {c.label}
                          {c.unit ? <span className="text-black/40"> ({c.unit})</span> : null}
                        </th>
                      ))}
                      <th className="w-8" />
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((row, i) => (
                      <tr key={i}>
                        {calc.columns.map((c) => (
                          <td key={c.key} className="p-1">
                            <Input
                              aria-label={`${c.label} baris ${i + 1}`}
                              value={row[c.key] ?? ""}
                              onChange={(e) => setCell(i, c.key, e.target.value)}
                              className={row[c.key]?.trim() === "?" ? "!border-vermillion !ring-2 !ring-vermillion/20" : ""}
                              inputMode={c.key === "kode" || c.key === "tes" ? "text" : "decimal"}
                            />
                          </td>
                        ))}
                        <td className="p-1">
                          <button type="button" aria-label={`Hapus baris ${i + 1}`} className="rounded p-1.5 text-black/40 hover:text-vermillion" onClick={() => setRows((rs) => rs.filter((_, j) => j !== i))}>
                            <Trash2 size={14} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Button size="sm" variant="ghost" onClick={() => setRows((rs) => [...rs, blankRow(calc)])} disabled={rows.length >= 60}>
                  <Plus size={14} /> Tambah baris
                </Button>
                {hasUnknown && <span className="text-[12.5px] text-vermillion">Sel bertanda &quot;?&quot; belum terbaca; isi dari lembar aslinya.</span>}
              </div>

              {fromPhoto && (
                <label className="flex items-start gap-2 text-[13px] text-black/75">
                  <input type="checkbox" className="mt-0.5" checked={checked} onChange={(e) => setChecked(e.target.checked)} />
                  Saya sudah mencocokkan setiap angka di atas dengan lembar data asli.
                </label>
              )}

              <Button onClick={run} loading={busy === "calc"} disabled={busy !== null || rows.length === 0 || hasUnknown || (fromPhoto && !checked)}>
                {busy !== "calc" && <Calculator size={15} />} {dataId ? "Hitung ulang" : "Hitung"}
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
              {result.tables.map((t) => (
                <div key={t.title} className="overflow-x-auto">
                  <p className="mb-1.5 text-[13px] font-semibold">{t.title}</p>
                  <table className="w-full border-collapse text-[13px]">
                    <thead>
                      <tr>
                        {t.columns.map((c) => (
                          <th key={c} className="border border-hairline bg-black/[0.03] px-2 py-1.5 text-left font-medium">
                            {c}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {t.rows.map((r, i) => (
                        <tr key={i}>
                          {r.map((cell, j) => (
                            <td key={j} className="border border-hairline px-2 py-1.5">
                              {cell}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {t.note && <p className="mt-1 text-[12px] text-black/50">{t.note}</p>}
                </div>
              ))}
              {result.steps.length > 0 && (
                <div>
                  <p className="mb-1 text-[13px] font-semibold">Contoh hitung</p>
                  <ol className="list-decimal space-y-1 pl-5 text-[13px] text-black/75">
                    {result.steps.map((s, i) => (
                      <li key={i}>{s}</li>
                    ))}
                  </ol>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </Card>
  );
}
