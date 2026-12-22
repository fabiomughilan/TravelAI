"""Provider-agnostic LLM layer: one tiny interface, JSON extraction that tolerates chatter, schema validation with
feedback retries, and backoff for transient provider errors."""
import json
import time
from typing import Callable, Protocol, TypeVar
from pydantic import BaseModel, ValidationError
from .config import get_settings

M = TypeVar("M", bound=BaseModel)


class LLM(Protocol):
    def complete(self, system: str, user: str, max_tokens: int = 2000) -> str: ...


class LLMError(RuntimeError):
    """Raised when the model cannot produce a valid answer (after retries). Message is safe to show users."""


def _retry(fn: Callable[[], str], transient: tuple[type[BaseException], ...], attempts: int = 3) -> str:
    for i in range(attempts):
        try:
            return fn()
        except transient:
            if i == attempts - 1:
                raise
            time.sleep(1.0 * 2 ** i)
    raise AssertionError("unreachable")


class AnthropicLLM:
    def __init__(self, api_key: str, model: str, base_url: str | None = None):
        import anthropic
        self._a = anthropic
        self.client = anthropic.Anthropic(api_key=api_key, base_url=base_url, timeout=90) if base_url else anthropic.Anthropic(api_key=api_key, timeout=90)
        self.model = model

    def complete(self, system: str, user: str, max_tokens: int = 2000) -> str:
        a = self._a
        def call():
            r = self.client.messages.create(model=self.model, max_tokens=max_tokens, system=system,
                                            messages=[{"role": "user", "content": user}])
            if r.stop_reason == "refusal":
                raise LLMError("The model declined this request.")
            return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
        return _retry(call, (a.APIConnectionError, a.APITimeoutError, a.RateLimitError, a.InternalServerError))


class GroqLLM:
    def __init__(self, api_key: str, model: str):
        import groq
        self._g = groq
        self.client = groq.Groq(api_key=api_key, timeout=60)
        self.model = model

    def complete(self, system: str, user: str, max_tokens: int = 2000) -> str:
        g = self._g
        def call():
            r = self.client.chat.completions.create(model=self.model, temperature=0, max_tokens=max_tokens,
                                                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
            return r.choices[0].message.content or ""
        return _retry(call, (g.APIConnectionError, g.APITimeoutError, g.RateLimitError, g.InternalServerError))


class FakeLLM:
    """Test double: returns queued answers (dicts are JSON-encoded); the last one repeats. Records calls."""
    def __init__(self, answers):
        self.answers = [a if isinstance(a, str) else json.dumps(a) for a in (answers if isinstance(answers, list) else [answers])]
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str, max_tokens: int = 2000) -> str:
        self.calls.append((system, user))
        return self.answers[min(len(self.calls) - 1, len(self.answers) - 1)]


def get_llm() -> LLM | None:
    s = get_settings()
    if s.provider == "anthropic":
        return AnthropicLLM(s.api_key, s.model, s.base_url)
    if s.provider == "groq":
        return GroqLLM(s.api_key, s.model)
    return None


def extract_json(text: str) -> dict:
    """First complete JSON object in the text (models often wrap JSON in prose or code fences)."""
    dec = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = dec.raw_decode(text[i:])
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                return obj
    raise ValueError("No JSON object found in the model's answer.")


def complete_json(llm: LLM, system: str, user: str, model: type[M], *, attempts: int = 3, max_tokens: int = 3000,
                  check: Callable[[M], None] | None = None) -> M:
    """Ask for JSON, validate against a pydantic model (+ optional semantic check), feed errors back and retry."""
    prompt, last = user, "unknown error"
    for _ in range(attempts):
        text = llm.complete(system, prompt, max_tokens)
        try:
            obj = model.model_validate(extract_json(text))
            if check:
                check(obj)
            return obj
        except (ValueError, ValidationError) as e:  # ValidationError subclasses ValueError
            last = str(e)[:400]
            prompt = f"{user}\n\nYour previous answer was invalid: {last}\nReturn ONLY a corrected JSON object."
    raise LLMError(f"The AI model did not return a usable answer ({last[:120]}).")
