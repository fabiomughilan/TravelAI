from typing import Annotated, Any, Dict, List, Optional, TypedDict
from langgraph.graph.message import add_messages


class UserPreferences(TypedDict, total=False):
    origin: Optional[str]
    destination: Optional[str]
    start_date: Optional[str]      # ISO YYYY-MM-DD
    end_date: Optional[str]        # ISO YYYY-MM-DD
    duration_days: Optional[int]
    budget: Optional[str]          # "low" | "medium" | "high" or an amount like "₹30000"
    interests: List[str]
    pax: Optional[int]


class TripState(TypedDict, total=False):
    messages: Annotated[List[Any], add_messages]   # kept per thread by the checkpointer: this is the conversation memory
    user_preferences: UserPreferences
    missing_info: List[str]
    transport_options: List[Dict[str, Any]]
    hotel_options: List[Dict[str, Any]]
    activity_options: List[Dict[str, Any]]
    itinerary_skeleton: List[Dict[str, Any]]
    final_itinerary: Dict[str, Any]
    packages: Optional[Dict[str, Dict[str, Any]]]  # budget / standard / premium
    recommended_package: Optional[str]
    warnings: List[str]
    status: str   # extracting | planning | completed | needs_info | error
