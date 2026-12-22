"""extraction -> (needs info? stop and ask) -> [transport | hotel | activity in parallel] -> planner -> booking.
Searching first lets the planner build days around real, bookable activities; the three searches are independent,
so they run in parallel. A checkpointer (set in main.py) keeps each thread's conversation and preferences."""
from langgraph.graph import END, StateGraph
from .state import TripState
from ..agents.activity import activity_node
from ..agents.booking import booking_node
from ..agents.extraction import extraction_node
from ..agents.hotel import hotel_node
from ..agents.planner import planner_node
from ..agents.transport import transport_node

SEARCHES = ["transport", "hotel", "activity"]


def router(state: TripState):
    return END if state.get("missing_info") or state.get("status") == "error" else SEARCHES


def create_graph(checkpointer=None):
    g = StateGraph(TripState)
    g.add_node("extraction", extraction_node)
    g.add_node("transport", transport_node)
    g.add_node("hotel", hotel_node)
    g.add_node("activity", activity_node)
    g.add_node("planner", planner_node)
    g.add_node("booking", booking_node)
    g.set_entry_point("extraction")
    g.add_conditional_edges("extraction", router, SEARCHES + [END])
    g.add_edge(SEARCHES, "planner")      # waits for all three searches
    g.add_edge("planner", "booking")
    g.add_edge("booking", END)
    return g.compile(checkpointer=checkpointer)
