import { ArrowRight, Clock, Plane, Train } from 'lucide-react';
import { Handle, Position } from 'reactflow';

interface TransportCardProps {
  data: {
    label: string; description: string; type: string; price: string; duration: string;
    return_departure?: string; return_arrival?: string; return_duration?: string;
  };
}

export function TransportCard({ data }: TransportCardProps) {
  const isFlight = data.type.toLowerCase() === 'flight';
  return (
    <div className="glass-card w-[350px] rounded-2xl border-l-4 border-l-ocean p-4">
      <div className="mb-3 flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-ocean/10">
            {isFlight ? <Plane className="h-5 w-5 text-ocean" /> : <Train className="h-5 w-5 text-ocean" />}
          </div>
          <div>
            <h3 className="font-semibold capitalize text-ink">{data.label}</h3>
            <p className="text-xs text-muted-foreground">{data.description}</p>
          </div>
        </div>
        <span className="text-lg font-bold text-ocean">{data.price}</span>
      </div>
      <div className="flex items-center justify-between text-xs text-muted-foreground">
        <span className="rounded bg-ocean/10 px-2 py-0.5 font-medium text-ocean">Outbound</span>
        <span className="flex items-center gap-1"><Clock className="h-3 w-3" />{data.duration}</span>
      </div>
      {data.return_departure && (
        <div className="mt-3 space-y-2 border-t border-border pt-3 text-xs text-muted-foreground">
          <div className="flex items-center justify-between">
            <span className="rounded bg-coral/10 px-2 py-0.5 font-medium text-coral">Return</span>
            <span className="flex items-center gap-1"><Clock className="h-3 w-3" />{data.return_duration}</span>
          </div>
          <div className="flex justify-between"><span>{data.return_departure}</span><ArrowRight className="h-3 w-3" /><span>{data.return_arrival}</span></div>
        </div>
      )}
      <Handle type="target" position={Position.Top} className="!h-3 !w-3 !border-2 !border-white !bg-ocean" />
      <Handle type="source" position={Position.Bottom} className="!h-3 !w-3 !border-2 !border-white !bg-ocean" />
    </div>
  );
}
