from datetime import date
from app.core.trip import budget_amount, budget_level, end_from_duration, nights, parse_money, parse_pax, rooms_for, trip_days


def test_trip_days_and_nights():
    assert trip_days({"start_date": "2030-01-10", "end_date": "2030-01-12"}) == 3
    assert trip_days({"start_date": "2030-01-10", "end_date": "2030-01-09"}) is None
    assert trip_days({"start_date": "2030-01-10"}) is None
    assert nights(3) == 2 and nights(1) == 1


def test_end_from_duration_counts_the_start_day():
    assert end_from_duration(date(2030, 1, 10), 3) == date(2030, 1, 12)


def test_pax_and_rooms():
    assert parse_pax("2 adults") == 2 and parse_pax(None) == 1 and parse_pax(500) == 20
    assert rooms_for(1) == 1 and rooms_for(2) == 1 and rooms_for(3) == 2


def test_money_parsing():
    assert parse_money("₹4,500") == 4500 and parse_money(None) == 0
    assert budget_amount("₹30,000") == 30000 and budget_amount("30k") == 30000 and budget_amount("1.2 lakh") == 120000
    assert budget_amount("low") is None and budget_amount("medium") is None and budget_amount("2") is None
    assert budget_level("A LOW budget") == "low" and budget_level(None) is None
