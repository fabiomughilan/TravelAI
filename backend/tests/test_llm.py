import pytest
from pydantic import BaseModel
from app.core.llm import FakeLLM, LLMError, complete_json, extract_json


class Thing(BaseModel):
    n: int


def test_extract_json_handles_prose_fences_and_nesting():
    assert extract_json('Sure! ```json\n{"a": {"b": 1}}\n``` hope that helps')["a"]["b"] == 1
    assert extract_json('not json {oops} then {"ok": true}') == {"ok": True}
    with pytest.raises(ValueError):
        extract_json("no json here")


def test_complete_json_retries_with_the_error_fed_back():
    llm = FakeLLM(['{"n": "abc"}', '{"n": 3}'])
    assert complete_json(llm, "sys", "user", Thing).n == 3
    assert "previous answer was invalid" in llm.calls[1][1]


def test_semantic_check_failure_retries_then_raises():
    llm = FakeLLM(['{"n": 1}'])
    def check(o): raise ValueError("must be even")
    with pytest.raises(LLMError):
        complete_json(llm, "s", "u", Thing, attempts=2, check=check)
    assert len(llm.calls) == 2
