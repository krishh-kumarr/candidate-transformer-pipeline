"""
Data models for the Candidate Data Transformer.
"""
from .schema import CanonicalCandidate, SkillItem, ExperienceItem, Location, Links, ProvenanceItem
from .config_schema import ProjectionConfig, FieldConfig

__all__ = [
    "CanonicalCandidate",
    "SkillItem",
    "ExperienceItem",
    "Location",
    "Links",
    "ProvenanceItem",
    "ProjectionConfig",
    "FieldConfig",
]
