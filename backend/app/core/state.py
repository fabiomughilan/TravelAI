from typing import TypedDict, List, Dict, Optional, Any, Annotated
from langgraph.graph.message import add_messages

class UserPreferences(TypedDict):
    origin: Optional[str]
    destination: Optional[str]
    start_date: Optional[str]
    end_date: Optional[str]
    budget: Optional[str]  # e.g., "low", "medium", "high" or specific amount
    interests: List[str]
    pax: Optional[str] # Number of travelers

class DayPlan(TypedDict):
    day: int
    theme: str
    morning: List[str]
    afternoon: List[str]
    evening: List[str]

class TransportOption(TypedDict):
    type: str # flight, train, bus
    provider: str
    departure: str
    arrival: str
    price: str
    booking_link: str
    duration: str
    return_departure: Optional[str]
    return_arrival: Optional[str]
    return_duration: Optional[str]

class HotelOption(TypedDict):
    name: str
    location: str
    rating: float
    price_per_night: str
    booking_link: str
    image: Optional[str]

class ActivityOption(TypedDict):
    name: str
    location: str
    duration: str
    price: str
    booking_link: str
    image: Optional[str]

class TripState(TypedDict):
    messages: Annotated[List[Any], add_messages]
    user_preferences: UserPreferences
    missing_info: List[str]
    
    # The high-level skeleton
    itinerary_skeleton: List[DayPlan]
    
    # Options fetched by agents
    transport_options: List[TransportOption]
    hotel_options: List[HotelOption]
    activity_options: List[ActivityOption]
    
    # Final selections (could be auto-selected or user-selected)
    final_itinerary: Dict[str, Any] 
    packages: Optional[Dict[str, Dict[str, Any]]] # Budget, Standard, Premium
    
    status: str # "extracting", "planning", "searching", "reviewing", "completed"
