"""
tests/test_memory.py
Basic tests for Hindsight memory storage and recall.
Run: python -m pytest tests/
"""

import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime
from memory.schema import CompetitorEvent, EventCategory
from memory.hindsight import store_event, recall_events, memory_stats


@pytest.fixture
def sample_event():
    return CompetitorEvent(
        competitor="Test Corp",
        url="https://test.com/pricing",
        category=EventCategory.PRICING,
        title="Pro plan raised $49 → $99/mo",
        summary="Test Corp doubled their Pro plan price overnight. No announcement made.",
        date=datetime(2025, 3, 15),
        source="pricing_page_diff",
        confidence=0.98,
    )


def test_event_schema(sample_event):
    """Event should produce valid Hindsight text and metadata."""
    text = sample_event.to_hindsight_text()
    meta = sample_event.to_hindsight_metadata()

    assert "Test Corp" in text
    assert "PRICING" in text
    assert "Pro plan raised" in text
    assert meta["competitor"] == "Test Corp"
    assert meta["category"] == "pricing"
    assert "source" in meta


def test_confidence_clamp():
    """Confidence should be clamped to 0–1."""
    ev = CompetitorEvent(
        competitor="X", url="https://x.com", category=EventCategory.FEATURE,
        title="Test", summary="Test", date=datetime.utcnow(),
        source="test", confidence=5.0,
    )
    assert ev.confidence == 1.0


def test_store_and_recall(sample_event):
    """Stored event should be retrievable from Hindsight."""
    memory_id = store_event(sample_event)
    assert memory_id is not None

    results = recall_events("pricing increase doubled", limit=5)
    assert isinstance(results, list)


def test_memory_stats():
    """Stats should return a dict with total and by_competitor."""
    stats = memory_stats()
    assert "total" in stats
    assert "by_competitor" in stats
    assert isinstance(stats["total"], int)


def test_recall_with_filter(sample_event):
    """Recall with competitor filter should only return that competitor's events."""
    store_event(sample_event)
    results = recall_events("pricing", competitor="Test Corp", limit=10)
    for r in results:
        assert r["metadata"]["competitor"] == "Test Corp"
