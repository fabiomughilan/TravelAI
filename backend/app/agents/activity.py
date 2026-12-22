from ..core.state import TripState
from ..services.providers import get_provider


def activity_node(state: TripState) -> dict:
    p = state.get("user_preferences") or {}
    dest = p.get("destination")
    return {"activity_options": get_provider().search_activities(dest, p.get("interests") or []) if dest else []}
