from typing import Dict, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.core.llm import get_llm
from app.core.state import TripState, DayPlan
import json
import re

def planner_node(state: TripState) -> Dict:
    """
    Generates a high-level day-by-day itinerary skeleton.
    """
    prefs = state.get('user_preferences', {})
    if not prefs:
        return {"status": "skipped"}
    
    llm = get_llm()
    if not llm:
        return {}

    
    # Calculate duration (mock logic for now, real logic would parse dates)
    duration = 3 # Default
    start_date = prefs.get('start_date', 'unknown date')
    end_date = prefs.get('end_date', 'unknown date')

    if start_date and end_date:
        # Simple mock duration calculation
        duration = 4 
        
    # Ensure interests is a list of strings
    raw_interests = prefs.get('interests')
    if isinstance(raw_interests, str):
        interests_list = [raw_interests]
    elif isinstance(raw_interests, list):
        interests_list = raw_interests
    else:
        interests_list = []

    destination = prefs.get('destination', 'a destination')
    budget = prefs.get('budget', 'any')
    interests = ", ".join(interests_list)
    days = duration # Use 'days' for the prompt variable

    prompt = f"""
    You are an expert Senior Travel Agent at a high-end boutique agency. Your goal is to create a highly detailed, premium day-by-day itinerary for a trip to {destination}.
    
    Trip Details:
    - Duration: {days} days
    - Dates: {start_date} to {end_date}
    - Budget: {budget}
    - Interests: {interests}
    
    Requirements:
    1.  **Theme per Day**: Give each day a specific, evocative theme (e.g., "Cultural Immersion & Culinary Delights", "Adventure & Nature's Wonders").
    2.  **Detailed Timing**: For Morning, Afternoon, and Evening, provide specific activities with REALISTIC estimated times (e.g., "09:00 AM - 11:30 AM: Visit Fort Aguada").
    3.  **Logistics**: You MUST mention travel time and mode of transport between locations (e.g., "Travel: 30 mins by taxi").
    4.  **Variety**: Mix sightseeing, relaxation, and dining. Suggest specific famous restaurants or cafes if possible.
    5.  **Rich Descriptions**: Write 1-2 sentences describing WHY the user should visit each place.
    
    Format your response as a JSON object with a key "itinerary" containing a list of day objects.
    Each day object must have: 
    - "day" (int)
    - "theme" (str)
    - "morning" (list of str) - detailed strings with times
    - "afternoon" (list of str) - detailed strings with times
    - "evening" (list of str) - detailed strings with times
    """
    
    try:
        response = llm.invoke(prompt)
        # Parse JSON (simple parsing for now, could be robustified)
        
        content = response.content
        # Extract JSON block
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            json_str = match.group(0)
            data = json.loads(json_str)
            skeleton = data.get("itinerary", [])
            return {
                "itinerary_skeleton": skeleton,
                "status": "planning"
            }
        else:
            print("Planner Error: No JSON found")
            return {"status": "error"}
            
    except Exception as e:
        print(f"Planner Error: {e}")
        return {"status": "error"}
