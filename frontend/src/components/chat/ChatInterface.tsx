"use client";

import { Bot, Send, Sparkles, User } from "lucide-react";
import { useEffect, useRef } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useChat } from "@/lib/useChat";
import { useChatStore } from "@/lib/store";
import { cn } from "@/lib/utils";

const IDEAS = [
  "3 days in Goa from Mumbai, beaches and food",
  "Weekend in Jaipur for 2, heritage, medium budget",
  "5 days in Kerala from Bengaluru, nature",
];

export function ChatInterface() {
  const { messages, input, setInput, isLoading } = useChatStore();
  const send = useChat();
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-3 border-b border-border px-5 py-4">
        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-coral/15 text-coral">
          <Sparkles className="h-4 w-4" />
        </div>
        <div>
          <h2 className="font-display text-base font-semibold text-ink">Trip assistant</h2>
          <p className="text-xs text-muted-foreground">Tell me where, when and what you love</p>
        </div>
      </div>

      <ScrollArea className="flex-1 px-5">
        <div className="space-y-4 py-5">
          {messages.map((m) => (
            <div key={m.id} className={cn("flex gap-2.5", m.role === "user" && "flex-row-reverse")}>
              <div className={cn("mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full",
                m.role === "user" ? "bg-ocean/15 text-ocean" : "bg-sand text-coral")}>
                {m.role === "user" ? <User className="h-3.5 w-3.5" /> : <Bot className="h-3.5 w-3.5" />}
              </div>
              <div className={cn("max-w-[82%] px-4 py-2.5 text-sm leading-relaxed",
                m.role === "user"
                  ? "rounded-2xl rounded-tr-md bg-ocean text-white shadow-sm"
                  : "rounded-2xl rounded-tl-md border border-border bg-sand/70 text-ink")}>
                {m.content}
              </div>
            </div>
          ))}

          {messages.length === 1 && !isLoading && (
            <div className="flex flex-wrap gap-2 pl-9">
              {IDEAS.map((idea) => (
                <button key={idea} onClick={() => send(idea)}
                  className="rounded-full border border-ocean/25 bg-white px-3 py-1.5 text-left text-xs text-ocean transition hover:border-ocean hover:bg-ocean hover:text-white">
                  {idea}
                </button>
              ))}
            </div>
          )}

          {isLoading && (
            <div className="flex gap-2.5">
              <div className="mt-0.5 flex h-7 w-7 items-center justify-center rounded-full bg-sand text-coral"><Bot className="h-3.5 w-3.5" /></div>
              <div className="flex items-center gap-1 rounded-2xl rounded-tl-md border border-border bg-sand/70 px-4 py-3" aria-label="Planning your trip">
                {[0, 150, 300].map((d) => (
                  <span key={d} className="h-2 w-2 animate-bounce rounded-full bg-ocean/60" style={{ animationDelay: `${d}ms` }} />
                ))}
                <span className="ml-2 text-xs text-muted-foreground">Planning...</span>
              </div>
            </div>
          )}
          <div ref={endRef} />
        </div>
      </ScrollArea>

      <form
        onSubmit={(e) => { e.preventDefault(); send(input); }}
        className="border-t border-border p-4"
      >
        <div className="relative flex items-center">
          <Input
            placeholder="Describe your dream trip..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isLoading}
            maxLength={2000}
            aria-label="Message"
            className="h-12 rounded-full border-border bg-sand/60 pl-5 pr-14 text-sm shadow-none focus-visible:ring-ocean/40"
          />
          <Button type="submit" size="icon" disabled={isLoading || !input.trim()}
            className="absolute right-1.5 h-9 w-9 rounded-full bg-coral text-white shadow-md shadow-coral/30 hover:bg-coral/90">
            <Send className="h-4 w-4" />
            <span className="sr-only">Send</span>
          </Button>
        </div>
      </form>
    </div>
  );
}
