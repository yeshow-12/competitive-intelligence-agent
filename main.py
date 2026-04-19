"""
agent/main.py
CascadeFlow-powered Competitive Intelligence Agent.
Handles natural language queries over Hindsight memory.

Usage:
    python agent/main.py
"""

import os
from groq import Groq
from dotenv import load_dotenv

from memory.hindsight import recall_events, memory_stats
from agent.patterns import run_all_patterns

load_dotenv()

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3-32b")

SYSTEM_PROMPT = """
You are a Competitive Intelligence Agent with persistent memory powered by Hindsight.

You have access to months of stored competitor events: pricing changes, feature launches,
hiring surges, and messaging pivots for Rival A, Rival B, and Rival C.

When answering:
1. Always state how many Hindsight memories you recalled to answer
2. Cite specific events with dates (from the memories provided)
3. Identify patterns that only emerge over time — this is your superpower
4. Be concise, specific, and actionable
5. If asked about something not in memory, say so honestly

You are NOT a generic chatbot. You are a specialist agent whose value comes entirely
from its accumulated memory. Always make that clear.
""".strip()


def build_context(query: str) -> tuple[str, int]:
    """
    Recall relevant memories from Hindsight for the given query.
    Returns formatted context string and memory count.
    """
    memories = recall_events(query=query, limit=15)

    if not memories:
        return "No relevant memories found in Hindsight store.", 0

    context_parts = []
    for m in memories:
        meta = m["metadata"]
        score = m.get("score", 0)
        context_parts.append(
            f"[Memory | {meta.get('competitor')} | {meta.get('category')} | "
            f"{meta.get('date', '')[:10]} | relevance: {score:.2f}]\n{m['content']}"
        )

    return "\n\n---\n\n".join(context_parts), len(memories)


def ask_agent(query: str, history: list[dict] | None = None) -> dict:
    """
    Process a natural-language query using Hindsight memory + LLM.

    Args:
        query:   User's question
        history: Previous conversation turns

    Returns:
        dict with answer, memory_count, and recalled memories
    """
    # Step 1: Recall relevant memories from Hindsight
    context, mem_count = build_context(query)

    # Step 2: Build messages
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if history:
        messages.extend(history[-6:])  # Keep last 3 turns

    messages.append({
        "role": "user",
        "content": (
            f"HINDSIGHT MEMORIES RECALLED ({mem_count} relevant results):\n\n"
            f"{context}\n\n"
            f"---\nUser question: {query}"
        ),
    })

    # Step 3: Generate answer with Groq
    try:
        resp = groq_client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.4,
            max_tokens=600,
        )
        answer = resp.choices[0].message.content.strip()
    except Exception as e:
        answer = f"LLM error: {e}. Please check your GROQ_API_KEY."

    return {
        "answer":       answer,
        "memory_count": mem_count,
        "query":        query,
    }


# ---------------------------------------------------------------------------
# CLI interface
# ---------------------------------------------------------------------------
def main():
    print("\n" + "="*60)
    print("  COMPETITIVE INTELLIGENCE AGENT")
    print("  Powered by Hindsight Memory + Groq")
    print("="*60)

    stats = memory_stats()
    print(f"\n  Hindsight memories loaded: {stats['total']}")
    for comp, count in stats.get("by_competitor", {}).items():
        print(f"    {comp}: {count} memories")

    print("\n  Type your question (or 'patterns' / 'quit')\n")

    history = []

    while True:
        try:
            query = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nAgent: Goodbye!")
            break

        if not query:
            continue
        if query.lower() == "quit":
            break

        if query.lower() == "patterns":
            patterns = run_all_patterns()
            for p in patterns:
                print(f"\n[{p['severity'].upper()}] {p['title']}")
                print(f"  {p['analysis']}")
                print(f"  Source: {p['hindsight_query']}")
            continue

        result = ask_agent(query, history)

        print(f"\nAgent ({result['memory_count']} memories recalled):")
        print(result["answer"])
        print()

        history.append({"role": "user",      "content": query})
        history.append({"role": "assistant",  "content": result["answer"]})


if __name__ == "__main__":
    main()
