"""Assembles Budget / Standard / Premium packages with real totals computed in code (never by the model)."""
from ..core.state import TripState
from ..core.trip import budget_amount, budget_level, inr, nights, parse_money, parse_pax, rooms_for, trip_days

TIERS = ["budget", "standard", "premium"]


def _pick(items: list[dict], key: str, tier: int) -> dict | None:
    if not items:
        return None
    s = sorted(items, key=lambda x: x.get(key) or 0)
    return s[0] if tier == 0 else s[len(s) // 2] if tier == 1 else s[-1]


def price_of(item: dict, key: str = "price_value", text_key: str = "price") -> int:
    return int(item.get(key) or parse_money(item.get(text_key)) or 0)


def booking_node(state: TripState) -> dict:
    p = state.get("user_preferences") or {}
    days = trip_days(p) or 1
    pax, n_nights = parse_pax(p.get("pax")), nights(days)
    rooms = rooms_for(pax)
    transport, hotels = state.get("transport_options") or [], state.get("hotel_options") or []
    plan = state.get("itinerary_skeleton") or []
    for t in transport:
        t.setdefault("price_value", price_of(t))
    for h in hotels:
        h.setdefault("price_value", price_of(h, text_key="price_per_night"))
    dest = p.get("destination", "your destination")
    limit = budget_amount(p.get("budget"))
    packages = {}
    for i, tier in enumerate(TIERS):
        t, h = _pick(transport, "price_value", i), _pick(hotels, "price_value", i)
        daily = []
        act_total = 0
        for d in plan:
            acts = d.get("activities", [])
            act_total += sum(price_of(a) for a in acts)
            daily.append({**{k: d.get(k) for k in ("day", "theme", "morning", "afternoon", "evening")}, "activities": acts,
                          "image": acts[0].get("image") if acts else None})
        cost = {"transport": (t["price_value"] if t else 0) * pax,
                "hotel": (h["price_value"] if h else 0) * n_nights * rooms,
                "activities": act_total * pax}
        cost["total"] = sum(cost.values())
        packages[tier] = {"title": f"{tier.title()} Trip to {dest}", "transport": t, "hotel": h, "daily_plan": daily,
                          "cost": {**cost, "formatted_total": inr(cost["total"]), "pax": pax, "nights": n_nights, "rooms": rooms},
                          "within_budget": (cost["total"] <= limit) if limit else None}
    lvl = budget_level(p.get("budget"))
    if limit:
        fits = [t for t in TIERS if packages[t]["within_budget"]]
        rec = fits[-1] if fits else "budget"
    else:
        rec = {"low": "budget", "high": "premium"}.get(lvl, "standard")
    warnings = list(state.get("warnings") or [])
    if limit and not packages[rec]["within_budget"]:
        warnings.append(f"Even the Budget package ({packages['budget']['cost']['formatted_total']}) is above your budget of {inr(limit)}.")
    c = packages[rec]["cost"]
    msg = (f"I've planned your {days}-day trip to {dest} for {pax} traveller{'s' if pax > 1 else ''}. "
           f"I recommend the {rec.title()} package at about {c['formatted_total']} in total "
           f"(travel {inr(c['transport'])}, stay {inr(c['hotel'])}, activities {inr(c['activities'])}). "
           f"Compare the three packages on the right. Prices are sample estimates, not live fares.")
    return {"packages": packages, "final_itinerary": packages[rec], "recommended_package": rec, "warnings": warnings,
            "status": "completed", "messages": [("assistant", msg)]}
