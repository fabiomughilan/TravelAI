import { memo } from 'react';
import { Calendar, Sun, Moon, Coffee } from 'lucide-react';
import { RichTripNode } from './RichTripNode';

interface DayPlanCardProps {
  data: {
    label: string; // e.g. "Day 1: Arrival"
    description: string; // Theme
    activities: string[];
    morning?: string[] | string;
    afternoon?: string[] | string;
    evening?: string[] | string;
    image?: string;
  };
  selected?: boolean;
}

export const DayPlanCard = memo(({ data, selected }: DayPlanCardProps) => {
  const renderActivities = (activities: string[] | string | undefined) => {
    if (!activities) return null;
    const list = Array.isArray(activities) ? activities : [activities];
    return (
      <div className="flex flex-col gap-1">
        {list.map((act, i) => (
          <div key={i} className="text-gray-300 text-[11px] leading-tight">{act}</div>
        ))}
      </div>
    );
  };

  return (
    <RichTripNode
      data={{
        label: data.label,
        description: data.description,
        icon: <Calendar className="w-4 h-4 text-blue-400" />,
        image: data.image
      }}
      selected={selected}
      className="w-[400px] glass-card border-l-4 border-l-blue-500" 
    >
        <div className="space-y-4 mt-2">
            {data.morning && (
                <div className="flex gap-3 text-xs group">
                    <div className="w-8 flex flex-col items-center gap-1 text-yellow-400 pt-1">
                        <Coffee className="w-4 h-4 group-hover:scale-110 transition-transform" />
                        <span className="text-[9px] font-bold opacity-70 tracking-wider">AM</span>
                    </div>
                    <div className="flex-1 p-2 rounded bg-white/5 border border-white/5">
                        {renderActivities(data.morning)}
                    </div>
                </div>
            )}
            {data.afternoon && (
                <div className="flex gap-3 text-xs group">
                    <div className="w-8 flex flex-col items-center gap-1 text-orange-400 pt-1">
                        <Sun className="w-4 h-4 group-hover:scale-110 transition-transform" />
                        <span className="text-[9px] font-bold opacity-70 tracking-wider">PM</span>
                    </div>
                    <div className="flex-1 p-2 rounded bg-white/5 border border-white/5">
                        {renderActivities(data.afternoon)}
                    </div>
                </div>
            )}
            {data.evening && (
                <div className="flex gap-3 text-xs group">
                    <div className="w-8 flex flex-col items-center gap-1 text-indigo-400 pt-1">
                        <Moon className="w-4 h-4 group-hover:scale-110 transition-transform" />
                        <span className="text-[9px] font-bold opacity-70 tracking-wider">EVE</span>
                    </div>
                    <div className="flex-1 p-2 rounded bg-white/5 border border-white/5">
                        {renderActivities(data.evening)}
                    </div>
                </div>
            )}
        </div>
    </RichTripNode>
  );
});

DayPlanCard.displayName = 'DayPlanCard';
