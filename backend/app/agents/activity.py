from typing import Dict
from app.core.state import TripState
from app.services.mock_apis import search_activities

def activity_node(state: TripState) -> Dict:
    """
    Searches for activity options based on preferences.
    """
    prefs = state.get('user_preferences', {})
    destination = prefs.get('destination')
    interests = prefs.get('interests', [])
    
    if not destination:
        return {"activity_options": []}
    
    activities = search_activities(destination, interests)
    
    return {
        "activity_options": activities
    }
