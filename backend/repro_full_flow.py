import traceback
from app.core.graph import app_graph

def test_full_flow():
    print("Starting full flow test...")
    
    initial_state = {
        "messages": [
            {"role": "user", "content": "Plan a trip to Goa for 3 days. Budget is low. I like beaches.", "type": "human"}
        ]
    }
    
    try:
        print("Invoking graph...")
        result = app_graph.invoke(initial_state)
        print("Graph finished successfully.")
        print("Result keys:", result.keys())
        if 'final_itinerary' in result:
            print("Final Itinerary found.")
        else:
            print("No final itinerary.")
            
    except Exception:
        print("Graph execution failed!")
        traceback.print_exc()

if __name__ == "__main__":
    test_full_flow()
