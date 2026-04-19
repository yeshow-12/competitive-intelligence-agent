"""
memory/schema.py
Event schema and validation for Hindsight memory storage.
Every competitor event is structured before being stored.
"""

from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Literal
from enum import Enum


class EventCategory(str, Enum):
    PRICING   = "pricing"
    FEATURE   = "feature"
    HIRING    = "hiring"
    MESSAGING = "messaging"
    FUNDING   = "funding"
    PARTNERSHIP = "partnership"


class CompetitorEvent(BaseModel):
    """A single competitor event to be stored as a Hindsight memory."""
    competitor:  str            # e.g. "Rival A"
    url:         str            # source URL
    category:    EventCategory
    title:       str            # short headline
    summary:     str            # full detail (stored as memory content)
    date:        datetime
    source:      str            # e.g. "pricing_page_diff", "linkedin", "rss"
    confidence:  float = 1.0   # 0.0–1.0

    @field_validator("confidence")
    @classmethod
    def clamp_confidence(cls, v):
        return max(0.0, min(1.0, v))

    def to_hindsight_text(self) -> str:
        """Format event as the text content stored in Hindsight memory."""
        return (
            f"[{self.date.strftime('%Y-%m-%d')}] {self.competitor} — {self.category.value.upper()}\n"
            f"Headline: {self.title}\n"
            f"Detail: {self.summary}\n"
            f"Source: {self.source} | Confidence: {self.confidence:.0%}"
        )

    def to_hindsight_metadata(self) -> dict:
        """Metadata tags stored alongside the memory for filtered recall."""
        return {
            "competitor": self.competitor,
            "category":   self.category.value,
            "date":       self.date.isoformat(),
            "source":     self.source,
            "url":        self.url,
        }
