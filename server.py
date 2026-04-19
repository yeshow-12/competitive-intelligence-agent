"""
api/server.py
FastAPI backend — REST endpoints for the frontend.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from memory.hindsight import recall_events, memory_stats
from agent.main import ask_agent
from agent.patterns import run_all_patterns

load_dotenv()

app = FastAPI(title="Competitive Intelligence Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    query:   str
    history: list[dict] = []


class RecallRequest(BaseModel):
    query:      str
    competitor: str | None = None
    category:   str | None = None
    days:       int | None = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/")
def root():
    return {"status": "ok", "agent": "Competitive Intelligence Agent"}


@app.get("/stats")
def get_stats():
    """Return Hindsight memory statistics."""
    return memory_stats()


@app.post("/chat")
def chat(req: ChatRequest):
    """
    Natural language query over Hindsight memory.
    This is the main agent endpoint.
    """
    result = ask_agent(req.query, req.history or None)
    return result


@app.post("/recall")
def recall(req: RecallRequest):
    """
    Direct Hindsight memory recall — for the event feed UI.
    """
    memories = recall_events(
        query=req.query,
        competitor=req.competitor,
        category=req.category,
        days=req.days,
        limit=30,
    )
    return {"memories": memories, "count": len(memories)}


@app.get("/patterns")
def get_patterns():
    """
    Run all pattern detectors over Hindsight memory.
    Returns cross-competitor insights only possible with persistent memory.
    """
    patterns = run_all_patterns()
    return {"patterns": patterns, "count": len(patterns)}


@app.get("/health")
def health():
    stats = memory_stats()
    return {
        "status":   "healthy",
        "memories": stats["total"],
        "hindsight": "connected" if stats["total"] >= 0 else "error",
    }
