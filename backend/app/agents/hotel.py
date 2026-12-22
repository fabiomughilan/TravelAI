from ..core.state import TripState
from ..services.providers import get_provider


def hotel_node(state: TripState) -> dict:
    dest = (state.get("user_preferences") or {}).get("destination")
    return {"hotel_options": get_provider().search_hotels(dest) if dest else []}
