"use client";

import { CheckoutDialog } from "@/components/billing/checkout-dialog";
import { PlanGrid } from "@/components/billing/plan-grid";
import { Card } from "@/components/ui/card";
import { Pill } from "@/components/ui/pill";
import { billingApi, type BillingStatus, type Checkout } from "@/lib/api";
import { useProject } from "@/lib/store";
import { Loader2 } from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

export default function PaketPage() {
  const project = useProject((s) => s.project);
  const [status, setStatus] = useState<BillingStatus | null>(null);
  const [checkout, setCheckout] = useState<Checkout | null>(null);
  const [busy, setBusy] = useState<"BASIC" | "PREMIUM" | null>(null);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    if (!project) return;
    try {
      setStatus(await billingApi.status(project.id));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Status paket gagal dimuat");
    }
  }, [project]);

  useEffect(() => {
    void reload();
  }, [reload]);

  if (!project) {
    return (
      <Card>
        <p className="text-[14px] text-graphite">Buka atau buat proyek dulu, lalu pilih paketnya di sini.</p>
        <Link href="/proyek" className="mt-3 inline-block text-[14px] font-medium text-brand">
          Ke daftar proyek →
        </Link>
      </Card>
    );
  }

  const choose = async (plan: "BASIC" | "PREMIUM") => {
    setBusy(plan);
    setError(null);
    try {
      setCheckout(await billingApi.checkout(project.id, plan));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Tagihan gagal dibuat");
    } finally {
      setBusy(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="t-heading">Paket untuk proyek ini</h1>
          {status && <Pill tone={status.plan === "FREE" ? "midnight" : "green"}>Aktif: {status.label}</Pill>}
        </div>
        <p className="mt-2 max-w-2xl text-[14px] leading-relaxed text-graphite">
          Bayar sekali per proyek lewat QRIS, tanpa langganan. Setelah bukti bayar terkirim, paket langsung aktif. Proyek lain punya paketnya sendiri.
        </p>
        {status && status.plan !== "PREMIUM" && (
          <p className="mt-1 text-[12.5px] text-black/55">
            Foto terbaca: {status.photo_reads} dari {status.photo_limit}.
          </p>
        )}
      </div>
      {error && <p className="text-[13px] text-vermillion">{error}</p>}
      {!status && !error && <Loader2 className="animate-spin text-brand" />}
      {status && <PlanGrid current={status.plan} onChoose={choose} busy={busy} />}
      {checkout && <CheckoutDialog checkout={checkout} onClose={() => setCheckout(null)} onPaid={() => void reload()} />}
    </div>
  );
}
