import { memo } from 'react';
import { MapPin } from 'lucide-react';
import { BaseNode } from './BaseNode';

export const TripNode = memo((props: any) => {
  return (
    <BaseNode
      {...props}
      data={{
        ...props.data,
        icon: <MapPin className="w-4 h-4" />,
      }}
      className="border-primary/50 bg-primary/5"
    />
  );
});

TripNode.displayName = 'TripNode';
