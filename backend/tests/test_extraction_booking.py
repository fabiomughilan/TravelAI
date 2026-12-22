from datetime import date
from app.agents.booking import booking_node
from app.agents.extraction import Extracted, merge
from app.core.trip import trip_days
from tests.conftest import future

TODAY = date.today()


def test_merge_keeps_old_values_and_overrides_with_new():
    old = {"origin": "Mumbai", "destination": "Goa", "interests": ["beach"]}
    prefs, w = merge(old, Extracted(destination="Kochi", start_date=future(10), end_date=future(12)), TODAY)
    assert prefs["origin"] == "Mumbai" and prefs["destination"] == "Kochi" and trip_days(prefs) == 3 and not w


def test_duration_becomes_an_end_date_in_code():
    prefs, _ = merge({}, Extracted(start_date=future(10), duration_days=4), TODAY)
    assert trip_days(prefs) == 4


def test_past_dates_are_rejected_with_a_warning():
    prefs, w = merge({}, Extracted(start_date="2020-01-01", end_date="2020-01-03"), TODAY)
    assert prefs["start_date"] is None and "past" in w[0]


def test_return_before_start_and_overlong_trips_are_rejected():
    prefs, w = merge({}, Extracted(start_date=future(10), end_date=future(5)), TODAY)
    assert prefs["end_date"] is None and "before" in w[0]
    prefs, w = merge({}, Extracted(start_date=future(10), duration_days=40), TODAY)
    assert prefs["end_date"] is None and "up to 14" in w[0]


def test_budget_levels_and_party_size_are_normalised():
    prefs, _ = merge({}, Extracted(budget="a LOW budget", pax="2 adults", interests=[" Beach "]), TODAY)
    assert prefs["budget"] == "low" and prefs["pax"] == 2 and prefs["interests"] == ["beach"]


# ---- booking ----
def state(budget="medium", pax=2, days=3):
    hotels = [{"name": f"H{p}", "price_value": p, "price_per_night": f"₹{p}", "rating": 4.0} for p in (1000, 3000, 9000)]
    transport = [{"type": "flight", "provider": f"F{p}", "price_value": p, "price": f"₹{p}"} for p in (3000, 5000, 8000)]
    acts = [{"name": f"A{i}", "price_value": 1000, "price": "₹1000", "image": "x"} for i in range(4)]
    plan = [{"day": d + 1, "theme": "t", "morning": [], "afternoon": [], "evening": [], "activities": acts[d:d + 1]} for d in range(days)]
    return {"user_preferences": {"destination": "Goa", "budget": budget, "pax": pax, "start_date": future(10), "end_date": future(10 + days - 1)},
            "transport_options": transport, "hotel_options": hotels, "itinerary_skeleton": plan}


def test_cost_math_is_done_in_code():
    out = booking_node(state(pax=3, days=3))
    c = out["packages"]["standard"]["cost"]          # 3 pax, 3 days -> 2 nights, 2 rooms
    assert c["transport"] == 5000 * 3 and c["hotel"] == 3000 * 2 * 2 and c["activities"] == 3 * 1000 * 3
    assert c["total"] == c["transport"] + c["hotel"] + c["activities"] and c["rooms"] == 2 and c["nights"] == 2


def test_tiers_are_ordered_by_total_cost():
    t = [booking_node(state())["packages"][k]["cost"]["total"] for k in ("budget", "standard", "premium")]
    assert t == sorted(t) and len(set(t)) == 3


def test_recommendation_follows_budget_level_or_amount():
    assert booking_node(state("low"))["recommended_package"] == "budget"
    assert booking_node(state("high"))["recommended_package"] == "premium"
    assert booking_node(state("medium"))["recommended_package"] == "standard"
    std = booking_node(state())["packages"]["standard"]["cost"]["total"]
    out = booking_node(state(budget=f"₹{std + 1}"))
    assert out["recommended_package"] == "standard" and out["packages"]["premium"]["within_budget"] is False


def test_over_budget_is_flagged():
    out = booking_node(state(budget="₹5000"))
    assert out["recommended_package"] == "budget" and any("above your budget" in w for w in out["warnings"])


def test_final_itinerary_matches_recommended_and_message_is_set():
    out = booking_node(state("low"))
    assert out["final_itinerary"] is out["packages"]["budget"] and out["status"] == "completed"
    assert "Budget package" in out["messages"][0][1]
