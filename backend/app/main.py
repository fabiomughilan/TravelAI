import re
import time
from collections import defaultdict, deque
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel
from .core.config import get_settings
from .core.graph import create_graph

app = FastAPI(title="AI Trip Planner API")
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_origins, allow_credentials=True,
                   allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])

# Conversation memory per thread_id (in memory: resets when the server restarts).
app_graph = create_graph(MemorySaver())
THREAD_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_hits: dict[str, deque] = defaultdict(deque)


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = "default"


def rate_limit(request: Request) -> None:
    ip, now, q = (request.client.host if request.client else "?"), time.time(), None
    q = _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= get_settings().rate_per_minute:
        raise HTTPException(429, "Too many requests. Please wait a minute.")
    q.append(now)


@app.get("/")
def read_root():
    return {"message": "Welcome to AI Trip Planner API"}


@app.get("/health")
def health_check():
    s = get_settings()
    return {"status": "ok", "llm": s.provider, "model": s.model or None}


@app.post("/chat")
async def chat(req: ChatRequest, request: Request):
    """Run one conversation turn through the LangGraph workflow."""
    rate_limit(request)
    s = get_settings()
    msg = req.message.strip()
    if not msg:
        raise HTTPException(422, "Message is empty.")
    if len(msg) > s.max_message_chars:
        raise HTTPException(413, f"Message is too long (max {s.max_message_chars} characters).")
    tid = req.thread_id or "default"
    if not THREAD_RE.match(tid):
        raise HTTPException(422, "Invalid thread_id.")
    try:
        result = await app_graph.ainvoke({"messages": [("user", msg)]}, config={"configurable": {"thread_id": tid}})
    except Exception:
        raise HTTPException(500, "Something went wrong while planning. Please try again.")
    status = result.get("status")
    if status == "error":
        raise HTTPException(503 if "llm_not_configured" in (result.get("missing_info") or []) else 502,
                            " ".join(result.get("warnings") or []) or "The planner could not complete this request.")
    last_ai = next((m.content for m in reversed(result.get("messages", [])) if getattr(m, "type", "") == "ai"), "")
    return {
        "response": last_ai or "I'm working on it...",
        "state": {k: result.get(k) for k in ("user_preferences", "missing_info", "packages", "final_itinerary",
                                              "recommended_package", "warnings", "status")},
    }


@app.delete("/chat/{thread_id}")
def reset_thread(thread_id: str):
    """Forget a conversation (start a new trip)."""
    if not THREAD_RE.match(thread_id):
        raise HTTPException(422, "Invalid thread_id.")
    app_graph.checkpointer.delete_thread(thread_id)
    return {"status": "reset"}
