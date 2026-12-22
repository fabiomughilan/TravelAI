import { memo } from 'react';
import { Calendar, Moon, Sun, Sunrise } from 'lucide-react';
import { RichTripNode } from './RichTripNode';

interface DayPlanCardProps {
  data: {
    label: string; description: string; activities: string[];
    morning?: string[]; afternoon?: string[]; evening?: string[]; image?: string | null;
  };
  selected?: boolean;
}

const Slot = ({ icon, tone, label, lines }: { icon: React.ReactNode; tone: string; label: string; lines?: string[] }) =>
  lines && lines.length > 0 ? (
    <div className="flex gap-3 text-xs">
      <div className={`flex w-8 flex-col items-center gap-1 pt-1 ${tone}`}>{icon}<span className="text-[9px] font-bold tracking-wider opacity-70">{label}</span></div>
      <div className="flex-1 space-y-1 rounded-lg bg-sand/70 p-2 text-[11px] leading-snug text-ink">
        {lines.map((l, i) => <p key={i}>{l}</p>)}
      </div>
    </div>
  ) : null;

export const DayPlanCard = memo(({ data, selected }: DayPlanCardProps) => (
  <RichTripNode
    data={{ label: data.label, description: data.description, icon: <Calendar className="h-4 w-4" />, image: data.image ?? undefined }}
    selected={selected}
    className="w-[400px] border-l-4 border-l-coral"
  >
    <div className="space-y-3">
      <Slot icon={<Sunrise className="h-4 w-4" />} tone="text-sun" label="AM" lines={data.morning} />
      <Slot icon={<Sun className="h-4 w-4" />} tone="text-coral" label="PM" lines={data.afternoon} />
      <Slot icon={<Moon className="h-4 w-4" />} tone="text-ocean" label="EVE" lines={data.evening} />
    </div>
  </RichTripNode>
));
DayPlanCard.displayName = 'DayPlanCard';
