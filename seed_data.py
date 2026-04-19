"""
data/seed_data.py
Seeds Hindsight memory with 6 months of realistic synthetic competitor events.
Run this before your hackathon demo to populate the memory store.

Usage:
    python data/seed_data.py
"""

from datetime import datetime, timedelta
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from memory.schema import CompetitorEvent, EventCategory
from memory.hindsight import store_event

def days_ago(n): return datetime.utcnow() - timedelta(days=n)

EVENTS = [
    # ── Rival A ──────────────────────────────────────────────────
    CompetitorEvent(
        competitor="Rival A", url="https://rival-a.com/pricing",
        category=EventCategory.PRICING,
        title="Pro plan raised $49 → $59/mo",
        summary="Rival A increased their Pro plan from $49 to $59/month. No announcement made. Change detected by pricing page diff. This is their first price increase in 18 months.",
        date=days_ago(90), source="pricing_page_diff", confidence=0.98,
    ),
    CompetitorEvent(
        competitor="Rival A", url="https://rival-a.com/pricing",
        category=EventCategory.PRICING,
        title="Pro plan raised $59 → $69/mo (2nd increase in 60 days)",
        summary="Rival A increased Pro plan again from $59 to $69. Second price increase in 60 days. Pattern suggests pre-launch monetization ahead of a major product release.",
        date=days_ago(30), source="pricing_page_diff", confidence=0.98,
    ),
    CompetitorEvent(
        competitor="Rival A", url="https://rival-a.com/pricing",
        category=EventCategory.PRICING,
        title="Free tier cut: 5 projects → 2 projects",
        summary="Rival A reduced free tier project limit from 5 to 2. Simultaneous with price increase. Classic SaaS monetization squeeze. Will push free users to convert.",
        date=days_ago(15), source="pricing_page_diff", confidence=0.97,
    ),
    CompetitorEvent(
        competitor="Rival A", url="https://rival-a.com/changelog",
        category=EventCategory.FEATURE,
        title="Launched AI-powered onboarding flow",
        summary="Rival A shipped an AI onboarding wizard that personalises setup based on team size and use case. Significantly reduces time-to-value. Detected via changelog and 3 user posts on X.",
        date=days_ago(6), source="changelog_scrape", confidence=0.92,
    ),
    CompetitorEvent(
        competitor="Rival A", url="https://techcrunch.com",
        category=EventCategory.FUNDING,
        title="Raised $18M Series B",
        summary="Rival A announced $18M Series B led by Sequoia. Will use funds for enterprise sales expansion and AI features. This follows 3 price increases — they are building toward an enterprise product.",
        date=days_ago(50), source="press_rss", confidence=0.99,
    ),
    CompetitorEvent(
        competitor="Rival A", url="https://rival-a.com/careers",
        category=EventCategory.HIRING,
        title="Hiring: 4 Enterprise Account Executive roles",
        summary="Rival A posted 4 enterprise AE roles targeting Fortune 500. Salary range $150k–$200k OTE. Combined with Series B and price increases, strong upmarket signal.",
        date=days_ago(40), source="jobs_page_scrape", confidence=0.88,
    ),

    # ── Rival B ──────────────────────────────────────────────────
    CompetitorEvent(
        competitor="Rival B", url="https://rival-b.io/careers",
        category=EventCategory.HIRING,
        title="ML hiring surge: 7 ML engineer roles in 14 days",
        summary="Rival B posted 7 machine learning engineer roles in 14 days. Roles include LLM fine-tuning specialist, MLOps engineer, and AI product lead. This pattern exactly matches Rival A's hiring run-up before their AI launch 4 months ago.",
        date=days_ago(10), source="linkedin_scrape", confidence=0.85,
    ),
    CompetitorEvent(
        competitor="Rival B", url="https://rival-b.io/pricing",
        category=EventCategory.PRICING,
        title="Free tier removed entirely",
        summary="Rival B removed their free tier with no replacement. Users on free plan given 30-day notice. This follows industry trend: Rival A cut free tier last month, now Rival B removes it entirely.",
        date=days_ago(45), source="pricing_page_diff", confidence=0.99,
    ),
    CompetitorEvent(
        competitor="Rival B", url="https://rival-b.io/blog",
        category=EventCategory.PARTNERSHIP,
        title="Partnership announced with Salesforce",
        summary="Rival B announced a native Salesforce integration partnership. Will be embedded in Salesforce AppExchange. Signals strong enterprise push — 3rd major enterprise move in 60 days alongside free tier removal and ML hiring.",
        date=days_ago(22), source="press_rss", confidence=0.95,
    ),
    CompetitorEvent(
        competitor="Rival B", url="https://rival-b.io/changelog",
        category=EventCategory.FEATURE,
        title="Shipped API v3 with rate limit increases",
        summary="Rival B shipped API v3 with 10x higher rate limits on enterprise plans. Also added webhook support and real-time streaming. Developer-focused release — counter to their enterprise pivot, suggesting a dual-market strategy.",
        date=days_ago(60), source="changelog_scrape", confidence=0.90,
    ),

    # ── Rival C ──────────────────────────────────────────────────
    CompetitorEvent(
        competitor="Rival C", url="https://rival-c.co",
        category=EventCategory.MESSAGING,
        title="Homepage full rewrite: startup-first → enterprise-first framing",
        summary="Rival C's homepage went through a 73% semantic content change. Old homepage: 'Built for fast-moving startups'. New homepage: 'Enterprise-grade intelligence for Fortune 500 teams'. Complete positioning pivot detected by semantic diff.",
        date=days_ago(21), source="semantic_diff", confidence=0.93,
    ),
    CompetitorEvent(
        competitor="Rival C", url="https://rival-c.co",
        category=EventCategory.MESSAGING,
        title="Rebranded from DevFlow to Rival C",
        summary="Company rebranded from DevFlow to Rival C with new logo, domain, and color scheme. Brand change signals intent to shed the developer-tool perception and position as enterprise software. New tagline: 'Intelligence at enterprise scale'.",
        date=days_ago(120), source="domain_monitor", confidence=0.99,
    ),
    CompetitorEvent(
        competitor="Rival C", url="https://rival-c.co/pricing",
        category=EventCategory.PRICING,
        title="New enterprise pricing tier at $299/mo",
        summary="Rival C added an Enterprise tier at $299/month with SSO, audit logs, SLAs, and dedicated support. No upper limit mentioned — likely custom pricing above. Third competitor to add enterprise tier this quarter.",
        date=days_ago(35), source="pricing_page_diff", confidence=0.97,
    ),
    CompetitorEvent(
        competitor="Rival C", url="https://linkedin.com",
        category=EventCategory.HIRING,
        title="3 enterprise sales reps hired — upmarket pivot confirmed",
        summary="Rival C hired 3 enterprise AE roles from Salesforce, HubSpot, and SAP. LinkedIn profiles updated. Combined with homepage rebrand and enterprise pricing tier, the upmarket pivot is confirmed. No direct SMB threat short-term.",
        date=days_ago(28), source="linkedin_scrape", confidence=0.82,
    ),
    CompetitorEvent(
        competitor="Rival C", url="https://rival-c.co/changelog",
        category=EventCategory.FEATURE,
        title="SOC 2 Type II certification announced",
        summary="Rival C achieved SOC 2 Type II certification — prerequisite for most enterprise deals. Took 8 months to complete. Now on equal footing with enterprise competitors. Expect accelerated enterprise sales motion.",
        date=days_ago(14), source="press_rss", confidence=0.99,
    ),
]


def seed():
    print(f"\n[Seeder] Seeding {len(EVENTS)} synthetic competitor events into Hindsight...\n")
    for i, event in enumerate(EVENTS, 1):
        print(f"  [{i:02d}/{len(EVENTS)}] {event.competitor} — {event.category.value} — {event.title[:60]}")
        store_event(event)
    print(f"\n[Seeder] Done! {len(EVENTS)} memories stored in Hindsight.")
    print("[Seeder] Run `python agent/main.py` to start querying.\n")


if __name__ == "__main__":
    seed()
