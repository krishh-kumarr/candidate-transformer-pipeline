"""
Merger engine responsible for conflict resolution, deduplication, confidence scoring, and provenance tracking.
"""
from .confidence import get_source_confidence
from .provenance import create_provenance_item
from .merge import MergeEngine

__all__ = [
    "get_source_confidence",
    "create_provenance_item",
    "MergeEngine",
]
