import { memo, ReactNode } from 'react';
import { Handle, Position } from 'reactflow';
import { cn } from '@/lib/utils';

interface RichTripNodeProps {
  data: { label: string; icon?: ReactNode; description?: string; meta?: ReactNode; image?: string };
  selected?: boolean;
  className?: string;
  children?: ReactNode;
}

export const RichTripNode = memo(({ data, selected, className, children }: RichTripNodeProps) => (
  <div className={cn('w-80 overflow-hidden rounded-2xl glass-card', selected && 'ring-2 ring-ocean/60', className)}>
    {data.image ? (
      <div className="relative h-32 w-full">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={data.image} alt={data.label} className="h-full w-full object-cover" />
        <div className="absolute inset-0 bg-gradient-to-t from-ink/60 to-transparent" />
      </div>
    ) : (
      <div className="h-2 w-full bg-gradient-to-r from-ocean via-sun to-coral" />
    )}
    <div className="p-4">
      <div className="mb-2 flex items-start justify-between gap-3">
        <div className="flex items-center gap-2">
          {data.icon && <div className="rounded-lg bg-ocean/10 p-2 text-ocean">{data.icon}</div>}
          <div>
            <h3 className="text-sm font-semibold leading-tight text-ink">{data.label}</h3>
            {data.description && <p className="mt-0.5 text-xs text-muted-foreground">{data.description}</p>}
          </div>
        </div>
        {data.meta && <div className="rounded-full bg-ocean/10 px-2 py-1 text-xs font-semibold text-ocean">{data.meta}</div>}
      </div>
      {children && <div className="mt-3 border-t border-border pt-3">{children}</div>}
    </div>
    <Handle type="target" position={Position.Top} className="!h-3 !w-3 !border-2 !border-white !bg-ocean" />
    <Handle type="source" position={Position.Bottom} className="!h-3 !w-3 !border-2 !border-white !bg-ocean" />
  </div>
));
RichTripNode.displayName = 'RichTripNode';
