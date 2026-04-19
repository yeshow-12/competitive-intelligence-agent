"""
scraper/scheduler.py
Runs the scraper on a schedule using APScheduler.
Default: every day at 8am UTC.
"""

import os
import json
from apscheduler.schedulers.blocking import BlockingScheduler
from dotenv import load_dotenv

from scraper.scraper import run_scrapers

load_dotenv()

COMPETITOR_CONFIGS = [
    {
        "name": "Rival A",
        "pricing_url":   "https://rival-a.com/pricing",
        "changelog_url": "https://rival-a.com/changelog",
        "jobs_url":      "https://rival-a.com/careers",
    },
    {
        "name": "Rival B",
        "pricing_url":   "https://rival-b.io/pricing",
        "changelog_url": "https://rival-b.io/updates",
        "jobs_url":      "https://rival-b.io/jobs",
    },
    {
        "name": "Rival C",
        "pricing_url":   "https://rival-c.co/pricing",
        "changelog_url": "https://rival-c.co/releases",
        "jobs_url":      "https://rival-c.co/careers",
    },
]


def scheduled_run():
    print("[Scheduler] Triggered scheduled scrape run")
    run_scrapers(COMPETITOR_CONFIGS)


if __name__ == "__main__":
    # Run once immediately on start
    scheduled_run()

    # Then schedule daily
    scheduler = BlockingScheduler()
    cron_expr = os.getenv("SCRAPE_SCHEDULE", "0 8 * * *").split()
    scheduler.add_job(
        scheduled_run,
        "cron",
        minute=cron_expr[0],
        hour=cron_expr[1],
        day=cron_expr[2],
        month=cron_expr[3],
        day_of_week=cron_expr[4],
    )

    print(f"[Scheduler] Scheduler started — running on: {os.getenv('SCRAPE_SCHEDULE', '0 8 * * *')}")
    scheduler.start()
