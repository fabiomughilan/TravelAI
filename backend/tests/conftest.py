import json
from datetime import date, timedelta
import pytest
from fastapi.testclient import TestClient
from app.core.llm import extract_json


def future(days: int) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


class RouterLLM:
    """Answers extraction prompts from a queue and planner prompts from a plan factory. Records every call."""
    def __init__(self, extractions, plan=None):
        self.extractions = [json.dumps(e) if not isinstance(e, str) else e for e in extractions]
        self.plan = plan
        self.calls = []

    def complete(self, system, user, max_tokens=2000):
        self.calls.append((system, user))
        if "travel assistant" in system:                       # extraction
            n = sum(1 for s, _ in self.calls if "travel assistant" in s)
            return self.extractions[min(n - 1, len(self.extractions) - 1)]
        days = int(user.split("Days: exactly ")[1].split("\n")[0])   # planner
        if callable(self.plan):
            return self.plan(days, user)
        names = [l[2:].split(" (")[0] for l in user.split("Bookable activities:\n")[1].splitlines() if l.startswith("- ")]
        return json.dumps({"itinerary": [
            {"day": d, "theme": f"Theme {d}", "morning": [f"09:00-11:00: A{d}"], "afternoon": ["14:00: B"], "evening": ["20:00: C"],
             "activities": names[(d - 1) * 2:(d - 1) * 2 + 2]} for d in range(1, days + 1)]})


@pytest.fixture
def use_llm(monkeypatch):
    def install(llm):
        monkeypatch.setattr("app.agents.extraction.get_llm", lambda: llm)
        monkeypatch.setattr("app.agents.planner.get_llm", lambda: llm)
        return llm
    return install


@pytest.fixture
def client():
    from app.main import app, _hits
    _hits.clear()
    return TestClient(app)
