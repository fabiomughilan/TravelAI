import { ChatInterface } from "@/components/chat/ChatInterface";
import { TripCanvas } from "@/components/canvas/TripCanvas";

export default function Home() {
  return (
    <main className="flex h-screen w-full overflow-hidden">
      {/* Left Sidebar: Chat */}
      <div className="w-[400px] h-full border-r flex-shrink-0 bg-background z-10">
        <ChatInterface />
      </div>

      {/* Main Area: Canvas */}
      <div className="flex-1 h-full relative">
        <TripCanvas />
      </div>
    </main>
  );
}
