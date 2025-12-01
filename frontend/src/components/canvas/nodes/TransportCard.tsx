import { Plane, Train, Clock, ArrowRight } from 'lucide-react';

interface TransportCardProps {
  data: {
    label: string;
    description: string;
    type: string;
    price: string;
    duration: string;
    return_departure?: string;
    return_arrival?: string;
    return_duration?: string;
  };
}

export function TransportCard({ data }: TransportCardProps) {
  const isFlight = data.type.toLowerCase() === 'flight';
  
  return (
    <div className="glass-card w-[350px] p-4 rounded-xl border-l-4 border-blue-500">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-full bg-blue-500/20 flex items-center justify-center">
            {isFlight ? <Plane className="h-5 w-5 text-blue-400" /> : <Train className="h-5 w-5 text-blue-400" />}
          </div>
          <div>
            <h3 className="font-semibold text-white">{data.label}</h3>
            <p className="text-xs text-gray-400">{data.description}</p>
          </div>
        </div>
        <span className="text-lg font-bold text-blue-400">{data.price}</span>
      </div>
      
      {/* Outbound */}
      <div className="space-y-2 mb-3">
        <div className="flex items-center justify-between text-xs text-gray-300">
            <span className="bg-blue-500/10 px-2 py-0.5 rounded text-blue-300">Outbound</span>
            <div className="flex items-center gap-1">
                <Clock className="h-3 w-3" />
                <span>{data.duration}</span>
            </div>
        </div>
      </div>

      {/* Return */}
      {data.return_departure && (
        <div className="space-y-2 mt-3 pt-3 border-t border-white/10">
            <div className="flex items-center justify-between text-xs text-gray-300">
                <span className="bg-blue-500/10 px-2 py-0.5 rounded text-blue-300">Return</span>
                <div className="flex items-center gap-1">
                    <Clock className="h-3 w-3" />
                    <span>{data.return_duration}</span>
                </div>
            </div>
            <div className="flex justify-between text-xs text-gray-400">
                <span>{data.return_departure}</span>
                <ArrowRight className="h-3 w-3" />
                <span>{data.return_arrival}</span>
            </div>
        </div>
      )}
    </div>
  );
}
