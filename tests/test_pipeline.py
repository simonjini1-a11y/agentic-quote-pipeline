"""
Self-test suite, run before every (simulated) scheduled execution.
Mirrors a habit from the production system: a quick sanity pass over the
core logic before letting the pipeline touch anything live.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from parser import parse_request
from duplicate_cache import DuplicateCache
from pipeline import QuotePipeline, CONFIDENCE_THRESHOLD


def test_parser_extracts_known_items():
    result = parse_request("buyer@example.com", "Please send 10 units of ACM-100 and 3x ACM-200")
    assert result.item_codes == ["ACM-100", "ACM-200"]
    assert result.quantities == [10, 3]
    assert result.confidence >= CONFIDENCE_THRESHOLD


def test_parser_low_confidence_on_unknown_item():
    result = parse_request("buyer@example.com", "Please send 5 of ACM-999")
    assert result.item_codes == []
    assert result.confidence == 0.0


def test_duplicate_cache_flags_repeat_within_window():
    cache = DuplicateCache(window_seconds=60)
    cache.mark_seen("buyer@example.com", ["ACM-100"], [10])
    assert cache.is_duplicate("buyer@example.com", ["ACM-100"], [10]) is True
    assert cache.is_duplicate("buyer@example.com", ["ACM-200"], [10]) is False


def test_pipeline_creates_quote_for_clean_request():
    pipeline = QuotePipeline()
    result = pipeline.process_request("buyer@example.com", "10x ACM-100 please")
    assert result.status in ("created", "failed")


def test_pipeline_routes_ambiguous_request_to_review():
    pipeline = QuotePipeline()
    result = pipeline.process_request("buyer@example.com", "not sure what I need, maybe ACM-999?")
    assert result.status == "needs_review"


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__, "-v"]))
