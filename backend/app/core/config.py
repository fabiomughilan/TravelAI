"""Settings read from the environment on every call (so tests can monkeypatch)."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    provider: str            # "anthropic" | "groq" | "none"
    model: str
    base_url: str | None
    api_key: str | None
    cors_origins: list[str]
    max_message_chars: int
    rate_per_minute: int
    max_trip_days: int = 14


def get_settings() -> Settings:
    env = os.environ.get
    a_key = env("LLM_API_KEY") or env("ANTHROPIC_API_KEY")
    g_key = env("GROQ_API_KEY")
    # Any Anthropic-compatible endpoint works (set LLM_BASE_URL), otherwise the default Anthropic API.
    if a_key:
        provider, key, model = "anthropic", a_key, env("LLM_MODEL", "claude-sonnet-5-5")
    elif g_key:
        provider, key, model = "groq", g_key, env("LLM_MODEL", "llama-3.3-70b-versatile")
    else:
        provider, key, model = "none", None, ""
    origins = [o.strip() for o in env("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if o.strip()]
    return Settings(provider, model, env("LLM_BASE_URL"), key, origins,
                    int(env("MAX_MESSAGE_CHARS", "2000")), int(env("RATE_PER_MINUTE", "20")))
