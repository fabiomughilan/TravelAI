from datetime import datetime
from app.services.providers import MockProvider

P = MockProvider()


def test_results_are_deterministic():
    a = P.search_transport("Mumbai", "Goa", "2030-01-10", "2030-01-13")
    assert a == P.search_transport("Mumbai", "Goa", "2030-01-10", "2030-01-13")
    assert a != P.search_transport("Delhi", "Goa", "2030-01-10", "2030-01-13")


def test_times_are_consistent():
    for t in P.search_transport("Mumbai", "Goa", "2030-01-10", "2030-01-13"):
        f = "%Y-%m-%d %H:%M"
        assert datetime.strptime(t["arrival"], f) > datetime.strptime(t["departure"], f)
        assert datetime.strptime(t["return_departure"], f) > datetime.strptime(t["arrival"], f)
        assert datetime.strptime(t["return_arrival"], f) > datetime.strptime(t["return_departure"], f)
        assert t["price_value"] > 0 and t["price"].startswith("₹")


def test_one_way_has_no_return_fields():
    assert all("return_departure" not in t for t in P.search_transport("A", "B", "2030-01-10", None))


def test_hotels_span_price_bands():
    h = P.search_hotels("Goa")
    prices = sorted(x["price_value"] for x in h)
    assert {x["band"] for x in h} == {"budget", "mid", "luxury"} and prices[-1] > 2 * prices[0]


def test_activities_are_distinct_and_follow_interests():
    acts = P.search_activities("Goa", ["beaches", "food"])
    names = [a["name"] for a in acts]
    assert len(names) == len(set(names)) == 6 and {a["category"] for a in acts} == {"beach", "food"}
    assert {a["category"] for a in P.search_activities("Goa", [])} == {"nature", "food"}
