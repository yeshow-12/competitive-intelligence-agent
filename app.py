"""
frontend/app.py
Streamlit UI for the Competitive Intelligence Agent.
Run: streamlit run frontend/app.py
"""

import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from memory.hindsight import recall_events, memory_stats
from agent.main import ask_agent
from agent.patterns import run_all_patterns

st.set_page_config(
    page_title="Competitive Intelligence Agent",
    page_icon="",
    layout="wide",
)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Competitive Intelligence Agent")
    st.markdown("*Powered by Hindsight Memory*")
    st.divider()

    stats = memory_stats()
    st.metric("Memories stored", stats["total"])

    st.markdown("**By competitor**")
    for comp, count in stats.get("by_competitor", {}).items():
        st.markdown(f"- {comp}: **{count}** events")

    st.divider()
    st.markdown("**Filter events**")
    comp_filter = st.selectbox("Competitor", ["All", "Rival A", "Rival B", "Rival C"])
    cat_filter  = st.selectbox("Category", ["All", "pricing", "feature", "hiring", "messaging", "funding"])
    days_filter = st.slider("Last N days", 7, 180, 90)

    st.divider()
    st.caption("Promo code: **MEMHACK409**")
    st.caption("[Hindsight docs](https://hindsight.vectorize.io/)")

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab_chat, tab_events, tab_patterns = st.tabs(["Ask the Agent", "Event Feed", "Patterns"])

# ── Chat tab ─────────────────────────────────────────────────────────────────
with tab_chat:
    st.markdown("#### Ask the agent anything about your competitors")
    st.caption("The agent recalls Hindsight memories to answer — not training data.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Quick question buttons
    q_cols = st.columns(3)
    quick_qs = [
        "What has Rival A done in the last 3 months?",
        "Which competitor is the biggest threat?",
        "Any AI/ML hiring signals I should know about?",
        "Summarise all pricing changes across competitors",
        "Is Rival B building an AI feature?",
        "What patterns has memory detected?",
    ]
    for i, q in enumerate(quick_qs):
        if q_cols[i % 3].button(q, key=f"qq{i}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": q})

    # Chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("memory_count"):
                st.caption(f"Recalled {msg['memory_count']} Hindsight memories")

    # Input
    if prompt := st.chat_input("Ask about competitors..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Recalling Hindsight memories..."):
                history = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages[:-1]
                ]
                result = ask_agent(prompt, history)

            st.markdown(result["answer"])
            st.caption(f"Recalled {result['memory_count']} Hindsight memories")
            st.session_state.messages.append({
                "role": "assistant",
                "content": result["answer"],
                "memory_count": result["memory_count"],
            })

# ── Events tab ────────────────────────────────────────────────────────────────
with tab_events:
    st.markdown("#### Hindsight memory feed")

    memories = recall_events(
        query="competitor activity events",
        competitor=None if comp_filter == "All" else comp_filter,
        category=None if cat_filter == "All" else cat_filter,
        days=days_filter,
        limit=50,
    )

    st.caption(f"{len(memories)} memories recalled from Hindsight")

    for m in memories:
        meta = m["metadata"]
        with st.expander(
            f"**{meta.get('competitor')}** — {m['content'].splitlines()[1].replace('Headline: ', '')}",
            expanded=False,
        ):
            st.code(m["content"], language=None)
            cols = st.columns(3)
            cols[0].metric("Category", meta.get("category", "—"))
            cols[1].metric("Source",   meta.get("source", "—"))
            cols[2].metric("Date",     meta.get("date", "—")[:10])

# ── Patterns tab ─────────────────────────────────────────────────────────────
with tab_patterns:
    st.markdown("#### Cross-competitor patterns")
    st.caption("These patterns only emerge from months of stored memory — impossible without Hindsight.")

    if st.button("Run pattern detection", type="primary"):
        with st.spinner("Analysing Hindsight memory for patterns..."):
            patterns = run_all_patterns()

        for p in patterns:
            color = {"high": "red", "medium": "orange", "info": "blue"}.get(p["severity"], "gray")
            with st.container(border=True):
                st.markdown(f"**{p['title']}**")
                st.markdown(p["analysis"])
                st.caption(f"Source: `{p['hindsight_query']}` — {p['memory_count']} memories analysed")
    else:
        st.info("Click 'Run pattern detection' to analyse Hindsight memory for cross-competitor trends.")
