"use client";

import { CalendarDays, LayoutGrid, Network } from "lucide-react";
import { useChatStore, type View } from "@/lib/store";
import { cn } from "@/lib/utils";
import { TripCanvas } from "@/components/canvas/TripCanvas";
import { Itinerary } from "./Itinerary";
import { PackageCards } from "./PackageCards";
import { WelcomeHero } from "./WelcomeHero";

const TABS: { id: View; label: string; icon: typeof LayoutGrid }[] = [
  { id: "packages", label: "Packages", icon: LayoutGrid },
  { id: "itinerary", label: "Itinerary", icon: CalendarDays },
  { id: "canvas", label: "Canvas", icon: Network },
];

export function Workspace() {
  const { packages, view, setView, selectedPackage } = useChatStore();
  const isLoading = useChatStore((s) => s.isLoading);

  if (!packages) return isLoading ? <Planning /> : <WelcomeHero />;

  const pkg = packages[selectedPackage];
  return (
    <div className="@container flex h-full flex-col">
      <div className="flex items-center justify-between gap-4 border-b border-border px-6 py-3">
        <div className="min-w-0">
          <h2 className="truncate font-display text-lg font-semibold text-ink">{pkg?.title}</h2>
          {pkg?.cost && (
            <p className="text-xs text-muted-foreground">
              {pkg.cost.pax} traveller{pkg.cost.pax > 1 ? "s" : ""} · {pkg.cost.nights} night{pkg.cost.nights > 1 ? "s" : ""} · about {pkg.cost.formatted_total}
            </p>
          )}
        </div>
        <div role="tablist" className="flex rounded-full border border-border bg-sand p-1">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button key={id} role="tab" aria-selected={view === id} onClick={() => setView(id)}
              className={cn("flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-medium transition",
                view === id ? "bg-ocean text-white shadow" : "text-muted-foreground hover:text-ink")}>
              <Icon className="h-3.5 w-3.5" /> {label}
            </button>
          ))}
        </div>
      </div>
      <div className="min-h-0 flex-1">
        {view === "packages" && <PackageCards />}
        {view === "itinerary" && <Itinerary />}
        {view === "canvas" && <TripCanvas />}
      </div>
    </div>
  );
}

function Planning() {
  return (
    <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
      <div className="h-12 w-12 animate-spin rounded-full border-4 border-ocean/20 border-t-ocean" />
      <p className="font-display text-xl text-ink">Searching flights, stays and experiences...</p>
      <p className="text-sm text-muted-foreground">Building your Budget, Standard and Premium packages</p>
    </div>
  );
}
