from typing import Dict, Any
from app.core.state import TripState

def booking_node(state: TripState) -> Dict:
    """
    Aggregates all options and creates the final itinerary structure.
    """
    skeleton = state.get('itinerary_skeleton', [])
    transport = state.get('transport_options', [])
    hotels = state.get('hotel_options', [])
    activities = state.get('activity_options', [])
    
    # Simple logic: Pick the first option for now (or just list them)
    # In a real app, this would involve user selection or smarter AI ranking.
    
    selected_transport = transport[0] if transport else None
    selected_hotel = hotels[0] if hotels else None
    
    try:
        # Safe access to destination
        destination = state.get('user_preferences', {}).get('destination', 'Unknown Destination')
        
        # Sort options by price (mock logic: assuming price string "₹XXXX" can be parsed)
        def parse_price(p):
            return int(p.replace('₹', '').replace(',', '').strip()) if p and '₹' in p else 0

        transport.sort(key=lambda x: parse_price(x.get('price', '0')))
        hotels.sort(key=lambda x: parse_price(x.get('price_per_night', '0')))
        
        # Create 3 tiers
        packages = {}
        tiers = ["Budget", "Standard", "Premium"]
        
        for i, tier in enumerate(tiers):
            # Select options based on tier
            # Budget: Cheapest (index 0)
            # Standard: Middle (index len//2)
            # Premium: Most expensive (index -1)
            
            t_idx = 0 if i == 0 else len(transport) // 2 if i == 1 else -1
            h_idx = 0 if i == 0 else len(hotels) // 2 if i == 1 else -1
            
            sel_transport = transport[t_idx] if transport else None
            sel_hotel = hotels[h_idx] if hotels else None
            
            daily_plan = []
            activity_idx = 0
            
            # Create daily plan for this tier
            for day in skeleton:
                day_activities = []
                # Assign 1-2 activities per day
                if activity_idx < len(activities):
                    day_activities.append(activities[activity_idx])
                    activity_idx += 1
                if activity_idx < len(activities):
                    day_activities.append(activities[activity_idx])
                    activity_idx += 1
                    
                day_image = day_activities[0].get('image') if day_activities else None

                daily_plan.append({
                    "day": day['day'],
                    "theme": day['theme'],
                    "activities": day_activities,
                    "morning": day['morning'],
                    "afternoon": day['afternoon'],
                    "evening": day['evening'],
                    "image": day_image
                })
            
            packages[tier.lower()] = {
                "title": f"{tier} Trip to {destination}",
                "transport": sel_transport,
                "hotel": sel_hotel,
                "daily_plan": daily_plan
            }
            
        # Default to Standard for the 'final_itinerary' backward compatibility
        final_itinerary = packages.get('standard', {})

        return {
            "final_itinerary": final_itinerary,
            "packages": packages,
            "status": "reviewing"
        }
    except Exception as e:
        print(f"Booking Error: {e}")
        return {
            "final_itinerary": {},
            "status": "error"
        }
