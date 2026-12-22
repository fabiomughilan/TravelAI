"use client";

import { BedDouble, Check, Plane, Star, Train, TriangleAlert } from "lucide-react";
import { useChatStore } from "@/lib/store";
import { cn } from "@/lib/utils";
import type { TripPackage } from "@/lib/types";

const ORDER = ["budget", "standard", "premium"];
const inr = (n: number) => `₹${n.toLocaleString("en-IN")}`;

export function PackageCards() {
  const { packages, selectedPackage, recommended, selectPackage } = useChatStore();
  if (!packages) return null;

  return (
    <div className="h-full overflow-auto p-6">
      <div className="mx-auto grid max-w-5xl gap-5 @4xl:grid-cols-3">
        {ORDER.filter((k) => packages[k]).map((key) => (
          <Card key={key} name={key} pkg={packages[key]} selected={selectedPackage === key} recommended={recommended === key}
            onSelect={() => selectPackage(key)} onOpen={() => selectPackage(key, "itinerary")} />
        ))}
      </div>
      <p className="mx-auto mt-5 max-w-5xl text-xs text-muted-foreground">
        Totals are computed for your group: transport and activities per traveller, hotel per room per night. Sample estimates, not live fares.
      </p>
    </div>
  );
}

function Card({ name, pkg, selected, recommended, onSelect, onOpen }:
  { name: string; pkg: TripPackage; selected: boolean; recommended: boolean; onSelect: () => void; onOpen: () => void }) {
  const t = pkg.transport, h = pkg.hotel, c = pkg.cost;
  const Icon = t?.type?.toLowerCase() === "train" ? Train : Plane;
  return (
    <article onClick={onSelect}
      className={cn("relative flex cursor-pointer flex-col overflow-hidden rounded-3xl border bg-white transition hover:-translate-y-1 hover:shadow-xl",
        selected ? "border-ocean shadow-lg ring-2 ring-ocean/30" : "border-border shadow-sm")}>
      <div className="relative h-36">
        {h?.image
          // eslint-disable-next-line @next/next/no-img-element
          ? <img src={h.image} alt={h.name} className="h-full w-full object-cover" />
          : <div className="h-full w-full bg-gradient-to-br from-ocean to-sun" />}
        <div className="absolute inset-0 bg-gradient-to-t from-ink/70 to-transparent" />
        <span className="absolute left-4 top-4 rounded-full bg-white/95 px-3 py-1 text-xs font-semibold capitalize text-ink">{name}</span>
        {recommended && <span className="absolute right-4 top-4 rounded-full bg-coral px-3 py-1 text-xs font-semibold text-white shadow">Recommended</span>}
        <p className="absolute bottom-3 left-4 right-4 font-display text-lg font-semibold text-white">{h?.name ?? "Stay"}</p>
      </div>

      <div className="flex flex-1 flex-col gap-3 p-5 text-sm">
        {t && (
          <Row icon={<Icon className="h-4 w-4" />} title={t.provider} sub={`${t.duration} · ${t.type}`} value={t.price} />
        )}
        {h && (
          <Row icon={<BedDouble className="h-4 w-4" />} title={h.name}
            sub={<span className="inline-flex items-center gap-1"><Star className="h-3 w-3 fill-sun text-sun" />{h.rating} · per night</span>} value={h.price_per_night} />
        )}

        {c && (
          <dl className="mt-1 space-y-1.5 rounded-2xl bg-sand/80 p-3 text-xs">
            <Line k="Transport" v={inr(c.transport)} />
            <Line k={`Stay (${c.nights} night${c.nights > 1 ? "s" : ""}, ${c.rooms} room${c.rooms > 1 ? "s" : ""})`} v={inr(c.hotel)} />
            <Line k="Activities" v={inr(c.activities)} />
            <div className="flex items-baseline justify-between border-t border-border pt-2">
              <dt className="font-medium text-ink">Total</dt>
              <dd className="font-display text-xl font-semibold text-ink">{c.formatted_total}</dd>
            </div>
          </dl>
        )}

        {pkg.within_budget === true && <Badge ok><Check className="h-3 w-3" /> Within your budget</Badge>}
        {pkg.within_budget === false && <Badge><TriangleAlert className="h-3 w-3" /> Over your budget</Badge>}

        <button onClick={(e) => { e.stopPropagation(); onOpen(); }}
          className={cn("mt-auto rounded-full py-2.5 text-sm font-semibold transition",
            selected ? "bg-ocean text-white hover:bg-ocean-dark" : "border border-ocean/30 text-ocean hover:bg-ocean hover:text-white")}>
          View itinerary
        </button>
      </div>
    </article>
  );
}

function Row({ icon, title, sub, value }: { icon: React.ReactNode; title: string; sub: React.ReactNode; value: string }) {
  return (
    <div className="flex items-center gap-3">
      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-ocean/10 text-ocean">{icon}</span>
      <div className="min-w-0 flex-1"><p className="truncate font-medium text-ink">{title}</p><p className="text-xs capitalize text-muted-foreground">{sub}</p></div>
      <span className="text-sm font-semibold text-ink">{value}</span>
    </div>
  );
}
const Line = ({ k, v }: { k: string; v: string }) => (
  <div className="flex justify-between text-muted-foreground"><dt>{k}</dt><dd className="font-medium text-ink">{v}</dd></div>
);
const Badge = ({ children, ok }: { children: React.ReactNode; ok?: boolean }) => (
  <span className={cn("inline-flex w-fit items-center gap-1 rounded-full px-3 py-1 text-xs font-medium", ok ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700")}>{children}</span>
);
