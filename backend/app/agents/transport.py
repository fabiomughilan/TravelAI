from typing import Dict
from app.core.state import TripState
from app.services.mock_apis import search_flights, search_trains

def transport_node(state: TripState) -> Dict:
    """
    Searches for transport options based on preferences.
    """
    prefs = state.get('user_preferences', {})
    origin = prefs.get('origin')
    destination = prefs.get('destination')
    date = prefs.get('start_date')
    end_date = prefs.get('end_date')
    
    if not (origin and destination and date):
        return {"transport_options": []}
    
    # Mock logic: search both flights and trains
    flights = search_flights(origin, destination, date, end_date)
    trains = search_trains(origin, destination, date, end_date)
    
    return {
        "transport_options": flights + trains
    }
