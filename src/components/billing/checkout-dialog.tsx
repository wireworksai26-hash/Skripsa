"use client";

import { Button } from "@/components/ui/button";
import { billingApi, type Checkout } from "@/lib/api";
import { rupiah } from "@/lib/plans-copy";
import { CheckCircle2, Loader2, Upload, X } from "lucide-react";
import { useRef, useState } from "react";

/** QRIS dinamis: nominal terkunci. Setelah bukti bayar dikirim dan terbaca cocok, paket langsung aktif. */
export function CheckoutDialog({ checkout, onClose, onPaid }: { checkout: Checkout; onClose: () => void; onPaid: () => void }) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [done, setDone] = useState<string | null>(null);

  const send = async (f: File) => {
    setBusy(true);
    setError(null);
    try {
      const r = await billingApi.sendProof(checkout.payment_id, f);
      setDone(r.message);
      onPaid();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Bukti gagal dikirim");
    } finally {
      setBusy(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  return (
    <div className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4" role="dialog" aria-modal="true" aria-label="Pembayaran QRIS">
      <div className="max-h-[92dvh] w-full max-w-md overflow-y-auto rounded-card bg-white p-6 shadow-xl">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="t-heading-sm">Bayar paket {checkout.plan === "BASIC" ? "Basic" : "Premium"}</h2>
            <p className="mt-1 text-[13px] text-black/60">Scan dengan GoPay, OVO, DANA, ShopeePay, atau m-banking.</p>
          </div>
          <button type="button" aria-label="Tutup" className="rounded p-1 hover:bg-black/5" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        {done ? (
          <div className="mt-6 text-center">
            <CheckCircle2 size={44} className="mx-auto text-[#0a5f1e]" />
            <p className="mt-3 text-[15px] font-semibold">Paket aktif</p>
            <p className="mt-1 text-[13px] text-black/65">{done}</p>
            <Button className="mt-5" onClick={onClose}>
              Mulai pakai
            </Button>
          </div>
        ) : (
          <>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={checkout.qr_png} alt={`QRIS pembayaran ${rupiah(checkout.amount)}`} className="mx-auto mt-4 h-60 w-60 rounded-btn border border-hairline" />
            <p className="mt-3 text-center text-[12.5px] text-black/60">{checkout.merchant}</p>
            <p className="mt-1 text-center text-[26px] font-bold tracking-tight">{rupiah(checkout.amount)}</p>
            <p className="text-center text-[12.5px] text-black/60">
              {rupiah(checkout.base_amount)}
              {checkout.promo ? " (harga perkenalan)" : ""}
              {checkout.unique_code > 0 ? ` + kode unik ${rupiah(checkout.unique_code)} agar pembayaranmu cocok dengan tagihan ini` : ""}. Nominal sudah terkunci di QRIS.
            </p>
            <ol className="mt-4 list-decimal space-y-1 pl-5 text-[13px] text-graphite">
              <li>Scan QRIS ini dan bayar tepat {rupiah(checkout.amount)}.</li>
              <li>Tangkap layar bukti pembayaran yang berhasil.</li>
              <li>Kirim bukti di bawah. Paket langsung aktif.</li>
            </ol>
            <input ref={fileRef} type="file" accept="image/jpeg,image/png,image/webp" className="sr-only" aria-label="Bukti pembayaran" onChange={(e) => e.target.files?.[0] && void send(e.target.files[0])} />
            <Button className="mt-4 w-full" onClick={() => fileRef.current?.click()} disabled={busy}>
              {busy ? <Loader2 size={15} className="animate-spin" /> : <Upload size={15} />} Kirim bukti bayar
            </Button>
            {error && <p className="mt-3 text-[13px] text-vermillion">{error}</p>}
            <p className="mt-3 text-[11.5px] leading-relaxed text-black/45">
              Tagihan berlaku {checkout.expires_in_hours} jam. Gambar bukti tidak disimpan; yang tercatat hanya hasil pembacaannya. Bukti yang tidak cocok dengan tagihan ditolak.
            </p>
          </>
        )}
      </div>
    </div>
  );
}
