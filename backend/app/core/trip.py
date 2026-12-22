"""Small, pure helpers for dates, party size and money, so no arithmetic is left to the model."""
import math
import re
from datetime import date, timedelta


def parse_iso(value) -> date | None:
    try:
        return date.fromisoformat(str(value)[:10]) if value else None
    except ValueError:
        return None


def trip_days(prefs: dict) -> int | None:
    s, e = parse_iso(prefs.get("start_date")), parse_iso(prefs.get("end_date"))
    return (e - s).days + 1 if s and e and e >= s else None


def nights(days: int) -> int:
    return max(days - 1, 1)


def end_from_duration(start: date, days: int) -> date:
    return start + timedelta(days=days - 1)


def parse_pax(value) -> int:
    m = re.search(r"\d+", str(value or ""))
    return max(1, min(int(m.group()), 20)) if m else 1


def rooms_for(pax: int) -> int:
    return math.ceil(pax / 2)


def parse_money(value) -> int:
    """'₹4,500' -> 4500; anything without digits -> 0."""
    digits = re.sub(r"[^\d]", "", str(value or ""))
    return int(digits) if digits else 0


def budget_amount(budget) -> int | None:
    """A numeric budget like '₹30000' / '30k' / '1.2 lakh' -> rupees; level words ('low') -> None."""
    s = str(budget or "").lower().replace(",", "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*(k|lakh|lac|l)?\b", s)
    if not m or s.strip() in {"low", "medium", "high"}:
        return None
    n = float(m.group(1))
    n *= {"k": 1_000, "lakh": 100_000, "lac": 100_000, "l": 100_000}.get(m.group(2) or "", 1)
    return int(n) if n >= 500 else None


def budget_level(budget) -> str | None:
    s = str(budget or "").lower()
    return next((lvl for lvl in ("low", "medium", "high") if lvl in s), None)


def inr(n: int) -> str:
    return f"₹{n:,}"
