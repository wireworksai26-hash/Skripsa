"use client";

import { Button, ButtonLink } from "@/components/ui/button";
import { billingApi, type PlanKey, type PlanPrices } from "@/lib/api";
import { PLAN_COPY, rupiah } from "@/lib/plans-copy";
import { cn } from "@/lib/utils";
import { Check } from "lucide-react";
import { useEffect, useState } from "react";

const LEVEL: Record<PlanKey, number> = { FREE: 0, BASIC: 1, PREMIUM: 2 };

export function usePlanPrices() {
  const [prices, setPrices] = useState<PlanPrices | null>(null);
  useEffect(() => {
    let off = false;
    billingApi
      .plans()
      .then((p) => !off && setPrices(p))
      .catch(() => undefined); // tanpa server: tampilkan harga normal, tanpa klaim promo
    return () => {
      off = true;
    };
  }, []);
  return prices;
}

const NORMAL = { BASIC: 50000, PREMIUM: 99000 };

/** Tiga kartu paket. `current` + `onChoose` dipakai di dalam aplikasi; di landing tombolnya menuju formulir. */
export function PlanGrid({ current, onChoose, busy }: { current?: PlanKey; onChoose?: (p: "BASIC" | "PREMIUM") => void; busy?: PlanKey | null }) {
  const prices = usePlanPrices();
  const promo = !!prices?.promo;
  return (
    <div className="grid gap-4 md:grid-cols-3">
      {PLAN_COPY.map((p) => {
        const normal = p.key === "FREE" ? 0 : (prices?.plans[p.key as "BASIC" | "PREMIUM"].price ?? NORMAL[p.key as "BASIC" | "PREMIUM"]);
        const sale = p.key === "FREE" || !promo ? null : prices!.plans[p.key as "BASIC" | "PREMIUM"].promo_price;
        const owned = current ? LEVEL[current] >= LEVEL[p.key] : false;
        const isCurrent = current === p.key;
        return (
          <div key={p.key} className={cn("relative flex flex-col rounded-card border bg-white p-6", p.highlight ? "border-brand shadow-sm" : "border-hairline")}>
            {p.highlight && <span className="absolute -top-3 left-6 rounded-pill bg-brand px-3 py-0.5 text-[11.5px] font-semibold text-white">Paling dipilih untuk Bab IV</span>}
            <h3 className="t-heading-sm">{p.name}</h3>
            <p className="mt-1 text-[13px] text-black/60">{p.for}</p>
            <div className="mt-4 flex items-baseline gap-2">
              <span className="text-[30px] font-bold tracking-tight">{p.key === "FREE" ? "Rp0" : rupiah(sale ?? normal)}</span>
              {sale !== null && <span className="text-[14px] text-black/45 line-through">{rupiah(normal)}</span>}
            </div>
            <p className="text-[12px] text-black/55">{p.key === "FREE" ? "tanpa kartu" : "sekali bayar per proyek, tanpa langganan"}</p>
            {sale !== null && prices && (
              <p className="mt-1 text-[12px] font-medium text-brand">
                Harga perkenalan untuk {prices.promo_max_buyers} pembeli pertama atau sampai {new Date(prices.promo_until + "T00:00:00").toLocaleDateString("id-ID", { day: "numeric", month: "long", year: "numeric" })}.
              </p>
            )}
            <p className="mt-4 text-[14px] font-medium leading-snug">{p.outcome}</p>
            <ul className="mt-4 flex-1 space-y-2 text-[13.5px] leading-snug text-graphite">
              {p.features.map((f) => (
                <li key={f} className="flex gap-2">
                  <Check size={15} className="mt-0.5 shrink-0 text-brand" />
                  <span>{f}</span>
                </li>
              ))}
            </ul>
            <div className="mt-6">
              {onChoose && p.key !== "FREE" ? (
                <Button className="w-full" variant={p.highlight ? "primary" : "ghost"} disabled={owned || busy === p.key} onClick={() => onChoose(p.key as "BASIC" | "PREMIUM")}>
                  {isCurrent ? "Paket aktif" : owned ? "Sudah termasuk" : `Buka ${p.name}`}
                </Button>
              ) : (
                <ButtonLink className="w-full" variant={p.highlight ? "primary" : "ghost"} href="/proyek/1-inisiasi">
                  {p.key === "FREE" ? (onChoose ? (isCurrent ? "Paket aktif" : "Paket dasar") : "Coba gratis") : `Mulai dengan ${p.name}`}
                </ButtonLink>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
