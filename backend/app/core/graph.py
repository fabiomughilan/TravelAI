from langgraph.graph import StateGraph, END
from app.core.state import TripState
from app.agents.extraction import extraction_node
from app.agents.planner import planner_node
from app.agents.transport import transport_node
from app.agents.hotel import hotel_node
from app.agents.activity import activity_node
from app.agents.booking import booking_node

def router(state: TripState):
    """
    Decides the next step based on missing info.
    """
    if state.get("missing_info"):
        return END  # Ask user for more info
    return "planner"

def create_graph():
    workflow = StateGraph(TripState)
    
    # Add nodes
    workflow.add_node("extraction", extraction_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("transport", transport_node)
    workflow.add_node("hotel", hotel_node)
    workflow.add_node("activity", activity_node)
    workflow.add_node("booking", booking_node)
    
    # Add edges
    workflow.set_entry_point("extraction")
    
    workflow.add_conditional_edges(
        "extraction",
        router,
        {
            END: END,
            "planner": "planner"
        }
    )
    
    # After planner, run searches in parallel (conceptually, LangGraph runs them sequentially unless configured otherwise, 
    # but we can just edge them to run one after another or fan-out if supported. 
    # For simplicity here, we'll chain them: Planner -> Transport -> Hotel -> Activity -> Booking)
    
    workflow.add_edge("planner", "transport")
    workflow.add_edge("transport", "hotel")
    workflow.add_edge("hotel", "activity")
    workflow.add_edge("activity", "booking")
    workflow.add_edge("booking", END)
    
    return workflow.compile()

app_graph = create_graph()
