"""Turns the conversation into trip preferences. Remembers earlier turns (merges with stored preferences), resolves
relative dates against today's date, and does all date arithmetic in code."""
from datetime import date
from typing import List, Optional, Union
from pydantic import BaseModel
from ..core.config import get_settings
from ..core.llm import LLMError, complete_json, get_llm
from ..core.state import TripState
from ..core.trip import budget_level, end_from_duration, parse_iso, parse_pax, trip_days

REQUIRED = ["origin", "destination", "start_date", "end_date"]
QUESTIONS = {
    "origin": "where you're travelling from",
    "destination": "where you want to go",
    "start_date": "your travel start date",
    "end_date": "your return date (or how many days you'd like to stay)",
}

SYSTEM = """You are a travel assistant. Read the conversation and the already-known preferences, and return ONLY a JSON object with:
origin, destination (city names), start_date and end_date (ISO YYYY-MM-DD), duration_days (integer), budget ("low", "medium", "high", or an amount such as "30000"),
interests (list of short words like beach, food, heritage, nature, adventure), pax (number of travelers).
Rules: today is {today}; resolve relative dates ("next Friday", "this weekend", "in 2 weeks") from today and always output the future date.
If the user gives a start date and a number of days, set duration_days and leave end_date null. Use null (or []) for anything not stated. Never invent values.
Keep earlier known values unless the user clearly changes them."""


class Extracted(BaseModel):
    origin: Optional[str] = None
    destination: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    duration_days: Optional[Union[int, float, str]] = None
    budget: Optional[Union[str, int, float]] = None
    interests: List[str] = []
    pax: Optional[Union[int, str]] = None


def transcript(messages) -> str:
    lines = []
    for m in messages[-12:]:
        role = getattr(m, "type", None) or (m.get("role") if isinstance(m, dict) else "")
        content = getattr(m, "content", None) if not isinstance(m, dict) else m.get("content")
        if content:
            lines.append(f"{'User' if role in ('human', 'user') else 'Assistant'}: {content}")
    return "\n".join(lines)


def merge(old: dict, ex: Extracted, today: date) -> tuple[dict, list[str]]:
    """Merge new values over old ones, then normalise and validate dates. Returns (prefs, warnings)."""
    prefs, warnings = dict(old), []
    for k, v in ex.model_dump().items():
        if v not in (None, "", []):
            prefs[k] = v
    for k in ("origin", "destination"):
        if prefs.get(k):
            prefs[k] = str(prefs[k]).strip().title()
    start, end = parse_iso(prefs.get("start_date")), parse_iso(prefs.get("end_date"))
    try:
        dur = int(float(prefs["duration_days"])) if prefs.get("duration_days") else None
    except (TypeError, ValueError):
        dur = None
    if start and start < today:
        warnings.append(f"The start date {start} is in the past, so I need a new date.")
        start = end = None
    if start and not end and dur and dur >= 1:
        end = end_from_duration(start, dur)
    if start and end and end < start:
        warnings.append("The return date is before the start date, so I need a new return date.")
        end = None
    prefs["start_date"], prefs["end_date"] = (start.isoformat() if start else None), (end.isoformat() if end else None)
    prefs["pax"] = parse_pax(prefs.get("pax"))
    lvl = budget_level(prefs.get("budget"))
    if lvl:
        prefs["budget"] = lvl
    elif prefs.get("budget") is not None:
        prefs["budget"] = str(prefs["budget"])
    prefs["interests"] = [str(i).strip().lower() for i in (prefs.get("interests") or []) if str(i).strip()]
    days = trip_days(prefs)
    cap = get_settings().max_trip_days
    if days and days > cap:
        warnings.append(f"I can plan up to {cap} days at a time, so please shorten the trip.")
        prefs["end_date"] = None
    return prefs, warnings


def extraction_node(state: TripState) -> dict:
    llm = get_llm()
    reset = {"packages": None, "final_itinerary": {}, "recommended_package": None, "warnings": []}
    if not llm:
        return {**reset, "status": "error", "missing_info": ["llm_not_configured"],
                "warnings": ["No AI model is configured on the server (set LLM_API_KEY or GROQ_API_KEY)."]}
    old = dict(state.get("user_preferences") or {})
    today = date.today()
    user = f"Already known: {old or 'nothing yet'}\n\nConversation:\n{transcript(state.get('messages', []))}"
    try:
        ex = complete_json(llm, SYSTEM.format(today=today.isoformat()), user, Extracted, attempts=2, max_tokens=800)
    except LLMError as e:
        return {**reset, "status": "error", "missing_info": ["extraction_failed"], "warnings": [str(e)]}
    prefs, warnings = merge(old, ex, today)
    missing = [f for f in REQUIRED if not prefs.get(f)]
    out = {**reset, "user_preferences": prefs, "missing_info": missing, "warnings": warnings}
    if missing:
        asks = [QUESTIONS[f] for f in missing if f != "end_date" or prefs.get("start_date")] or [QUESTIONS[missing[0]]]
        text = " ".join(warnings) + (" " if warnings else "") + "To plan your trip, please tell me " + ", ".join(asks[:-1]) + (" and " if len(asks) > 1 else "") + asks[-1] + "."
        out.update(status="needs_info", messages=[("assistant", text)])
    else:
        out["status"] = "planning"
    return out
