# TravelAI: multi-agent trip planner

Chat with an AI travel agent. It asks for what it is missing, then builds three trip packages (Budget, Standard, Premium) with transport, a hotel and a day-by-day plan, and draws them on an interactive canvas.

- **Backend:** FastAPI + **LangGraph** multi-agent workflow (`backend/`)
- **Frontend:** Next.js 16, React 19, React Flow canvas, Zustand, Tailwind (`frontend/`)
- **Models:** any Anthropic-compatible endpoint (including Claude) or Groq, chosen by environment variables

> Prices, flights, hotels and activities are **deterministic sample data**, not live fares. The `TravelProvider` interface in `backend/app/services/providers.py` is where real search APIs plug in.

## How it works

```mermaid
flowchart LR
  U[User message] --> E[extraction<br/>LLM + code-side date math]
  E -->|missing info| Q[ask a question]
  E -->|complete| T[transport]
  E --> H[hotel]
  E --> A[activity]
  T --> P[planner<br/>LLM, schema-validated]
  H --> P
  A --> P
  P --> B[booking<br/>packages + costs in code]
  M[(per-thread memory)] -.-> E
```

1. **extraction**: reads the whole conversation plus what is already known and returns origin, destination, dates, duration, budget, interests and party size. Relative dates ("next Friday") are resolved against today's date, and all date arithmetic (end date from duration, trip length, past dates, return before start, a 14-day cap) is done in code. If something is missing, the agent asks for exactly that.
2. **transport, hotel, activity** run **in parallel** through the provider interface.
3. **planner** builds the day-by-day plan *after* the searches, so each day references real, bookable activities. The model's JSON is validated (right number of days, correct fields) with the error fed back for retries. If the model keeps failing, a template itinerary is used and a warning is shown.
4. **booking** builds Budget / Standard / Premium packages and computes totals **in code**: transport x travellers, hotel x nights x rooms, activities x travellers. A numeric budget ("30k", "₹1.2 lakh") picks the most comfortable package that fits and flags any that do not.

Conversations are remembered per `thread_id` (LangGraph checkpointer), so follow-ups like "from Mumbai, leaving next Friday" work.

## Run it

```powershell
# backend
cd backend
python -m venv .venv ; .\.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env        # add LLM_API_KEY (or GROQ_API_KEY)
uvicorn app.main:app --reload # http://127.0.0.1:8000

# frontend (second terminal)
cd frontend
npm ci
npm run dev                   # http://localhost:3000
```

Tests need no API key (a fake model is used): `cd backend ; pytest -q` (35 tests). Frontend checks: `npx tsc --noEmit ; npx eslint src ; npm run build`.

## API

| Endpoint | Purpose |
|---|---|
| `POST /chat` `{message, thread_id}` | one conversation turn; returns `response` and `state` (`packages`, `final_itinerary`, `recommended_package`, `warnings`, `user_preferences`, `status`) |
| `DELETE /chat/{thread_id}` | forget a conversation (new trip) |
| `GET /health` | status and which model provider is configured |

Errors: 422 bad input, 413 message too long, 429 rate limit, 502 model failure, 503 no model configured. Messages never include stack traces.

## What changed in this upgrade

| Before | Now |
|---|---|
| Every request was stateless, so answering "I need your origin" lost the earlier message | Per-thread memory; the frontend sends a `thread_id` |
| Trip length hard-coded to 4 days; dates never parsed | Real dates resolved and validated in code |
| Planner ran before searches and ignored the activity options | Parallel searches first, planner builds around real options |
| Regex-extracted JSON, no validation | Balanced-JSON extraction, pydantic validation, retry with feedback, template fallback |
| `random` on every call: options changed per request, arrivals before departures | Deterministic provider with real datetime math |
| Hotels all in one price band, so the three tiers were almost identical | Hotels span three bands; tiers differ and have real totals |
| No cost totals | Per-package cost breakdown, budget check and recommendation |
| Groq `llama-3.1-8b` only, via LangChain | Anthropic-compatible or Groq via small SDK wrappers with backoff; LangChain dropped |
| Raw exceptions returned to the client, CORS fixed to localhost, no limits | Generic errors, `CORS_ORIGINS`, message size limit, rate limit |
| 5,000+ files tracked (a committed venv and `.pyc`), no tests, no CI | Clean repo, 35 pytest tests with a fake model, GitHub Actions for backend and frontend |
| `any` types and a lint failure in the chat UI | Typed API shapes; `tsc` clean, eslint 0 errors, production build passes |

## Limits and next steps

- Sample data only. Next: a real flight/hotel/activity provider behind `TravelProvider`.
- Memory is in process (resets on restart; one server instance). Use a database-backed LangGraph checkpointer to persist.
- The rate limiter is per process. Put a shared limiter in front for multiple instances.
- Package selection and booking are previews: there is no payment or reservation.
- History still contains the old committed `venv`, so the `.git` folder is large. Rewriting history (or a fresh repo) would shrink it.
