"""
memory/hindsight.py
Hindsight memory wrapper — stores, recalls, and searches competitor events.
This is the core of the project: persistent memory across sessions.

Hindsight docs: https://hindsight.vectorize.io/
Promo code:     MEMHACK409 ($50 free credits)
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional
from dotenv import load_dotenv

from memory.schema import CompetitorEvent

load_dotenv()

# ---------------------------------------------------------------------------
# Hindsight client setup
# ---------------------------------------------------------------------------
try:
    from hindsight import HindsightClient
    _client = HindsightClient(api_key=os.getenv("HINDSIGHT_API_KEY"))
    _collection = os.getenv("HINDSIGHT_COLLECTION", "competitive_intel")
    HINDSIGHT_AVAILABLE = True
except ImportError:
    # Fallback: in-memory store for local dev / testing
    HINDSIGHT_AVAILABLE = False
    _local_store: list[dict] = []


# ---------------------------------------------------------------------------
# Store
# ---------------------------------------------------------------------------
def store_event(event: CompetitorEvent) -> str:
    """
    Store a competitor event as a Hindsight memory.
    Returns the memory ID.
    """
    content  = event.to_hindsight_text()
    metadata = event.to_hindsight_metadata()

    if HINDSIGHT_AVAILABLE:
        memory = _client.memories.create(
            collection=_collection,
            content=content,
            metadata=metadata,
        )
        memory_id = memory.id
    else:
        # Local fallback
        memory_id = f"local_{len(_local_store)}"
        _local_store.append({
            "id":       memory_id,
            "content":  content,
            "metadata": metadata,
        })

    print(f"  [Hindsight] Stored memory {memory_id} — {event.competitor} / {event.category.value}")
    return memory_id


# ---------------------------------------------------------------------------
# Recall
# ---------------------------------------------------------------------------
def recall_events(
    query: str,
    competitor: Optional[str] = None,
    category: Optional[str]   = None,
    days: Optional[int]        = None,
    limit: int                 = 20,
) -> list[dict]:
    """
    Semantically recall events from Hindsight memory.

    Args:
        query:      Natural-language search (e.g. "pricing changes last quarter")
        competitor: Filter to one competitor (e.g. "Rival A")
        category:   Filter by category (pricing / feature / hiring / messaging)
        days:       Only return events from the last N days
        limit:      Max memories to return

    Returns:
        List of memory dicts with content + metadata + relevance score
    """
    filters = {}
    if competitor:
        filters["competitor"] = competitor
    if category:
        filters["category"] = category
    if days:
        since = (datetime.utcnow() - timedelta(days=days)).isoformat()
        filters["date_gte"] = since

    if HINDSIGHT_AVAILABLE:
        results = _client.memories.search(
            collection=_collection,
            query=query,
            metadata_filter=filters if filters else None,
            limit=limit,
        )
        return [
            {
                "id":        r.id,
                "content":   r.content,
                "metadata":  r.metadata,
                "score":     r.score,
            }
            for r in results
        ]
    else:
        # Local fallback: simple substring search
        matches = []
        for m in _local_store:
            meta = m["metadata"]
            if competitor and meta.get("competitor") != competitor:
                continue
            if category and meta.get("category") != category:
                continue
            if query.lower() in m["content"].lower() or not query:
                matches.append({**m, "score": 0.9})
        return matches[:limit]


# ---------------------------------------------------------------------------
# Stats
# ---------------------------------------------------------------------------
def memory_stats() -> dict:
    """Return count of stored memories, broken down by competitor."""
    if HINDSIGHT_AVAILABLE:
        all_mems = _client.memories.list(collection=_collection)
        counts = {}
        for m in all_mems:
            comp = m.metadata.get("competitor", "unknown")
            counts[comp] = counts.get(comp, 0) + 1
        return {"total": len(all_mems), "by_competitor": counts}
    else:
        counts = {}
        for m in _local_store:
            comp = m["metadata"].get("competitor", "unknown")
            counts[comp] = counts.get(comp, 0) + 1
        return {"total": len(_local_store), "by_competitor": counts}
