from typing import Dict
from app.core.state import TripState
from app.services.mock_apis import search_hotels

def hotel_node(state: TripState) -> Dict:
    """
    Searches for hotel options based on preferences.
    """
    prefs = state.get('user_preferences', {})
    destination = prefs.get('destination')
    budget = prefs.get('budget', 'medium')
    
    if not destination:
        return {"hotel_options": []}
    
    hotels = search_hotels(destination, budget)
    
    return {
        "hotel_options": hotels
    }
