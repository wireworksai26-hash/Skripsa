"use client";

import type { Brief, BriefFacts, InisiasiForm } from "@/lib/types";

const LABEL: Record<string, string> = {
  judul: "Judul",
  variabel_x: "Variabel X",
  variabel_y: "Variabel Y",
  subjek: "Lokasi / subjek",
  jenis_metode: "Jenis metode",
  topik: "Topik",
  fenomena: "Fenomena",
  masalah: "Research problem",
  teori: "Teori",
  metode: "Metode",
};

/** Isian kerangka dari hasil baca naskah. Kolom yang sudah Anda isi tidak ditimpa. */
export function mergeBrief(current: Brief, f: BriefFacts): Brief {
  const v = (k: string) => f.fields[k]?.nilai ?? "";
  const pick = (cur: string, next: string) => (cur.trim() ? cur : next);
  return {
    topic: pick(current.topic, v("topik")),
    phenomenon: pick(current.phenomenon, v("fenomena")),
    problem: pick(current.problem, v("masalah")),
    theory: pick(current.theory, v("teori")),
    method: pick(current.method, v("metode")),
  };
}

export function mergeForm(current: InisiasiForm, f: BriefFacts): Partial<InisiasiForm> {
  const v = (k: string) => f.fields[k]?.nilai ?? "";
  const out: Partial<InisiasiForm> = {};
  if (!current.topic.trim() && v("judul")) out.topic = v("judul");
  if (!current.variableX.trim() && v("variabel_x")) out.variableX = v("variabel_x");
  if (!current.variableY.trim() && v("variabel_y")) out.variableY = v("variabel_y");
  if (!current.subject.trim() && v("subjek")) out.subject = v("subjek");
  const m = v("jenis_metode");
  if (m === "KUANTITATIF" || m === "KUALITATIF" || m === "MIXED_METHODS" || m === "RND") out.method = m;
  return out;
}

/** Daftar isian yang ditemukan beserta kutipan aslinya, supaya pengguna bisa mencocokkan dengan naskahnya. */
export function FactsList({ facts }: { facts: BriefFacts }) {
  const entries = Object.entries(facts.fields);
  if (entries.length === 0) return null;
  return (
    <div className="rounded-card border border-hairline p-3 text-[13px]">
      <p className="mb-1 font-semibold">Diambil dari naskah Anda (kutipan asli)</p>
      <ul className="space-y-1.5">
        {entries.map(([k, v]) => (
          <li key={k}>
            <span className="font-medium">{LABEL[k] ?? k}</span> <span className="text-black/55">&ldquo;{v.kutipan}&rdquo;</span>
          </li>
        ))}
      </ul>
      {facts.dibuang.length > 0 && <p className="mt-1.5 text-[12px] text-black/50">{facts.dibuang.length} isian dibuang karena kutipannya tidak cocok dengan naskah.</p>}
    </div>
  );
}
