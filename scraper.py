"""
scraper/scraper.py
Competitor web scraper using Playwright + BeautifulSoup4.
Detects changes in pricing pages, changelogs, and job listings.
Stores every new event as a Hindsight memory.
"""

import os
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

from memory.schema import CompetitorEvent, EventCategory
from memory.hindsight import store_event

load_dotenv()

# Cache file to detect diffs between scrapes
CACHE_FILE = Path(".scrape_cache.json")


def _load_cache() -> dict:
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text())
    return {}


def _save_cache(cache: dict):
    CACHE_FILE.write_text(json.dumps(cache, indent=2))


def _page_hash(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()[:16]


def _fetch_page(url: str) -> Optional[str]:
    """Fetch a page with a realistic user agent."""
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; CIAgent/1.0)"},
            timeout=15,
        )
        resp.raise_for_status()
        return resp.text
    except Exception as e:
        print(f"  [Scraper] Failed to fetch {url}: {e}")
        return None


# ---------------------------------------------------------------------------
# Pricing page scraper
# ---------------------------------------------------------------------------
def scrape_pricing(competitor: str, url: str):
    """
    Scrape a competitor pricing page and detect changes.
    Stores a Hindsight memory if pricing content has changed.
    """
    html = _fetch_page(url)
    if not html:
        return

    soup = BeautifulSoup(html, "html.parser")

    # Extract pricing-related text
    pricing_text = " ".join([
        el.get_text(strip=True)
        for el in soup.select("h1,h2,h3,[class*=price],[class*=plan],[class*=tier]")
    ])

    page_hash = _page_hash(pricing_text)
    cache = _load_cache()
    cache_key = f"{competitor}_pricing"

    if cache.get(cache_key) == page_hash:
        print(f"  [Scraper] No change on {competitor} pricing page")
        return

    # Change detected — store as Hindsight memory
    old_hash = cache.get(cache_key, "new_page")
    cache[cache_key] = page_hash
    _save_cache(cache)

    event = CompetitorEvent(
        competitor=competitor,
        url=url,
        category=EventCategory.PRICING,
        title=f"Pricing page changed on {competitor}",
        summary=(
            f"Pricing page content changed (diff hash: {old_hash} → {page_hash}). "
            f"Extracted pricing text: {pricing_text[:400]}..."
        ),
        date=datetime.utcnow(),
        source="pricing_page_diff",
        confidence=0.95,
    )
    store_event(event)
    print(f"  [Scraper] Stored pricing change for {competitor}")


# ---------------------------------------------------------------------------
# Changelog / release notes scraper
# ---------------------------------------------------------------------------
def scrape_changelog(competitor: str, url: str):
    """
    Scrape a changelog page and store new entries as Hindsight memories.
    """
    html = _fetch_page(url)
    if not html:
        return

    soup = BeautifulSoup(html, "html.parser")

    # Try common changelog selectors
    entries = (
        soup.select("article")
        or soup.select("[class*=changelog]")
        or soup.select("h2 + p")
    )[:5]  # Only latest 5

    cache = _load_cache()
    new_count = 0

    for entry in entries:
        text = entry.get_text(strip=True)
        entry_hash = _page_hash(text)
        cache_key = f"{competitor}_changelog_{entry_hash}"

        if cache_key in cache:
            continue  # Already stored

        cache[cache_key] = True
        event = CompetitorEvent(
            competitor=competitor,
            url=url,
            category=EventCategory.FEATURE,
            title=f"New changelog entry: {text[:80]}",
            summary=text[:500],
            date=datetime.utcnow(),
            source="changelog_scrape",
            confidence=0.85,
        )
        store_event(event)
        new_count += 1

    _save_cache(cache)
    print(f"  [Scraper] {new_count} new changelog entries stored for {competitor}")


# ---------------------------------------------------------------------------
# Job listings scraper (LinkedIn / Greenhouse / Lever)
# ---------------------------------------------------------------------------
def scrape_jobs(competitor: str, url: str):
    """
    Scrape job listings. A surge in ML/AI roles is a product signal.
    Stores a Hindsight memory summarising the job count + role types.
    """
    html = _fetch_page(url)
    if not html:
        return

    soup = BeautifulSoup(html, "html.parser")

    jobs_text = soup.get_text(" ", strip=True)

    # Count AI/ML-related roles mentioned
    ml_keywords = ["machine learning", "ml engineer", "ai engineer",
                   "deep learning", "llm", "data scientist"]
    ml_count = sum(jobs_text.lower().count(kw) for kw in ml_keywords)

    if ml_count == 0:
        return

    cache = _load_cache()
    cache_key = f"{competitor}_jobs_{_page_hash(jobs_text[:200])}"
    if cache_key in cache:
        return

    cache[cache_key] = True
    _save_cache(cache)

    event = CompetitorEvent(
        competitor=competitor,
        url=url,
        category=EventCategory.HIRING,
        title=f"{competitor} hiring surge — {ml_count} AI/ML mentions on jobs page",
        summary=(
            f"Detected {ml_count} AI/ML-related role mentions on {competitor} jobs page. "
            f"Keywords matched: {', '.join(ml_keywords[:3])}. "
            f"Strong signal for upcoming AI feature development."
        ),
        date=datetime.utcnow(),
        source="jobs_page_scrape",
        confidence=0.75,
    )
    store_event(event)
    print(f"  [Scraper] Hiring signal stored for {competitor} ({ml_count} ML mentions)")


# ---------------------------------------------------------------------------
# Run all scrapers for a competitor config
# ---------------------------------------------------------------------------
def run_scrapers(competitor_configs: list[dict]):
    """
    Run all scrapers for every configured competitor.

    competitor_configs example:
    [
      {
        "name": "Rival A",
        "pricing_url": "https://rival-a.com/pricing",
        "changelog_url": "https://rival-a.com/changelog",
        "jobs_url": "https://rival-a.com/jobs",
      }
    ]
    """
    print(f"\n[Scraper] Starting scrape run — {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC")
    for comp in competitor_configs:
        name = comp["name"]
        print(f"\n  Scraping: {name}")
        if comp.get("pricing_url"):
            scrape_pricing(name, comp["pricing_url"])
        if comp.get("changelog_url"):
            scrape_changelog(name, comp["changelog_url"])
        if comp.get("jobs_url"):
            scrape_jobs(name, comp["jobs_url"])
    print("\n[Scraper] Run complete.\n")


if __name__ == "__main__":
    # Example: run against real competitor URLs from .env
    urls = os.getenv("COMPETITOR_URLS", "").split(",")
    configs = [
        {
            "name": f"Competitor {i+1}",
            "pricing_url": url.strip() + "/pricing",
            "changelog_url": url.strip() + "/changelog",
            "jobs_url": url.strip() + "/jobs",
        }
        for i, url in enumerate(urls) if url.strip()
    ]
    run_scrapers(configs)
