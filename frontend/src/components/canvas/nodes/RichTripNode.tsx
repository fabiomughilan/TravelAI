import { memo, ReactNode } from 'react';
import { Handle, Position } from 'reactflow';
import { cn } from '@/lib/utils';

interface RichTripNodeProps {
  data: {
    label: string;
    icon?: ReactNode;
    description?: string;
    meta?: ReactNode; // For price, time, etc.
    image?: string;
  };
  selected?: boolean;
  className?: string;
  children?: ReactNode;
}

export const RichTripNode = memo(({ data, selected, className, children }: RichTripNodeProps) => {
  return (
    <div className={cn(
      "w-80 rounded-xl overflow-hidden glass-card",
      selected && "ring-1 ring-primary border-primary shadow-[0_0_30px_-5px_rgba(var(--primary),0.3)]",
      className
    )}>
      {/* Header Image or Color Strip */}
      {data.image ? (
        <div className="h-32 w-full relative">
            <img src={data.image} alt={data.label} className="w-full h-full object-cover" />
            <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent" />
        </div>
      ) : (
        <div className="h-2 w-full bg-gradient-to-r from-primary to-purple-600" />
      )}
      
      <div className="p-4">
        <div className="flex items-start justify-between gap-3 mb-2">
            <div className="flex items-center gap-2">
                {data.icon && <div className="text-primary p-2 bg-white/5 rounded-lg">{data.icon}</div>}
                <div>
                    <h3 className="font-semibold text-white text-sm leading-tight">{data.label}</h3>
                    {data.description && <p className="text-xs text-gray-400 mt-0.5">{data.description}</p>}
                </div>
            </div>
            {data.meta && <div className="text-xs font-medium text-primary bg-primary/10 px-2 py-1 rounded-full">{data.meta}</div>}
        </div>
        
        {children && <div className="mt-3 pt-3 border-t border-white/10">{children}</div>}
      </div>

      <Handle type="target" position={Position.Top} className="w-3 h-3 !bg-primary border-2 border-black" />
      <Handle type="source" position={Position.Bottom} className="w-3 h-3 !bg-primary border-2 border-black" />
    </div>
  );
});

RichTripNode.displayName = 'RichTripNode';
