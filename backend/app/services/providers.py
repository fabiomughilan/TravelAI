"""Travel data providers. `TravelProvider` is the seam where real APIs (flight/hotel/activity search) plug in.
`MockProvider` is deterministic: the same query always returns the same options (no global randomness), times are
computed with real datetimes (so arrivals are never before departures), and hotels span all price bands so that
Budget / Standard / Premium packages actually differ. Prices are per person (transport, activities) or per room-night (hotels)."""
import random
from datetime import datetime, timedelta
from typing import Protocol
from urllib.parse import quote_plus
from ..core.trip import inr


class TravelProvider(Protocol):
    def search_transport(self, origin: str, destination: str, start: str, end: str | None) -> list[dict]: ...
    def search_hotels(self, destination: str) -> list[dict]: ...
    def search_activities(self, destination: str, interests: list[str]) -> list[dict]: ...


HOTEL_IMAGES = [
    "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800&q=80",
    "https://images.unsplash.com/photo-1582719508461-905c673771fd?w=800&q=80",
    "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=800&q=80",
    "https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?w=800&q=80",
    "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=800&q=80",
]
ACTIVITY_DB = {
    "beach": ["Water Sports", "Sunset Cruise", "Beach Yoga", "Snorkeling", "Parasailing"],
    "heritage": ["Museum Tour", "Fort Visit", "Old City Walk", "Temple Visit", "Heritage Walk"],
    "food": ["Street Food Walk", "Cooking Class", "Fine Dining", "Market Tour", "Wine Tasting"],
    "nature": ["Trekking", "Waterfall Visit", "Bird Watching", "Safari", "Botanical Garden"],
    "adventure": ["Bungee Jumping", "River Rafting", "Zip Lining", "ATV Ride", "Paragliding"],
}
ACTIVITY_IMAGES = {
    "beach": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=800&q=80",
    "heritage": "https://images.unsplash.com/photo-1599661046289-e31897846e41?w=800&q=80",
    "food": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=800&q=80",
    "nature": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80",
    "adventure": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=800&q=80",
}
SYNONYMS = {"beaches": "beach", "sea": "beach", "history": "heritage", "culture": "heritage", "museum": "heritage",
            "foodie": "food", "cuisine": "food", "hiking": "nature", "wildlife": "nature", "trek": "nature", "sports": "adventure"}


def category_for(interest: str) -> str:
    s = interest.lower()
    for k, v in SYNONYMS.items():
        if k in s:
            return v
    return next((k for k in ACTIVITY_DB if k in s), "nature")


class MockProvider:
    def search_transport(self, origin, destination, start, end):
        rng = random.Random(f"transport|{origin.lower()}|{destination.lower()}|{start}|{end}")
        out = []
        specs = [("flight", ["IndiGo", "Air India", "Vistara", "SpiceJet"], (3000, 9000), (1, 3), 3),
                 ("train", ["Shatabdi Exp", "Rajdhani Exp", "Duronto Exp", "Intercity Exp"], (800, 2800), (4, 12), 2)]
        for kind, names, (lo, hi), (dmin, dmax), count in specs:
            for _ in range(count):
                dur = timedelta(hours=rng.randint(dmin, dmax), minutes=rng.choice([0, 15, 30, 45]))
                dep = datetime.fromisoformat(f"{start}T{rng.randint(6, 20):02d}:{rng.choice(['00', '30'])}")
                ret_dep = datetime.fromisoformat(f"{end}T{rng.randint(6, 20):02d}:{rng.choice(['00', '30'])}") if end else None
                price = rng.randint(lo, hi)
                num = rng.randint(100, 999) if kind == "flight" else rng.randint(12000, 12999)
                item = {
                    "type": kind, "provider": f"{rng.choice(names)} {num}" if kind == "flight" else f"{rng.choice(names)} ({num})",
                    "departure": dep.strftime("%Y-%m-%d %H:%M"), "arrival": (dep + dur).strftime("%Y-%m-%d %H:%M"),
                    "duration": _fmt(dur), "price": inr(price), "price_value": price, "price_note": "round trip, per person" if end else "one way, per person",
                    "booking_link": (f"https://www.skyscanner.co.in/transport/flights/{quote_plus(origin)}/{quote_plus(destination)}/{start}"
                                     if kind == "flight" else "https://www.irctc.co.in/"),
                }
                if ret_dep:
                    item.update(return_departure=ret_dep.strftime("%Y-%m-%d %H:%M"), return_arrival=(ret_dep + dur).strftime("%Y-%m-%d %H:%M"),
                                return_duration=_fmt(dur))
                out.append(item)
        return out

    def search_hotels(self, destination):
        rng = random.Random(f"hotel|{destination.lower()}")
        pre = ["Grand", "Royal", "Cozy", "Lemon", "Ginger", "Taj", "Marriott"]
        suf = ["Hotel", "Resort", "Stay", "Inn", "Palace", "Retreat"]
        out = []
        for band, (lo, hi), (rlo, rhi) in (("budget", (800, 2000), (3.6, 4.4)), ("mid", (2000, 5000), (4.0, 4.7)), ("luxury", (5000, 15000), (4.4, 5.0))):
            for i in range(2):
                price = rng.randint(lo, hi)
                out.append({"name": f"{rng.choice(pre)} {destination} {rng.choice(suf)}", "location": f"Near {destination} Center",
                            "rating": round(rng.uniform(rlo, rhi), 1), "price_per_night": inr(price), "price_value": price, "band": band,
                            "image": HOTEL_IMAGES[len(out) % len(HOTEL_IMAGES)],
                            "booking_link": f"https://www.booking.com/searchresults.html?ss={quote_plus(destination)}"})
        return out

    def search_activities(self, destination, interests):
        rng = random.Random(f"activity|{destination.lower()}|{','.join(sorted(i.lower() for i in interests))}")
        cats = list(dict.fromkeys(category_for(i) for i in interests)) or ["nature", "food"]
        out = []
        for cat in cats:
            for act in rng.sample(ACTIVITY_DB[cat], 3):  # distinct, no duplicates
                price = rng.randint(500, 3000)
                hours = rng.randint(2, 4)
                out.append({"name": f"{act} in {destination}", "category": cat, "location": destination, "duration": f"{hours} hours",
                            "price": inr(price), "price_value": price, "image": ACTIVITY_IMAGES[cat],
                            "booking_link": f"https://www.tripadvisor.in/Search?q={quote_plus(act + ' ' + destination)}"})
        return out


def _fmt(d: timedelta) -> str:
    m = int(d.total_seconds() // 60)
    return f"{m // 60}h {m % 60}m" if m % 60 else f"{m // 60}h"


_provider: TravelProvider = MockProvider()


def get_provider() -> TravelProvider:
    return _provider


def set_provider(p: TravelProvider) -> None:
    global _provider
    _provider = p
