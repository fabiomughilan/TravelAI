import random
from typing import List, Dict

def search_flights(origin: str, destination: str, date: str, end_date: str = None) -> List[Dict]:
    """Mock flight search."""
    airlines = ["IndiGo", "Air India", "Vistara", "SpiceJet"]
    results = []
    for _ in range(3):
        airline = random.choice(airlines)
        price = random.randint(3000, 8000)
        dep_hour = random.randint(6, 20)
        arr_hour = (dep_hour + random.randint(2, 5)) % 24
        duration = f"{random.randint(1, 3)}h {random.randint(0, 59)}m"
        
        # Return trip logic
        return_details = {}
        if end_date:
            ret_dep_hour = random.randint(6, 20)
            ret_arr_hour = (ret_dep_hour + random.randint(2, 5)) % 24
            return_details = {
                "return_departure": f"{end_date} {ret_dep_hour:02d}:00",
                "return_arrival": f"{end_date} {ret_arr_hour:02d}:00",
                "return_duration": f"{random.randint(1, 3)}h {random.randint(0, 59)}m"
            }

        results.append({
            "type": "flight",
            "provider": f"{airline} {random.randint(100, 999)}",
            "departure": f"{date} {dep_hour:02d}:00",
            "arrival": f"{date} {arr_hour:02d}:00",
            "price": f"₹{price}",
            "duration": duration,
            "booking_link": f"https://www.skyscanner.co.in/transport/flights/{origin}/{destination}/{date}",
            **return_details
        })
    return results

def search_trains(origin: str, destination: str, date: str, end_date: str = None) -> List[Dict]:
    """Mock train search."""
    trains = ["Shatabdi Exp", "Rajdhani Exp", "Duronto Exp", "Intercity Exp"]
    results = []
    for _ in range(2):
        train = random.choice(trains)
        price = random.randint(800, 2500)
        dep_hour = random.randint(6, 22)
        arr_hour = (dep_hour + random.randint(4, 12)) % 24
        duration = f"{random.randint(4, 12)}h"
        
        # Return trip logic
        return_details = {}
        if end_date:
            ret_dep_hour = random.randint(6, 22)
            ret_arr_hour = (ret_dep_hour + random.randint(4, 12)) % 24
            return_details = {
                "return_departure": f"{end_date} {ret_dep_hour:02d}:30",
                "return_arrival": f"{end_date} {ret_arr_hour:02d}:30",
                "return_duration": f"{random.randint(4, 12)}h"
            }

        results.append({
            "type": "train",
            "provider": f"{train} ({random.randint(12000, 12999)})",
            "departure": f"{date} {dep_hour:02d}:30",
            "arrival": f"{date} {arr_hour:02d}:30",
            "price": f"₹{price}",
            "duration": duration,
            "booking_link": "https://www.irctc.co.in/",
            **return_details
        })
    return results

def search_hotels(location: str, budget: str) -> List[Dict]:
    """Mock hotel search."""
    prefixes = ["Grand", "Royal", "Cozy", "Lemon", "Ginger", "Taj", "Marriott"]
    suffixes = ["Hotel", "Resort", "Stay", "Inn", "Palace", "Retreat"]
    
    price_range = (800, 2000) if budget == "low" else (2000, 5000) if budget == "medium" else (5000, 15000)
    
    # Static Unsplash IDs for reliability
    hotel_images = [
        "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800&q=80",
        "https://images.unsplash.com/photo-1582719508461-905c673771fd?w=800&q=80",
        "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=800&q=80",
        "https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?w=800&q=80",
        "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=800&q=80"
    ]
    
    results = []
    for i in range(3):
        name = f"{random.choice(prefixes)} {location} {random.choice(suffixes)}"
        price = random.randint(*price_range)
        rating = round(random.uniform(3.8, 5.0), 1)
        results.append({
            "name": name,
            "location": f"Near {location} Center",
            "rating": rating,
            "price_per_night": f"₹{price}",
            "image": hotel_images[i % len(hotel_images)],
            "booking_link": f"https://www.booking.com/searchresults.html?ss={location}"
        })
    return results

def search_activities(location: str, interests: List[str]) -> List[Dict]:
    """Mock activity search."""
    activities_db = {
        "beach": ["Water Sports", "Sunset Cruise", "Beach Yoga", "Snorkeling", "Parasailing"],
        "heritage": ["Museum Tour", "Fort Visit", "Old City Walk", "Temple Visit", "Heritage Walk"],
        "food": ["Street Food Walk", "Cooking Class", "Fine Dining", "Market Tour", "Wine Tasting"],
        "nature": ["Trekking", "Waterfall Visit", "Bird Watching", "Safari", "Botanical Garden"],
        "adventure": ["Bungee Jumping", "River Rafting", "Zip Lining", "ATV Ride"]
    }
    
    # Static Unsplash IDs for activities
    activity_images = {
        "beach": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=800&q=80",
        "heritage": "https://images.unsplash.com/photo-1585128993285-b74cf30e2a39?w=800&q=80",
        "food": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=800&q=80",
        "nature": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80",
        "adventure": "https://images.unsplash.com/photo-1533692328991-0815989768e8?w=800&q=80"
    }
    
    results = []
    # Ensure we have at least some interests
    search_interests = interests if interests else ["nature", "food"]
    
    for interest in search_interests:
        # Find matching category
        key = "nature"
        for k in activities_db:
            if k in interest.lower():
                key = k
                break
        
        options = activities_db.get(key, activities_db["nature"])
        img_url = activity_images.get(key, activity_images["nature"])
        
        for _ in range(2):
            act = random.choice(options)
            price = random.randint(500, 3000)
            results.append({
                "name": f"{act} in {location}",
                "location": location,
                "duration": f"{random.randint(2, 4)} hours",
                "price": f"₹{price}",
                "image": img_url,
                "booking_link": f"https://www.tripadvisor.in/Search?q={act}+{location}"
            })
    return results
