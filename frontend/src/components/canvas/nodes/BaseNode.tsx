import { memo, ReactNode } from 'react';
import { Handle, Position } from 'reactflow';
import { cn } from '@/lib/utils';

interface BaseNodeProps {
  data: { label: string; icon?: ReactNode; description?: string };
  selected?: boolean;
  className?: string;
}

export const BaseNode = memo(({ data, selected, className }: BaseNodeProps) => (
  <div className={cn('w-64 rounded-2xl bg-gradient-to-br from-ocean to-ocean-dark p-4 text-white shadow-lg', selected && 'ring-2 ring-coral', className)}>
    <div className="flex items-center gap-2">
      {data.icon && <div className="rounded-lg bg-white/15 p-1.5">{data.icon}</div>}
      <h3 className="font-display text-base font-semibold leading-tight">{data.label}</h3>
    </div>
    {data.description && <p className="mt-1.5 text-xs text-white/80">{data.description}</p>}
    <Handle type="target" position={Position.Top} className="!h-3 !w-3 !border-2 !border-white !bg-coral" />
    <Handle type="source" position={Position.Bottom} className="!h-3 !w-3 !border-2 !border-white !bg-coral" />
  </div>
));
BaseNode.displayName = 'BaseNode';
