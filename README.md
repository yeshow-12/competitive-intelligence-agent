# Competitive Intelligence Agent
### Built with Hindsight Memory + CascadeFlow | Hackathon Submission

An AI agent that monitors competitors 24/7, stores every event in **Hindsight persistent memory**, and detects patterns that a weekly manual check would never catch.

---

## Why This Wins

A stateless LLM asked *"What has Rival A done in 3 months?"* returns nothing.  
This agent returns **14 timestamped memories**, 3 cross-competitor patterns, and a strategic brief — because it remembers everything.

---

## Architecture

```
Scraper (Playwright/BS4)
    ↓ normalized events
Hindsight Memory Store   ←→   Pattern Detector (LLM)
    ↓ recalled memories
CascadeFlow Agent
    ↓ structured insights
FastAPI Backend
    ↓ REST + WebSocket
React/Streamlit Frontend
```

---

## Quick Start

```bash
# 1. Clone & install
git clone <your-repo>
cd competitive-intel-agent
pip install -r requirements.txt

# 2. Set environment variables
cp .env.example .env
# Fill in: HINDSIGHT_API_KEY, GROQ_API_KEY

# 3. Seed synthetic data (demo mode)
python data/seed_data.py

# 4. Run the agent
python agent/main.py

# 5. Start the API
uvicorn api.server:app --reload

# 6. Open frontend
cd frontend && npm install && npm run dev
```

---

## Required Tech (Hackathon Compliant)

| Component | Technology |
|---|---|
| Memory layer | **Hindsight** by Vectorize |
| LLM | Groq — qwen/qwen3-32b |
| Orchestration | CascadeFlow |
| Scraping | Playwright + BeautifulSoup4 |
| Backend | FastAPI + Python |
| Vector store | Hindsight Cloud (use code **MEMHACK409** for $50 free) |

---

## Hindsight Memory Usage

Memory is central — not a feature. Every competitor event is stored as a Hindsight memory with:
- `competitor` tag
- `category` tag (pricing / feature / hiring / messaging)
- `date` metadata
- `source` metadata

The agent queries Hindsight semantically: *"recall all pricing events for Rival A in last 90 days"* — and pattern-matches across months of history no stateless LLM could access.

---

## Project Structure

```
competitive-intel-agent/
├── agent/
│   ├── main.py          # CascadeFlow agent entrypoint
│   ├── patterns.py      # Cross-memory pattern detection
│   └── briefer.py       # Weekly intel brief generator
├── scraper/
│   ├── scraper.py       # Playwright + BS4 scraper
│   └── scheduler.py     # Cron scheduler
├── memory/
│   ├── hindsight.py     # Hindsight SDK wrapper
│   └── schema.py        # Event schema & validation
├── api/
│   └── server.py        # FastAPI REST + WebSocket
├── frontend/
│   └── app.py           # Streamlit chat UI
├── data/
│   └── seed_data.py     # Synthetic data seeder (demo)
├── tests/
│   └── test_memory.py   # Memory recall tests
├── .env.example
└── requirements.txt
```

---

## Submission Checklist

- [x] GitHub repo with documented code
- [ ] Demo video (record after seeding data)
- [ ] Live demo to judges
- [ ] LinkedIn article
- [ ] Social media post (tag @Vectorize)
- [ ] Hindsight memory explanation doc

---

## The Demo Story (60 seconds)

1. *"Here's a product manager who tracks 3 competitors manually. 4 hours/week."*
2. *"Ask a plain LLM: 'What has Rival A done in 3 months?' — it knows nothing."*
3. *"Ask our agent — it recalls 14 Hindsight memories and surfaces a pattern: 3 price increases = pre-launch signal."*
4. *"That insight would have taken hours to find manually. The agent found it in 4 seconds."*
