import { ChatInterface } from "@/components/chat/ChatInterface";
import { Header } from "@/components/layout/Header";
import { Workspace } from "@/components/trip/Workspace";

export default function Home() {
  return (
    <div className="flex h-screen w-full flex-col overflow-hidden">
      <Header />
      <main className="flex min-h-0 flex-1 gap-4 p-4 pt-0">
        <aside className="h-full w-[380px] shrink-0 overflow-hidden rounded-3xl border border-border bg-white shadow-[0_8px_32px_rgba(18,49,58,0.10)]">
          <ChatInterface />
        </aside>
        <section className="relative h-full min-w-0 flex-1 overflow-hidden rounded-3xl border border-border bg-white/70 shadow-[0_8px_32px_rgba(18,49,58,0.08)] backdrop-blur">
          <Workspace />
        </section>
      </main>
    </div>
  );
}
