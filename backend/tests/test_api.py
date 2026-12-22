import pytest
from tests.conftest import RouterLLM, future

FULL = {"origin": "mumbai", "destination": "goa", "start_date": future(10), "end_date": future(12), "budget": "medium", "interests": ["beach", "food"], "pax": 2}


def chat(client, msg, tid="t1"):
    return client.post("/chat", json={"message": msg, "thread_id": tid})


def test_conversation_memory_across_turns(client, use_llm):
    llm = use_llm(RouterLLM([{"origin": "Mumbai", "destination": "Goa", "interests": ["beach"]},
                             {"start_date": future(10), "end_date": future(12)}]))
    r1 = chat(client, "Goa from Mumbai please, I love beaches")
    assert r1.status_code == 200 and r1.json()["state"]["status"] == "needs_info"
    assert "start date" in r1.json()["response"] and not r1.json()["state"]["packages"]
    r2 = chat(client, f"from {future(10)} to {future(12)}")
    s = r2.json()["state"]
    assert s["status"] == "completed" and s["user_preferences"]["origin"] == "Mumbai"      # remembered from turn 1
    assert "Mumbai" in llm.calls[1][1] and "beaches" in llm.calls[1][1]                    # extraction saw the earlier turn
    assert set(s["packages"]) == {"budget", "standard", "premium"} and len(s["final_itinerary"]["daily_plan"]) == 3


def test_full_trip_response_shape_matches_what_the_frontend_reads(client, use_llm):
    use_llm(RouterLLM([FULL]))
    body = chat(client, "plan it").json()
    pkg = body["state"]["packages"]["standard"]
    assert {"title", "transport", "hotel", "daily_plan", "cost"} <= set(pkg)
    assert {"type", "provider", "price", "duration"} <= set(pkg["transport"])
    assert {"name", "rating", "price_per_night", "image"} <= set(pkg["hotel"])
    day = pkg["daily_plan"][0]
    assert {"day", "theme", "activities", "morning", "afternoon", "evening", "image"} <= set(day)
    assert body["state"]["final_itinerary"] and body["state"]["recommended_package"] == "standard"
    assert "recommend the Standard package" in body["response"]


def test_threads_are_isolated_and_resettable(client, use_llm):
    use_llm(RouterLLM([{"origin": "Mumbai", "destination": "Goa"}, {"destination": "Kochi"}]))
    chat(client, "Mumbai to Goa", "a")
    r = chat(client, "Kochi", "b").json()["state"]["user_preferences"]
    assert r.get("origin") is None and r["destination"] == "Kochi"
    assert client.delete("/chat/a").json() == {"status": "reset"}


def test_planner_failure_falls_back_to_a_template_with_a_warning(client, use_llm):
    use_llm(RouterLLM([FULL], plan=lambda days, user: "sorry, I cannot do that"))
    s = chat(client, "plan it").json()["state"]
    assert s["status"] == "completed" and len(s["final_itinerary"]["daily_plan"]) == 3
    assert any("template itinerary" in w for w in s["warnings"])


def test_wrong_day_count_from_the_model_is_retried(client, use_llm):
    good = {"itinerary": [{"day": d, "theme": "t", "morning": [], "afternoon": [], "evening": [], "activities": []} for d in (1, 2, 3)]}
    bad = {"itinerary": good["itinerary"][:1]}
    llm = use_llm(RouterLLM([FULL], plan=lambda days, user: __import__("json").dumps(bad if sum("Days: exactly" in u for _, u in llm.calls) == 1 else good)))
    s = chat(client, "plan it").json()["state"]
    assert s["status"] == "completed" and not s["warnings"]


def test_every_day_gets_a_real_activity_even_if_the_model_omits_them(client, use_llm):
    plan = {"itinerary": [{"day": d, "theme": "t", "morning": [], "afternoon": [], "evening": [], "activities": ["Made Up Place"]} for d in (1, 2, 3)]}
    use_llm(RouterLLM([FULL], plan=lambda days, user: __import__("json").dumps(plan)))
    days = chat(client, "go").json()["state"]["final_itinerary"]["daily_plan"]
    assert all(d["activities"] and d["activities"][0]["price_value"] > 0 for d in days)


def test_no_model_configured_returns_503(client, monkeypatch):
    for k in ("LLM_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    r = chat(client, "hi")
    assert r.status_code == 503 and "No AI model" in r.json()["detail"]


def test_model_outage_returns_502_without_internals(client, use_llm):
    use_llm(RouterLLM(["total garbage"]))
    r = chat(client, "hi")
    assert r.status_code == 502 and "Traceback" not in r.text


@pytest.mark.parametrize("payload,code", [({"message": "   "}, 422), ({"message": "x" * 2001}, 413), ({"message": "hi", "thread_id": "../etc"}, 422)])
def test_input_validation(client, use_llm, payload, code):
    use_llm(RouterLLM([FULL]))
    assert client.post("/chat", json=payload).status_code == code


def test_rate_limit(client, use_llm, monkeypatch):
    monkeypatch.setenv("RATE_PER_MINUTE", "2")
    use_llm(RouterLLM([FULL]))
    codes = [chat(client, "hi", f"r{i}").status_code for i in range(3)]
    assert codes == [200, 200, 429]


def test_health_reports_provider(client, monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "k"); monkeypatch.setenv("LLM_MODEL", "m")
    assert client.get("/health").json() == {"status": "ok", "llm": "anthropic", "model": "m"}
