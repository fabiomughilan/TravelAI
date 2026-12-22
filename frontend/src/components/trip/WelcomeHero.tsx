"use client";

import { ArrowUpRight } from "lucide-react";
import { useChat } from "@/lib/useChat";

const PLACES = [
  { name: "Goa", tag: "Beaches, seafood, sunsets", prompt: "3 days in Goa from Mumbai, beaches and food", img: "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=900&q=80" },
  { name: "Jaipur", tag: "Forts, palaces, bazaars", prompt: "Weekend in Jaipur for 2, heritage, medium budget", img: "https://images.unsplash.com/photo-1599661046289-e31897846e41?w=900&q=80" },
  { name: "Kerala", tag: "Backwaters, hills, tea", prompt: "5 days in Kerala from Bengaluru, nature and food", img: "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=900&q=80" },
  { name: "Manali", tag: "Mountains and adventure", prompt: "4 days in Manali from Delhi, adventure, high budget", img: "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=900&q=80" },
];

export function WelcomeHero() {
  const send = useChat();
  return (
    <div className="h-full overflow-auto p-8">
      <div className="mx-auto max-w-3xl">
        <p className="text-sm font-medium uppercase tracking-widest text-coral">Your next adventure</p>
        <h2 className="mt-2 font-display text-5xl font-semibold leading-tight text-ink">
          Where to <span className="text-gradient">next?</span>
        </h2>
        <p className="mt-3 max-w-xl text-base text-muted-foreground">
          Describe a trip in the chat. I will compare transport, stays and a day-by-day plan in three packages, with the total cost worked out for your group.
        </p>

        <div className="mt-8 grid grid-cols-2 gap-4">
          {PLACES.map((p) => (
            <button key={p.name} onClick={() => send(p.prompt)}
              className="group relative h-48 overflow-hidden rounded-3xl text-left shadow-md transition hover:-translate-y-1 hover:shadow-xl">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={p.img} alt="" className="absolute inset-0 h-full w-full object-cover transition duration-500 group-hover:scale-105" />
              <div className="absolute inset-0 bg-gradient-to-t from-ink/85 via-ink/20 to-transparent" />
              <div className="absolute bottom-4 left-5 right-5 flex items-end justify-between text-white">
                <div>
                  <h3 className="font-display text-2xl font-semibold">{p.name}</h3>
                  <p className="text-xs text-white/80">{p.tag}</p>
                </div>
                <span className="flex h-9 w-9 items-center justify-center rounded-full bg-white/90 text-ink transition group-hover:bg-coral group-hover:text-white">
                  <ArrowUpRight className="h-4 w-4" />
                </span>
              </div>
            </button>
          ))}
        </div>
        <p className="mt-6 text-xs text-muted-foreground">Prices and availability are sample estimates, not live fares.</p>
      </div>
    </div>
  );
}
