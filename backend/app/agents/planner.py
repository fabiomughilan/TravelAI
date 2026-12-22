"""Builds the day-by-day plan AFTER the searches, so each day can reference real, bookable activities.
Output is schema-validated (right number of days) with retries; if the model keeps failing, a deterministic
fallback plan is used and a warning is shown, so the user still gets a trip."""
from typing import List
from pydantic import BaseModel
from ..core.llm import LLMError, complete_json, get_llm
from ..core.state import TripState
from ..core.trip import trip_days

SYSTEM = """You are a senior travel agent at a premium boutique agency. Create a detailed day-by-day itinerary. Return ONLY JSON:
{"itinerary":[{"day":1,"theme":"...","morning":["..."],"afternoon":["..."],"evening":["..."],"activities":["exact names from the bookable list"]}]}
Rules: exactly the requested number of days; an evocative theme per day; each time slot has 1-2 items with realistic times (e.g. "09:00-11:30: ...") and a one-sentence reason to go;
mention travel time and mode between places; mix sightseeing, relaxation and dining (name specific well-known places when you are sure they exist, otherwise stay general);
put 1-2 names from the bookable list in each day's "activities" (use each at most once, copy the names exactly); day 1 should allow for arrival and the last day for departure."""


class PlannedDay(BaseModel):
    day: int = 0
    theme: str
    morning: List[str] = []
    afternoon: List[str] = []
    evening: List[str] = []
    activities: List[str] = []


class Plan(BaseModel):
    itinerary: List[PlannedDay]


def fallback_plan(dest: str, days: int, activities: list[dict]) -> list[dict]:
    names = [a["name"] for a in activities]
    out = []
    for d in range(1, days + 1):
        picks = names[(d - 1) * 2:(d - 1) * 2 + 2]
        out.append({"day": d, "theme": f"Day {d} in {dest}",
                    "morning": [f"Breakfast, then {picks[0]}" if picks else f"Explore {dest}"],
                    "afternoon": [f"Lunch and {picks[1]}" if len(picks) > 1 else "Free time and local lunch"],
                    "evening": ["Dinner at a well-reviewed local restaurant"], "activities": picks})
    return out


def attach_activities(plan: list[dict], options: list[dict]) -> list[dict]:
    """Map the model's activity names to real options (case-insensitive); fill empty days from unused ones."""
    by_name = {a["name"].lower(): a for a in options}
    used: set[str] = set()
    for d in plan:
        chosen = []
        for n in d.get("activities", []):
            a = by_name.get(str(n).lower())
            if a and a["name"] not in used:
                chosen.append(a); used.add(a["name"])
        d["activities"] = chosen
    spare = [a for a in options if a["name"] not in used]
    for d in plan:
        if not d["activities"] and spare:
            d["activities"] = [spare.pop(0)]
    return plan


def planner_node(state: TripState) -> dict:
    p = state.get("user_preferences") or {}
    days = trip_days(p)
    options = state.get("activity_options") or []
    if not days:
        return {"status": "error", "warnings": ["Trip dates are missing."]}
    dest = p.get("destination", "your destination")
    warnings = list(state.get("warnings") or [])
    llm = get_llm()
    plan: list[dict] | None = None
    if llm:
        listing = "\n".join(f"- {a['name']} ({a['duration']}, {a['price']})" for a in options) or "(none)"
        user = (f"Destination: {dest}\nDays: exactly {days}\nDates: {p['start_date']} to {p['end_date']}\nTravelers: {p.get('pax', 1)}\n"
                f"Budget: {p.get('budget') or 'any'}\nInterests: {', '.join(p.get('interests') or []) or 'general sightseeing'}\n\nBookable activities:\n{listing}")
        def check(obj: Plan):
            if len(obj.itinerary) != days:
                raise ValueError(f"itinerary must have exactly {days} days, got {len(obj.itinerary)}")
        try:
            plan = [d.model_dump() for d in complete_json(llm, SYSTEM, user, Plan, attempts=3, max_tokens=4000, check=check).itinerary]
        except LLMError:
            warnings.append("The AI planner was unavailable, so a simple template itinerary is shown.")
    else:
        warnings.append("No AI model is configured, so a simple template itinerary is shown.")
    plan = plan or fallback_plan(dest, days, options)
    for i, d in enumerate(plan, 1):
        d["day"] = i
    return {"itinerary_skeleton": attach_activities(plan, options), "warnings": warnings}
