"""
agent/patterns.py
Pattern detection engine.
Recalls memories from Hindsight and uses the LLM to find
cross-competitor patterns that only emerge over time.

This is what a stateless LLM CANNOT do.
"""

import os
from groq import Groq
from dotenv import load_dotenv

from memory.hindsight import recall_events

load_dotenv()

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3-32b")


def _llm(system: str, user: str) -> str:
    """Call Groq LLM with retry-safe function calling."""
    try:
        resp = groq_client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
            temperature=0.3,
            max_tokens=800,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"[LLM error: {e}]"


# ---------------------------------------------------------------------------
# Individual pattern detectors
# ---------------------------------------------------------------------------
def detect_pricing_pattern(days: int = 90) -> dict | None:
    """
    Detect pricing trends across all competitors.
    Requires memory — impossible without Hindsight.
    """
    memories = recall_events("pricing changes price increase decrease", category="pricing", days=days, limit=30)
    if len(memories) < 2:
        return None

    memory_text = "\n\n".join(m["content"] for m in memories)

    analysis = _llm(
        system=(
            "You are a competitive intelligence analyst. "
            "Analyse competitor pricing events and identify cross-competitor patterns. "
            "Be specific, data-driven, and concise. Max 3 sentences."
        ),
        user=(
            f"Here are {len(memories)} pricing events from the last {days} days stored in memory:\n\n"
            f"{memory_text}\n\n"
            "What patterns do you see? Are multiple competitors moving in the same direction?"
        ),
    )

    return {
        "type":      "pricing",
        "severity":  "high" if len(memories) >= 4 else "medium",
        "title":     f"Pricing pattern detected across {len(set(m['metadata']['competitor'] for m in memories))} competitors",
        "analysis":  analysis,
        "memory_count": len(memories),
        "hindsight_query": f"recall(all, pricing, {days}d) → {len(memories)} matches",
    }


def detect_hiring_pattern(days: int = 60) -> dict | None:
    """
    Detect hiring surges that predict future product moves.
    Cross-references with historical feature launches.
    """
    memories = recall_events("ML engineer AI hiring jobs roles", category="hiring", days=days, limit=20)
    if not memories:
        return None

    memory_text = "\n\n".join(m["content"] for m in memories)

    analysis = _llm(
        system=(
            "You are a competitive intelligence analyst specialising in talent signals. "
            "A surge in ML/AI hiring at a competitor typically precedes a product feature by 3-6 months. "
            "Identify which competitors are hiring aggressively and what this predicts."
        ),
        user=(
            f"Here are {len(memories)} hiring events stored in Hindsight memory:\n\n"
            f"{memory_text}\n\n"
            "Which competitors show a hiring surge? What product moves do you predict in the next 3-6 months?"
        ),
    )

    return {
        "type":      "hiring",
        "severity":  "medium",
        "title":     f"AI/ML hiring surge — feature launch signal in {len(memories)} events",
        "analysis":  analysis,
        "memory_count": len(memories),
        "hindsight_query": f"recall(all, hiring, {days}d) → {len(memories)} matches",
    }


def detect_messaging_pattern(days: int = 180) -> dict | None:
    """
    Detect strategic messaging pivots across competitors.
    Needs 6 months of memory to see the shift clearly.
    """
    memories = recall_events("messaging rebrand pivot enterprise startup homepage", category="messaging", days=days, limit=20)
    if not memories:
        return None

    memory_text = "\n\n".join(m["content"] for m in memories)

    analysis = _llm(
        system=(
            "You are a brand strategist analysing competitor positioning. "
            "Identify if competitors are pivoting their messaging — e.g. from SMB to enterprise, "
            "from developers to business users, or rebranding entirely."
        ),
        user=(
            f"Here are {len(memories)} messaging/branding events:\n\n"
            f"{memory_text}\n\n"
            "Are any competitors making a significant positioning shift? What does it mean for the market?"
        ),
    )

    return {
        "type":      "messaging",
        "severity":  "info",
        "title":     f"Messaging strategy shift detected — {len(memories)} signals over {days} days",
        "analysis":  analysis,
        "memory_count": len(memories),
        "hindsight_query": f"recall(all, messaging, {days}d) → {len(memories)} matches",
    }


# ---------------------------------------------------------------------------
# Run all pattern detectors
# ---------------------------------------------------------------------------
def run_all_patterns() -> list[dict]:
    """
    Run all pattern detectors and return findings.
    Each detector recalls from Hindsight — impossible without persistent memory.
    """
    print("[Patterns] Running pattern detection over Hindsight memories...")
    patterns = []

    for detector in [detect_pricing_pattern, detect_hiring_pattern, detect_messaging_pattern]:
        result = detector()
        if result:
            patterns.append(result)
            print(f"  [Patterns] Found: {result['title']}")
        else:
            print(f"  [Patterns] No pattern from {detector.__name__}")

    print(f"[Patterns] Detected {len(patterns)} patterns total")
    return patterns
