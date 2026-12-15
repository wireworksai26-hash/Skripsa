"use client";

import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import { Camera, FileUp } from "lucide-react";
import { useRef, useState } from "react";

/** Sel yang tidak terbaca dari foto ditandai "?"; data dengan sel seperti itu belum boleh disimpan. */
export const hasUnreadCell = (content: string) => content.split(/\r?\n/).some((line) => line.split(/[;\t,]/).some((c) => c.trim() === "?"));

export interface LoadedData {
  content: string;
  name: string;
  notice: string;
  fromPhoto: boolean;
}

/** Tiga jalan masuk data tabel: berkas CSV/teks, Excel (.xlsx), atau foto tabel yang dibaca menjadi teks untuk diperiksa. */
export function DataSourceButtons({ onLoaded, onError, disabled }: { onLoaded: (d: LoadedData) => void; onError: (m: string) => void; disabled?: boolean }) {
  const fileRef = useRef<HTMLInputElement>(null);
  const photoRef = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState<"file" | "photo" | null>(null);

  const stem = (n: string) => n.replace(/\.[^.]+$/, "");

  const loadFile = async (f: File) => {
    setBusy("file");
    try {
      if (/\.xlsx$/i.test(f.name)) {
        const r = await api.parseSheet(f);
        onLoaded({ content: r.content, name: stem(f.name), notice: `Lembar "${r.sheet}": ${r.rows} baris, ${r.columns} kolom dibaca.`, fromPhoto: false });
      } else {
        onLoaded({ content: await f.text(), name: stem(f.name), notice: "", fromPhoto: false });
      }
    } catch (e) {
      onError(e instanceof Error ? e.message : "Berkas gagal dibaca");
    } finally {
      setBusy(null);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const loadPhoto = async (f: File) => {
    setBusy("photo");
    try {
      const r = await api.extractTableImage(f);
      const unread = r.unreadable_cells > 0 ? `${r.unreadable_cells} sel tidak terbaca (bertanda ?); isi dari lembar aslinya. ` : "";
      onLoaded({
        content: r.content,
        name: stem(f.name),
        notice: `${r.rows} baris dibaca dari foto (${r.provider}). ${unread}Cocokkan setiap angka dengan lembar aslinya sebelum menyimpan.${r.catatan ? ` Catatan pembaca: ${r.catatan}` : ""}`,
        fromPhoto: true,
      });
    } catch (e) {
      onError(e instanceof Error ? e.message : "Foto gagal dibaca");
    } finally {
      setBusy(null);
      if (photoRef.current) photoRef.current.value = "";
    }
  };

  return (
    <>
      <input ref={fileRef} type="file" accept=".csv,.tsv,.txt,.md,.xlsx,text/plain,text/csv" className="sr-only" aria-label="Berkas data" onChange={(e) => e.target.files?.[0] && void loadFile(e.target.files[0])} />
      <input ref={photoRef} type="file" accept="image/jpeg,image/png,image/webp" capture="environment" className="sr-only" aria-label="Foto tabel data" onChange={(e) => e.target.files?.[0] && void loadPhoto(e.target.files[0])} />
      <Button variant="ghost" onClick={() => fileRef.current?.click()} loading={busy === "file"} disabled={disabled || busy !== null}>
        {busy !== "file" && <FileUp size={15} />} Unggah CSV atau Excel
      </Button>
      <Button variant="ghost" onClick={() => photoRef.current?.click()} loading={busy === "photo"} disabled={disabled || busy !== null}>
        {busy !== "photo" && <Camera size={15} />} Baca tabel dari foto
      </Button>
    </>
  );
}
