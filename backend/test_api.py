import requests
import json

def test_chat():
    url = "http://127.0.0.1:8000/chat"
    payload = {
        "message": "I want to go to Goa from Mumbai next week for 3 days. Budget is low. I like beaches."
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        data = response.json()
        
        print("Response Status:", response.status_code)
        print("AI Response:", data.get("response"))
        print("State Status:", data.get("state", {}).get("status"))
        
        # Check if we got missing info (expected if no API key) or a plan
        missing = data.get("state", {}).get("missing_info")
        if missing:
            print("Missing Info:", missing)
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_chat()
