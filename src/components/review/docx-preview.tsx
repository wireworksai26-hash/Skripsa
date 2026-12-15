"use client";

import { Button } from "@/components/ui/button";
import { docxFileName, saveBlob, type ExportOptions } from "@/lib/export-docx";
import type { ThesisProject } from "@/lib/types";
import { Download, Loader2, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";

/**
 * Pratinjau berkas .docx persis seperti yang akan diunduh: berkas dibuat di peramban, dirender ke halaman,
 * dan tombol Unduh memakai berkas yang sama (bukan dibuat ulang).
 */
export function DocxPreview({ project, opts, onClose }: { project: ThesisProject; opts: ExportOptions; onClose: () => void }) {
  const host = useRef<HTMLDivElement>(null);
  const blobRef = useRef<Blob | null>(null);
  const [state, setState] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState<string | null>(null);
  const [pages, setPages] = useState(0);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [{ buildDocx }, { renderAsync }] = await Promise.all([import("@/lib/export-docx"), import("docx-preview")]);
        const { blob } = await buildDocx(project, {}, opts);
        if (cancelled || !host.current) return;
        blobRef.current = blob;
        host.current.innerHTML = "";
        await renderAsync(blob, host.current, undefined, {
          className: "docx",
          inWrapper: true,
          breakPages: true,
          ignoreLastRenderedPageBreak: false,
          renderHeaders: true,
          renderFooters: true,
          renderFootnotes: true,
        });
        if (cancelled) return;
        setPages(host.current.querySelectorAll("section.docx").length);
        setState("ready");
      } catch (e) {
        if (!cancelled) {
          setError(e instanceof Error ? e.message : "Pratinjau gagal dibuat");
          setState("error");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const download = () => {
    if (blobRef.current) saveBlob(blobRef.current, docxFileName(project));
  };

  // Di-portal ke <body>: induk bertransformasi/beranimasi membuat `fixed` terpotong sebesar induknya.
  return createPortal(
    <div className="fixed inset-0 z-[100] flex flex-col bg-black/60" role="dialog" aria-modal="true" aria-label="Pratinjau dokumen">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-hairline bg-white px-4 py-2.5">
        <div className="min-w-0">
          <p className="truncate text-[14px] font-semibold">Pratinjau dokumen</p>
          <p className="text-[12px] text-black/55">
            {state === "ready" ? `${pages} halaman · tampilan mendekati Word; nomor halaman dan daftar isi dimuat penuh saat dibuka di Word` : state === "loading" ? "Menyusun dokumen…" : ""}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button onClick={download} disabled={state !== "ready"}>
            <Download size={15} /> Unduh .docx
          </Button>
          <button type="button" aria-label="Tutup pratinjau" className="rounded p-2 hover:bg-black/5" onClick={onClose}>
            <X size={18} />
          </button>
        </div>
      </div>
      <div className="relative flex-1 overflow-auto bg-[#d9d9d9] p-3 sm:p-6">
        {state === "loading" && (
          <p className="absolute inset-x-0 top-10 flex items-center justify-center gap-2 text-[13px] text-black/60">
            <Loader2 size={16} className="animate-spin" /> Menyusun pratinjau…
          </p>
        )}
        {state === "error" && <p className="mx-auto max-w-md rounded-card bg-white p-4 text-[13px] text-vermillion">{error}</p>}
        <div ref={host} className="docx-host mx-auto" />
      </div>
    </div>,
    document.body
  );
}
