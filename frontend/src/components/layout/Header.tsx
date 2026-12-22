"use client";

import { Compass, Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { resetConversation } from "@/lib/api";
import { useChatStore } from "@/lib/store";

export function Header() {
  const reset = useChatStore((s) => s.reset);
  const hasTrip = useChatStore((s) => s.packages !== null || s.messages.length > 1);

  return (
    <header className="flex h-16 shrink-0 items-center justify-between px-6">
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-ocean text-white shadow-md shadow-ocean/30">
          <Compass className="h-5 w-5" />
        </div>
        <div className="leading-tight">
          <h1 className="font-display text-xl font-semibold text-ink">TravelAI</h1>
          <p className="text-[11px] text-muted-foreground">Plan the whole trip in one chat</p>
        </div>
      </div>
      <Button
        variant="outline"
        className="rounded-full border-ocean/30 bg-white text-ocean hover:bg-ocean hover:text-white"
        disabled={!hasTrip}
        onClick={async () => { await resetConversation(); reset(); }}
      >
        <Plus className="h-4 w-4" /> New trip
      </Button>
    </header>
  );
}
