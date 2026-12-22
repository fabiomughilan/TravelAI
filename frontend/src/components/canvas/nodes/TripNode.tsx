import { memo } from 'react';
import type { NodeProps } from 'reactflow';
import { MapPin } from 'lucide-react';
import { BaseNode } from './BaseNode';

export const TripNode = memo((props: NodeProps) => {
  return (
    <BaseNode
      {...props}
      data={{
        ...props.data,
        icon: <MapPin className="w-4 h-4" />,
      }}
      className="border-0"
    />
  );
});

TripNode.displayName = 'TripNode';
