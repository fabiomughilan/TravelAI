from typing import Dict, List, Optional
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.core.state import TripState
from app.core.llm import get_llm

from pydantic import BaseModel, Field

class UserPreferencesModel(BaseModel):
    origin: Optional[str] = Field(description="City of origin")
    destination: Optional[str] = Field(description="City of destination")
    start_date: Optional[str] = Field(description="Start date of the trip")
    end_date: Optional[str] = Field(description="End date of the trip")
    budget: Optional[str] = Field(description="Budget level (low, medium, high) or amount")
    interests: List[str] = Field(description="List of interests")
    pax: Optional[str] = Field(description="Number of travelers")

def extraction_node(state: TripState) -> Dict:
    """
    Extracts user preferences from the conversation history.
    """
    messages = state['messages']
    current_prefs = state.get('user_preferences', {})
    
    llm = get_llm()
    if not llm:
        return {"missing_info": ["API Key Missing"]}

    parser = JsonOutputParser(pydantic_object=UserPreferencesModel)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert travel assistant. Extract the following details from the user's input: "
                   "origin, destination, start_date, end_date, budget, interests, pax. "
                   "If a value is not mentioned, set it to null. "
                   "\n{format_instructions}"),
        ("user", "{input}")
    ])
    
    chain = prompt | llm | parser
    
    # Combine all user messages for context
    # Combine all user messages for context
    user_input = ""
    for m in messages:
        if isinstance(m, dict):
            if m.get('type') == 'human' or m.get('role') == 'user':
                user_input += " " + m.get('content', '')
        elif hasattr(m, 'type') and m.type == 'human':
             user_input += " " + m.content
        elif hasattr(m, 'role') and m.role == 'user': # Fallback
             user_input += " " + m.content
    
    try:
        extracted_data = chain.invoke({
            "input": user_input,
            "format_instructions": parser.get_format_instructions()
        })
        print(f"DEBUG: Extracted Data: {extracted_data}")
        
        # Merge with existing prefs, but only if new value is not None
        updated_prefs = current_prefs.copy()
        for key, value in extracted_data.items():
            if value is not None:
                updated_prefs[key] = value
        
        # Identify missing info
        missing = []
        required_fields = ["origin", "destination", "start_date", "end_date"]
        for field in required_fields:
            if not updated_prefs.get(field):
                missing.append(field)
                
        return {
            "user_preferences": updated_prefs,
            "missing_info": missing,
            "status": "extracting"
        }
    except Exception as e:
        print(f"Extraction Error: {e}")
        return {
            "status": "error",
            "user_preferences": current_prefs, # Keep existing or empty
            "missing_info": ["System Error: Extraction Failed"]
        }
