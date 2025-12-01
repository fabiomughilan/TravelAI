from app.agents.extraction import extraction_node
from app.core.state import TripState

def test_extraction():
    print("Testing Extraction Agent with Groq...")
    
    state = {
        "messages": [
            {"role": "user", "content": "Plan a trip to Goa for 3 days.", "type": "human"}
        ]
    }
    
    result = extraction_node(state)
    print("Result:", result)

if __name__ == "__main__":
    test_extraction()
