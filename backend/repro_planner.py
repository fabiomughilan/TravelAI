from app.agents.planner import planner_node
from app.core.state import TripState

def test_planner_error():
    # Case 1: interests is None
    state_none = {
        "user_preferences": {
            "origin": "Mumbai",
            "destination": "Goa",
            "interests": None
        }
    }
    
    try:
        print("Testing interests=None...")
        planner_node(state_none)
        print("Success: interests=None handled.")
    except Exception as e:
        print(f"FAIL: interests=None caused {e}")

    # Case 2: interests is missing
    state_missing = {
        "user_preferences": {
            "origin": "Mumbai",
            "destination": "Goa"
        }
    }
    
    try:
        print("Testing interests=Missing...")
        planner_node(state_missing)
        print("Success: interests=Missing handled.")
    except Exception as e:
        print(f"FAIL: interests=Missing caused {e}")

if __name__ == "__main__":
    test_planner_error()
