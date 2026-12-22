from ..core.state import TripState
from ..services.providers import get_provider


def transport_node(state: TripState) -> dict:
    p = state.get("user_preferences") or {}
    if not (p.get("origin") and p.get("destination") and p.get("start_date")):
        return {"transport_options": []}
    return {"transport_options": get_provider().search_transport(p["origin"], p["destination"], p["start_date"], p.get("end_date"))}
