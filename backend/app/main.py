from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.core.graph import app_graph

app = FastAPI(title="AI Trip Planner API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    thread_id: Optional[str] = "default"

@app.get("/")
def read_root():
    return {"message": "Welcome to AI Trip Planner API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Process a user message through the LangGraph workflow.
    """
    inputs = {
        "messages": [("user", request.message)],
        "user_preferences": {}, # In a real app, we'd load this from DB
        "missing_info": [],
        "itinerary_skeleton": [],
        "transport_options": [],
        "hotel_options": [],
        "activity_options": [],
        "final_itinerary": {},
        "status": "start"
    }
    
    try:
        # Run the graph
        # Note: In a real app with persistence, we'd pass thread_id config
        result = await app_graph.ainvoke(inputs)
        
        # Determine response
        if result.get("missing_info"):
            # AI needs to ask a question
            # AI needs to ask a question
            missing = result.get('missing_info') or []
            if isinstance(missing, list):
                missing_str = ", ".join(missing)
            else:
                missing_str = str(missing)
            response_text = f"I need a bit more info: {missing_str}?"
        elif result.get("final_itinerary"):
            response_text = "I've planned your trip! Check out the itinerary."
        else:
            response_text = "I'm working on it..."

        return {
            "response": response_text,
            "state": result # Return full state for debugging/frontend
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
