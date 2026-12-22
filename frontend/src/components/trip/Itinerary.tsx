"use client";

import { Clock, ExternalLink, Moon, Sun, Sunrise } from "lucide-react";
import { useChatStore } from "@/lib/store";
import type { DayPlan } from "@/lib/types";

const SLOTS = [
  { key: "morning", label: "Morning", icon: Sunrise, tone: "text-sun bg-sun/15" },
  { key: "afternoon", label: "Afternoon", icon: Sun, tone: "text-coral bg-coral/15" },
  { key: "evening", label: "Evening", icon: Moon, tone: "text-ocean bg-ocean/15" },
] as const;

export function Itinerary() {
  const { packages, selectedPackage } = useChatStore();
  const pkg = packages?.[selectedPackage];
  if (!pkg) return null;

  return (
    <div className="h-full overflow-auto p-6">
      <ol className="relative mx-auto max-w-3xl space-y-6 border-l-2 border-dashed border-ocean/25 pl-8">
        {pkg.daily_plan.map((d) => <Day key={d.day} d={d} />)}
      </ol>
    </div>
  );
}

function Day({ d }: { d: DayPlan }) {
  return (
    <li className="relative">
      <span className="absolute -left-[2.9rem] flex h-9 w-9 items-center justify-center rounded-full bg-ocean font-display text-sm font-semibold text-white ring-4 ring-sand">{d.day}</span>
      <article className="overflow-hidden rounded-3xl border border-border bg-white shadow-sm">
        <div className="relative flex h-24 items-end overflow-hidden bg-gradient-to-r from-ocean to-ocean-dark p-5">
          {d.image && (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={d.image} alt="" className="absolute inset-0 h-full w-full object-cover opacity-60" />
          )}
          <div className="absolute inset-0 bg-gradient-to-t from-ink/80 to-transparent" />
          <h3 className="relative font-display text-xl font-semibold text-white">Day {d.day}: {d.theme}</h3>
        </div>
        <div className="space-y-4 p-5">
          {SLOTS.map(({ key, label, icon: Icon, tone }) => d[key]?.length > 0 && (
            <div key={key} className="flex gap-3">
              <span className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full ${tone}`}><Icon className="h-4 w-4" /></span>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">{label}</p>
                {d[key].map((line, i) => <p key={i} className="mt-1 text-sm leading-relaxed text-ink">{line}</p>)}
              </div>
            </div>
          ))}
          {d.activities.length > 0 && (
            <div className="flex flex-wrap gap-2 border-t border-border pt-4">
              {d.activities.map((a) => (
                <a key={a.name} href={a.booking_link} target="_blank" rel="noreferrer"
                  className="inline-flex items-center gap-2 rounded-full border border-border bg-sand/70 px-3 py-1.5 text-xs text-ink transition hover:border-ocean hover:bg-white">
                  <span className="font-medium">{a.name}</span>
                  {a.duration && <span className="inline-flex items-center gap-1 text-muted-foreground"><Clock className="h-3 w-3" />{a.duration}</span>}
                  {a.price && <span className="font-semibold text-ocean">{a.price}</span>}
                  <ExternalLink className="h-3 w-3 text-muted-foreground" />
                </a>
              ))}
            </div>
          )}
        </div>
      </article>
    </li>
  );
}
