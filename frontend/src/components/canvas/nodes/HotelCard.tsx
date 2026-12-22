import { memo } from 'react';
import { Building2, Star } from 'lucide-react';
import { RichTripNode } from './RichTripNode';

interface HotelCardProps {
  data: { label: string; description: string; rating?: number; price?: string; image?: string };
  selected?: boolean;
}

export const HotelCard = memo(({ data, selected }: HotelCardProps) => (
  <RichTripNode
    data={{ label: data.label, description: data.description, icon: <Building2 className="h-4 w-4" />, meta: data.price, image: data.image }}
    selected={selected}
    className="border-l-4 border-l-sun"
  >
    {data.rating && (
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-0.5">
          {[...Array(5)].map((_, i) => (
            <Star key={i} className={`h-3.5 w-3.5 ${i < Math.floor(data.rating!) ? 'fill-sun text-sun' : 'fill-border text-border'}`} />
          ))}
        </div>
        <span className="text-xs font-medium text-ink">{data.rating} rating · per night</span>
      </div>
    )}
  </RichTripNode>
));
HotelCard.displayName = 'HotelCard';
