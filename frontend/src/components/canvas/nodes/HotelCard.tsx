import { memo } from 'react';
import { Building2, Star } from 'lucide-react';
import { RichTripNode } from './RichTripNode';

interface HotelCardProps {
  data: {
    label: string; // Hotel Name
    description: string; // e.g. "Luxury Resort"
    rating?: number;
    price?: string;
    image?: string;
  };
  selected?: boolean;
}

export const HotelCard = memo(({ data, selected }: HotelCardProps) => {
  return (
    <RichTripNode
      data={{
        label: data.label,
        description: data.description,
        icon: <Building2 className="w-4 h-4" />,
        meta: data.price,
        image: data.image
      }}
      selected={selected}
      className="border-l-4 border-l-yellow-500"
    >
        {data.rating && (
            <div className="flex items-center justify-between mt-1">
                <div className="flex items-center gap-0.5">
                    {[...Array(5)].map((_, i) => (
                        <Star 
                            key={i} 
                            className={`w-3 h-3 ${i < Math.floor(data.rating!) ? 'fill-yellow-400 text-yellow-400' : 'fill-gray-600 text-gray-600'}`} 
                        />
                    ))}
                </div>
                <span className="text-xs text-yellow-200 font-medium">{data.rating} Stars</span>
            </div>
        )}
    </RichTripNode>
  );
});

HotelCard.displayName = 'HotelCard';
