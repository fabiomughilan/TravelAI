import { memo, ReactNode } from 'react';
import { Handle, Position } from 'reactflow';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface BaseNodeProps {
  data: {
    label: string;
    icon?: ReactNode;
    description?: string;
  };
  selected?: boolean;
  className?: string;
}

export const BaseNode = memo(({ data, selected, className }: BaseNodeProps) => {
  return (
    <Card className={cn("w-64 shadow-md transition-all", selected && "ring-2 ring-primary", className)}>
      <CardHeader className="p-4 pb-2 flex flex-row items-center gap-2 space-y-0">
        {data.icon && <div className="text-primary">{data.icon}</div>}
        <CardTitle className="text-sm font-medium">{data.label}</CardTitle>
      </CardHeader>
      {data.description && (
        <CardContent className="p-4 pt-0 text-xs text-muted-foreground">
          {data.description}
        </CardContent>
      )}
      <Handle type="target" position={Position.Top} className="w-3 h-3 bg-muted-foreground" />
      <Handle type="source" position={Position.Bottom} className="w-3 h-3 bg-muted-foreground" />
    </Card>
  );
});

BaseNode.displayName = 'BaseNode';
