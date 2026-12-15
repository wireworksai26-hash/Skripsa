"use client";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { FieldHint, Input, Label, Textarea } from "@/components/ui/field";
import { DataSourceButtons, hasUnreadCell } from "@/components/visual/data-source-buttons";
import { api } from "@/lib/api";
import type { SondirPoint } from "@/lib/types";
import { Database, FileText, Plus, Trash2 } from "lucide-react";
import { useRef, useState } from "react";

export interface PendingData {
  title: string;
  content: string;
  /** Titik sondir dari PDF grafik; dihitung dan disimpan ke Bab IV begitu proyek dibuat. */
  sondir?: SondirPoint[];
}

/** Data penelitian yang sudah dimiliki sejak awal (mis. setelah sempro). Disimpan ke proyek begitu proyek dibuat. */
export function InitialData({ value, onChange }: { value: PendingData[]; onChange: (v: PendingData[]) => void }) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [reading, setReading] = useState(false);
  const pdfRef = useRef<HTMLInputElement>(null);

  const readPdf = async (file: File) => {
    setReading(true);
    setMsg(null);
    try {
      const r = await api.sondirReadNew(file);
      onChange([...value, { title: `Data sondir ${r.lokasi_pdf || file.name.replace(/\.pdf$/i, "")}`.slice(0, 150), content: "", sondir: r.soundings }]);
      setMsg({ ok: true, text: `${r.soundings.length} titik sondir terbaca dari PDF. Kurvanya bisa diperiksa dan tiangnya diatur di Langkah 5 setelah proyek dibuat.` });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof Error ? e.message : "PDF gagal dibaca" });
    } finally {
      setReading(false);
      if (pdfRef.current) pdfRef.current.value = "";
    }
  };

  const add = () => {
    if (hasUnreadCell(content)) {
      setMsg({ ok: false, text: 'Masih ada sel bertanda "?" (tidak terbaca dari foto). Isi dari lembar asli dulu.' });
      return;
    }
    onChange([...value, { title: title.trim(), content: content.trim() }]);
    setTitle("");
    setContent("");
    setMsg(null);
  };

  return (
    <Card>
      <div className="flex items-center gap-2 text-[13px] font-semibold text-brand">
        <Database size={14} /> Data penelitian awal (opsional)
      </div>
      <p className="mt-1 text-[13px] leading-relaxed text-graphite">
        Sudah punya data hasil penelitian? Masukkan sekarang sebagai tabel: CSV, Excel, atau foto tabel yang dibaca menjadi teks untuk Anda periksa. Data diolah di Langkah 5 untuk Bab IV.
      </p>
      {value.length > 0 && (
        <ul className="mt-3 space-y-1.5 text-[13px]">
          {value.map((d, i) => (
            <li key={i} className="flex items-center gap-2 rounded-card border border-hairline px-3 py-2">
              <span className="min-w-0 flex-1 truncate font-medium">{d.title}</span>
              <span className="text-black/40">{d.sondir ? `${d.sondir.length} titik sondir` : `${d.content.split("\n").length - 1} baris`}</span>
              <button type="button" aria-label={`Hapus ${d.title}`} className="rounded p-1 text-black/40 hover:text-vermillion" onClick={() => onChange(value.filter((_, j) => j !== i))}>
                <Trash2 size={14} />
              </button>
            </li>
          ))}
        </ul>
      )}
      <div className="mt-3 grid gap-3">
        <div>
          <Label htmlFor="idtitle">Nama data</Label>
          <Input id="idtitle" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Mis. Hasil uji kuat tekan beton 28 hari" />
        </div>
        <div>
          <Label htmlFor="idcontent">Isi tabel</Label>
          <Textarea id="idcontent" rows={5} value={content} onChange={(e) => setContent(e.target.value)} placeholder={"Baris pertama = judul kolom. Contoh:\nKode;Beban (kN);Diameter (mm)\nS1;412,5;150"} />
          <FieldHint>Pemisah koma, titik koma, atau tab. Untuk perhitungan uji laboratorium Teknik Sipil dari foto, pakai kartu di Langkah 5.</FieldHint>
        </div>
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <input ref={pdfRef} type="file" accept="application/pdf" className="sr-only" aria-label="PDF grafik sondir" onChange={(e) => { const f = e.target.files?.[0]; if (f) void readPdf(f); }} />
        <Button variant="ghost" onClick={() => pdfRef.current?.click()} loading={reading}>
          {!reading && <FileText size={15} />} PDF sondir
        </Button>
        <DataSourceButtons
          onError={(t) => setMsg({ ok: false, text: t })}
          onLoaded={(d) => {
            setContent(d.content);
            if (!title.trim()) setTitle(d.name);
            setMsg(d.notice ? { ok: true, text: d.notice } : null);
          }}
        />
        <Button onClick={add} disabled={!title.trim() || content.trim().length < 5}>
          <Plus size={15} /> Tambahkan data
        </Button>
      </div>
      {msg && <p className={msg.ok ? "mt-3 text-[13px] text-[#0a5f1e]" : "mt-3 text-[13px] text-vermillion"}>{msg.text}</p>}
    </Card>
  );
}
